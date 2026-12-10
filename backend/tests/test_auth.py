import pytest
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_register_valid_saveetha_email(client, redis_mock):
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        response = await client.post("/api/v1/auth/register", json={
            "name": "Test Student",
            "email": "student@saveetha.com",
            "password": "TestPass123"
        })
    assert response.status_code == 201
    assert "OTP" in response.json()["message"] or "Registration" in response.json()["message"]


@pytest.mark.asyncio
async def test_register_rejects_external_email(client):
    response = await client.post("/api/v1/auth/register", json={
        "name": "External User",
        "email": "user@gmail.com",
        "password": "TestPass123"
    })
    assert response.status_code == 422
    assert "saveetha.com" in response.text


@pytest.mark.asyncio
async def test_register_rejects_weak_password(client):
    response = await client.post("/api/v1/auth/register", json={
        "name": "Test Student",
        "email": "student2@saveetha.com",
        "password": "weakpassword"
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_verify_otp_invalid(client, redis_mock):
    # First register
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Test Student",
            "email": "student3@saveetha.com",
            "password": "TestPass123"
        })
    # Try wrong OTP
    redis_mock.get = AsyncMock(return_value="123456")
    response = await client.post("/api/v1/auth/verify-otp", json={
        "email": "student3@saveetha.com",
        "otp": "000000"
    })
    assert response.status_code == 400
    assert "Invalid" in response.json()["detail"]


@pytest.mark.asyncio
async def test_verify_otp_valid(client, redis_mock):
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Test Student",
            "email": "student4@saveetha.com",
            "password": "TestPass123"
        })
    redis_mock.get = AsyncMock(return_value="654321")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        response = await client.post("/api/v1/auth/verify-otp", json={
            "email": "student4@saveetha.com",
            "otp": "654321"
        })
    assert response.status_code == 200
    data = response.json()
    assert "tokens" in data
    assert "access_token" in data["tokens"]


@pytest.mark.asyncio
async def test_login_unverified_user(client, redis_mock):
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Test Student",
            "email": "student5@saveetha.com",
            "password": "TestPass123"
        })
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        response = await client.post("/api/v1/auth/login", json={
            "email": "student5@saveetha.com",
            "password": "TestPass123"
        })
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_health_endpoint(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
