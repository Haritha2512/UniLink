from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from fastapi import HTTPException, status
import redis.asyncio as aioredis

from app.db.models import User
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.core.config import settings
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.services.email import generate_otp, send_otp_email, send_welcome_email


OTP_PREFIX = "otp:"
BLOCKLIST_PREFIX = "blocklist:"
REFRESH_PREFIX = "refresh:"

# Local in-memory fallback store if standalone local dev doesn't have Redis running
IN_MEMORY_OTP_STORE: dict = {}
IN_MEMORY_BLOCKLIST: set = set()


# ─── OTP Helpers ─────────────────────────────────────────────────────────────

async def store_otp(redis: Optional[aioredis.Redis], email: str, otp: str) -> None:
    key = f"{OTP_PREFIX}{email}"
    try:
        if redis:
            await redis.setex(key, settings.OTP_EXPIRE_MINUTES * 60, otp)
            return
    except Exception:
        pass
    # Fallback
    IN_MEMORY_OTP_STORE[key] = otp


async def verify_otp(redis: Optional[aioredis.Redis], email: str, otp: str) -> bool:
    key = f"{OTP_PREFIX}{email}"
    try:
        if redis:
            stored = await redis.get(key)
            if stored and stored == otp:
                await redis.delete(key)
                return True
    except Exception:
        pass

    # Check fallback
    if key in IN_MEMORY_OTP_STORE and IN_MEMORY_OTP_STORE[key] == otp:
        del IN_MEMORY_OTP_STORE[key]
        return True
    return False


# ─── Token Blocklist ──────────────────────────────────────────────────────────

async def block_token(redis: Optional[aioredis.Redis], token: str, expire_seconds: int) -> None:
    key = f"{BLOCKLIST_PREFIX}{token}"
    try:
        if redis:
            await redis.setex(key, expire_seconds, "1")
            return
    except Exception:
        pass
    IN_MEMORY_BLOCKLIST.add(key)


async def is_token_blocked(redis: Optional[aioredis.Redis], token: str) -> bool:
    key = f"{BLOCKLIST_PREFIX}{token}"
    try:
        if redis:
            return bool(await redis.exists(key))
    except Exception:
        pass
    return key in IN_MEMORY_BLOCKLIST


# ─── Auth Business Logic ───────────────────────────────────────────────────────

async def register_user(
    db: AsyncSession, redis: Optional[aioredis.Redis], data: RegisterRequest
) -> dict:
    # Check existing user
    result = await db.execute(select(User).where(User.email == data.email))
    existing = result.scalar_one_or_none()

    if existing:
        if existing.is_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this email already exists.",
            )
        # Resend OTP for unverified user
        otp = generate_otp()
        await store_otp(redis, data.email, otp)
        await send_otp_email(data.email, existing.name, otp)
        return {"message": "Account exists but not verified. A new OTP has been sent."}

    # Create new user (unverified)
    hashed = get_password_hash(data.password)
    user = User(email=data.email, name=data.name, hashed_password=hashed, is_verified=False)
    db.add(user)
    await db.flush()

    # Generate & send OTP
    otp = generate_otp()
    await store_otp(redis, data.email, otp)
    await send_otp_email(data.email, data.name, otp)

    return {
        "message": "Registration successful. Please check your @saveetha.com email for the OTP."
    }


async def verify_user_otp(
    db: AsyncSession, redis: Optional[aioredis.Redis], email: str, otp: str
) -> dict:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already verified."
        )

    valid = await verify_otp(redis, email, otp)
    if not valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP.",
        )

    # Mark user verified
    user.is_verified = True
    await db.flush()

    # Send welcome email asynchronously
    await send_welcome_email(user.email, user.name)

    # Issue initial tokens
    access_token = create_access_token({"sub": user.id, "email": user.email, "role": user.role})
    refresh_token = create_refresh_token({"sub": user.id})

    user_resp = UserResponse.model_validate(user)
    tokens_resp = TokenResponse(access_token=access_token, refresh_token=refresh_token)

    return {
        "user": user_resp.model_dump(mode="json"),
        "tokens": tokens_resp.model_dump(mode="json"),
    }


async def login_user(
    db: AsyncSession, redis: Optional[aioredis.Redis], data: LoginRequest
) -> dict:
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your account has been deactivated. Please contact support.",
        )

    if not user.is_verified:
        # Resend OTP
        otp = generate_otp()
        await store_otp(redis, data.email, otp)
        await send_otp_email(data.email, user.name, otp)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account not verified. A new OTP has been sent to your email.",
        )

    access_token = create_access_token({"sub": user.id, "email": user.email, "role": user.role})
    refresh_token = create_refresh_token({"sub": user.id})

    user_resp = UserResponse.model_validate(user)
    tokens_resp = TokenResponse(access_token=access_token, refresh_token=refresh_token)

    return {
        "user": user_resp.model_dump(mode="json"),
        "tokens": tokens_resp.model_dump(mode="json"),
    }


async def refresh_access_token(redis: Optional[aioredis.Redis], refresh_token_str: str) -> TokenResponse:
    payload = decode_token(refresh_token_str)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token.",
        )

    user_id = payload.get("sub")
    user_email = payload.get("email", "")
    user_role = payload.get("role", "student")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload.",
        )

    new_access = create_access_token({"sub": user_id, "email": user_email, "role": user_role})
    new_refresh = create_refresh_token({"sub": user_id})

    return TokenResponse(access_token=new_access, refresh_token=new_refresh)


async def logout_user(
    redis: Optional[aioredis.Redis], access_token: str, refresh_token: Optional[str] = None
) -> dict:
    for tok in (access_token, refresh_token):
        if not tok:
            continue
        payload = decode_token(tok)
        if payload and "exp" in payload:
            exp = payload["exp"]
            now = int(datetime.now(timezone.utc).timestamp())
            ttl = max(exp - now, 1)
            await block_token(redis, tok, ttl)

    return {"message": "Logged out successfully."}


async def update_fcm_token(db: AsyncSession, user_id: str, fcm_token: str) -> None:
    """Persist the user's Firebase Cloud Messaging device token."""
    await db.execute(update(User).where(User.id == user_id).values(fcm_token=fcm_token))
    await db.flush()
