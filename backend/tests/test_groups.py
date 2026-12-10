import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_group_creation_discussion_and_resources_flow(client, redis_mock):
    # 1. Register User 1 (Admin)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Nisha Sundaram",
            "email": "nisha@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="333333")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v1 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "nisha@saveetha.com",
            "otp": "333333"
        })
    token1 = v1.json()["tokens"]["access_token"]
    h1 = {"Authorization": f"Bearer {token1}"}

    # 2. Register User 2 (Member)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Vikram Seth",
            "email": "vikram@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="444444")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v2 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "vikram@saveetha.com",
            "otp": "444444"
        })
    token2 = v2.json()["tokens"]["access_token"]
    h2 = {"Authorization": f"Bearer {token2}"}

    # 3. Create Study Group as User 1
    group_res = await client.post("/api/v1/groups/create", json={
        "name": "AI & Deep Learning Study Squad",
        "description": "Weekly discussion, project collaboration, and paper reading group for AI&DS students.",
        "department": "Artificial Intelligence & Data Science (AI&DS)",
        "subject": "Deep Learning"
    }, headers=h1)

    assert group_res.status_code == 201
    group_data = group_res.json()
    group_id = group_data["id"]
    assert group_data["name"] == "AI & Deep Learning Study Squad"
    assert group_data["is_admin"] is True
    assert group_data["member_count"] == 1

    # 4. User 2 discovers groups and joins
    disc_res = await client.get("/api/v1/groups/discover", headers=h2)
    assert disc_res.status_code == 200
    assert disc_res.json()["total"] == 1

    join_res = await client.post(f"/api/v1/groups/{group_id}/join", headers=h2)
    assert join_res.status_code == 200
    assert join_res.json()["member_count"] == 2
    assert join_res.json()["is_member"] is True

    # 5. User 2 posts in group discussion feed
    post_res = await client.post(f"/api/v1/groups/{group_id}/posts", json={
        "content": "Hey everyone! excited to work on CNNs and Transformers together! 🚀"
    }, headers=h2)
    assert post_res.status_code == 201
    post_id = post_res.json()["id"]

    # 6. User 1 reacts with 👍 to post
    react_res = await client.post(f"/api/v1/groups/{group_id}/posts/{post_id}/react", json={
        "emoji": "👍"
    }, headers=h1)
    assert react_res.status_code == 200
    assert react_res.json()["reaction_counts"]["👍"] == 1

    # 7. Check discussion feed
    feed_res = await client.get(f"/api/v1/groups/{group_id}/posts", headers=h1)
    assert feed_res.status_code == 200
    assert len(feed_res.json()) == 1
    assert feed_res.json()[0]["author_name"] == "Vikram Seth"
