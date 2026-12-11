"""Shared async test helpers for UniLink 500-case suites."""
from __future__ import annotations

from typing import Any


async def register_and_verify(
    client,
    redis,
    *,
    name: str,
    email: str,
    password: str = "StrongPass123",
) -> dict[str, Any]:
    """Register a Saveetha student, read the generated OTP from Redis, and verify."""
    reg_res = await client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert reg_res.status_code == 201, f"Registration failed: {reg_res.text}"

    otp = await redis.get(f"otp:{email.lower()}")
    assert otp is not None and len(otp) == 6, f"Missing OTP for {email}"

    verify_res = await client.post(
        "/api/v1/auth/verify-otp",
        json={"email": email.lower(), "otp": otp},
    )
    assert verify_res.status_code == 200, f"OTP verification failed: {verify_res.text}"
    payload = verify_res.json()
    token = payload["tokens"]["access_token"]
    refresh = payload["tokens"]["refresh_token"]
    return {
        "user": payload["user"],
        "user_id": payload["user"]["id"],
        "access_token": token,
        "refresh_token": refresh,
        "headers": {"Authorization": f"Bearer {token}"},
    }
