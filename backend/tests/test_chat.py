import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_chat_conversation_creation_message_sending_and_reading_flow(client, redis_mock):
    # 1. Register Student 1
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Kavya Menon",
            "email": "kavya@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="111222")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v1 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "kavya@saveetha.com",
            "otp": "111222"
        })
    token1 = v1.json()["tokens"]["access_token"]
    u1_id = v1.json()["user"]["id"]
    h1 = {"Authorization": f"Bearer {token1}"}

    # 2. Register Student 2
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Siddharth Das",
            "email": "siddharth@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="333444")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v2 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "siddharth@saveetha.com",
            "otp": "333444"
        })
    token2 = v2.json()["tokens"]["access_token"]
    u2_id = v2.json()["user"]["id"]
    h2 = {"Authorization": f"Bearer {token2}"}

    # 3. Create or Get 1-on-1 Conversation as User 1 with User 2
    conv_res = await client.post("/api/v1/chat/conversations", json={
        "participant_user_id": u2_id
    }, headers=h1)

    assert conv_res.status_code == 200
    conv_data = conv_res.json()
    conv_id = conv_data["id"]
    assert conv_data["type"] == "direct"
    assert len(conv_data["participants"]) == 2

    # 4. User 1 sends message to User 2
    msg_res = await client.post(f"/api/v1/chat/conversations/{conv_id}/messages", json={
        "content": "Hey Siddharth! Want to partner up for the AI Hackathon?"
    }, headers=h1)

    assert msg_res.status_code == 201
    assert msg_res.json()["content"] == "Hey Siddharth! Want to partner up for the AI Hackathon?"
    assert msg_res.json()["is_mine"] is True

    # 5. User 2 lists conversations and checks unread badge
    my_convs_res = await client.get("/api/v1/chat/conversations", headers=h2)
    assert my_convs_res.status_code == 200
    assert len(my_convs_res.json()) == 1
    assert my_convs_res.json()[0]["unread_count"] == 1

    # 6. User 2 fetches message history and marks read
    hist_res = await client.get(f"/api/v1/chat/conversations/{conv_id}/messages", headers=h2)
    assert hist_res.status_code == 200
    assert len(hist_res.json()) == 1
    assert hist_res.json()[0]["is_mine"] is False

    read_res = await client.post(f"/api/v1/chat/conversations/{conv_id}/read", headers=h2)
    assert read_res.status_code == 200

    # Verify unread count is 0 after mark read
    my_convs_res2 = await client.get("/api/v1/chat/conversations", headers=h2)
    assert my_convs_res2.json()[0]["unread_count"] == 0
