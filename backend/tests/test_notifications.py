import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_notifications_device_token_creation_and_reading_flow(client, redis_mock):
    # 1. Register Student
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Nikhil Sharma",
            "email": "nikhil@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="555666")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v = await client.post("/api/v1/auth/verify-otp", json={
            "email": "nikhil@saveetha.com",
            "otp": "555666"
        })
    token = v.json()["tokens"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Register FCM Device Token
    dev_res = await client.post("/api/v1/notifications/device-token", json={
        "fcm_token": "fcm_test_token_abc123xyz"
    }, headers=headers)
    assert dev_res.status_code == 200
    assert "registered successfully" in dev_res.json()["message"]

    # 3. Check Initial Unread Count (0)
    cnt1 = await client.get("/api/v1/notifications/unread-count", headers=headers)
    assert cnt1.status_code == 200
    assert cnt1.json()["unread_count"] == 0

    # 4. List Notifications (Empty initially)
    list1 = await client.get("/api/v1/notifications/my", headers=headers)
    assert list1.status_code == 200
    assert len(list1.json()) == 0
