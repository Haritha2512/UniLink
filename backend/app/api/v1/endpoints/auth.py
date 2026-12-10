from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from app.db.database import get_db
from app.core.redis import get_redis
from app.core.deps import CurrentUser
from app.schemas.auth import (
    RegisterRequest,
    VerifyOTPRequest,
    LoginRequest,
    RefreshRequest,
    FCMTokenRequest,
    AuthResponse,
    TokenResponse,
    MessageResponse,
    UserResponse,
)
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=MessageResponse, status_code=201)
async def register(
    data: RegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[aioredis.Redis, Depends(get_redis)],
):
    """
    Register a new student with a @saveetha.com email.
    Sends an OTP to the provided email for verification.
    """
    result = await auth_service.register_user(db, redis, data)
    return MessageResponse(**result)


@router.post("/verify-otp", response_model=AuthResponse, status_code=200)
async def verify_otp(
    data: VerifyOTPRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[aioredis.Redis, Depends(get_redis)],
):
    """
    Verify email OTP. Returns JWT tokens on success.
    """
    result = await auth_service.verify_user_otp(db, redis, data.email, data.otp)
    return AuthResponse(**result)


@router.post("/login", response_model=AuthResponse, status_code=200)
async def login(
    data: LoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    redis: Annotated[aioredis.Redis, Depends(get_redis)],
):
    print(f"[DEBUG LOGIN] email='{data.email}' password='{data.password}'", flush=True)
    result = await auth_service.login_user(db, redis, data)
    return AuthResponse(**result)


@router.post("/refresh", response_model=TokenResponse, status_code=200)
async def refresh_token(
    data: RefreshRequest,
    redis: Annotated[aioredis.Redis, Depends(get_redis)],
):
    """
    Exchange a valid refresh token for a new access + refresh token pair.
    Old refresh token is revoked (rotation).
    """
    return await auth_service.refresh_access_token(redis, data.refresh_token)


@router.post("/logout", response_model=MessageResponse, status_code=200)
async def logout(
    current_user: CurrentUser,
    redis: Annotated[aioredis.Redis, Depends(get_redis)],
    authorization: Annotated[Optional[str], Header()] = None,
    x_refresh_token: Annotated[Optional[str], Header(alias="X-Refresh-Token")] = None,
):
    """
    Logout — invalidates the current access and optional refresh token.
    """
    token = authorization.split(" ")[1] if authorization else ""
    await auth_service.logout_user(redis, token, x_refresh_token)
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserResponse, status_code=200)
async def get_me(current_user: CurrentUser):
    """
    Get the currently authenticated user's profile.
    """
    return UserResponse.model_validate(current_user)


@router.put("/fcm-token", response_model=MessageResponse, status_code=200)
async def update_fcm_token(
    data: FCMTokenRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Update the FCM device token for push notifications.
    """
    await auth_service.update_fcm_token(db, current_user.id, data.fcm_token)
    return MessageResponse(message="FCM token updated successfully.")
