import pytest
import pytest_asyncio
from datetime import datetime, timezone, timedelta
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_event_creation_listing_and_registration_flow(client, redis_mock):
    # 1. Register Organizer (User 1)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Prof. R. Sharma",
            "email": "sharma@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="555555")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v1 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "sharma@saveetha.com",
            "otp": "555555"
        })
    token1 = v1.json()["tokens"]["access_token"]
    h1 = {"Authorization": f"Bearer {token1}"}

    # 2. Register Student (User 2)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Karthik Raja",
            "email": "karthik@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="666666")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v2 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "karthik@saveetha.com",
            "otp": "666666"
        })
    token2 = v2.json()["tokens"]["access_token"]
    h2 = {"Authorization": f"Bearer {token2}"}

    # 3. Create Event as User 1
    future_date = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
    create_res = await client.post("/api/v1/events/create", data={
        "title": "Saveetha AI & Robotics Hackathon 2026",
        "description": "Annual 24-hour hackathon for building AI-powered mobile apps and robotics solutions.",
        "event_type": "hackathon",
        "event_date": future_date,
        "venue": "SIMATS Tech Auditorium",
        "organizer": "Department of AI&DS",
        "max_participants": 100
    }, headers=h1)

    assert create_res.status_code == 201
    ev_data = create_res.json()
    event_id = ev_data["id"]
    assert ev_data["title"] == "Saveetha AI & Robotics Hackathon 2026"
    assert ev_data["event_type"] == "hackathon"
    assert ev_data["is_organizer"] is True

    # 4. Student (User 2) lists events
    list_res = await client.get("/api/v1/events/list?event_type=hackathon", headers=h2)
    assert list_res.status_code == 200
    assert list_res.json()["total"] == 1
    assert list_res.json()["items"][0]["is_registered"] is False

    # 5. Student registers for event
    reg_res = await client.post(f"/api/v1/events/{event_id}/register", headers=h2)
    assert reg_res.status_code == 200
    assert reg_res.json()["is_registered"] is True
    assert reg_res.json()["registration_count"] == 1

    # 6. Verify my-registrations
    my_reg_res = await client.get("/api/v1/events/my-registrations", headers=h2)
    assert my_reg_res.status_code == 200
    assert len(my_reg_res.json()) == 1
    assert my_reg_res.json()[0]["event"]["id"] == event_id
