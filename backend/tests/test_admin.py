import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.db.models import User
from sqlalchemy import update


@pytest.mark.asyncio
async def test_admin_analytics_user_ban_and_moderation_flow(client, db_session, redis_mock):
    # 1. Register Admin User
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Super Admin",
            "email": "admin@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="777888")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v1 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "admin@saveetha.com",
            "otp": "777888"
        })
    token1 = v1.json()["tokens"]["access_token"]
    u1_id = v1.json()["user"]["id"]
    h1 = {"Authorization": f"Bearer {token1}"}

    # Elevate role of admin in test DB session
    await db_session.execute(update(User).where(User.id == u1_id).values(role="admin"))
    await db_session.commit()

    # 2. Register Normal Student
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Spammer Student",
            "email": "spammer@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="999000")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v2 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "spammer@saveetha.com",
            "otp": "999000"
        })
    u2_id = v2.json()["user"]["id"]

    # 3. Admin fetches analytics overview
    analytics_res = await client.get("/api/v1/admin/analytics", headers=h1)
    assert analytics_res.status_code == 200
    assert analytics_res.json()["total_users"] >= 2

    # 4. Admin lists users
    users_res = await client.get("/api/v1/admin/users", headers=h1)
    assert users_res.status_code == 200
    assert len(users_res.json()) >= 2

    # 5. Admin bans spammer user
    ban_res = await client.post(f"/api/v1/admin/users/{u2_id}/ban?reason=Spamming", headers=h1)
    assert ban_res.status_code == 200
    assert "banned" in ban_res.json()["message"]

    # 6. Check audit logs
    audit_res = await client.get("/api/v1/admin/audit-logs", headers=h1)
    assert audit_res.status_code == 200
    assert len(audit_res.json()) >= 1
    assert audit_res.json()[0]["action"] == "ban_user"
