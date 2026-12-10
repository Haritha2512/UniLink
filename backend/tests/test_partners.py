import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_partner_recommendation_and_connection_flow(client, redis_mock):
    # 1. Register Student A (User 1)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Siddharth Verma",
            "email": "siddharth@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="111111")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v1 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "siddharth@saveetha.com",
            "otp": "111111"
        })
    token1 = v1.json()["tokens"]["access_token"]
    user1_id = v1.json()["user"]["id"]
    h1 = {"Authorization": f"Bearer {token1}"}

    # Setup Profile 1
    await client.post("/api/v1/profile", json={
        "department": "Computer Science & Engineering (CSE)",
        "year_of_study": 3,
        "bio": "Competitive programmer & React developer",
        "subjects": ["DBMS", "Operating Systems", "Python"],
        "skills": ["Python", "C++", "React"],
        "academic_interests": ["Algorithms", "Web Development"]
    }, headers=h1)

    # 2. Register Student B (User 2)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Kavya Reddy",
            "email": "kavya@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="222222")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v2 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "kavya@saveetha.com",
            "otp": "222222"
        })
    token2 = v2.json()["tokens"]["access_token"]
    user2_id = v2.json()["user"]["id"]
    h2 = {"Authorization": f"Bearer {token2}"}

    # Setup Profile 2
    await client.post("/api/v1/profile", json={
        "department": "Computer Science & Engineering (CSE)",
        "year_of_study": 3,
        "bio": "AI enthusiast and Python developer",
        "subjects": ["DBMS", "Machine Learning", "Python"],
        "skills": ["Python", "PyTorch", "React"],
        "academic_interests": ["Algorithms", "AI"]
    }, headers=h2)

    # 3. Search partners as Student A
    search_res = await client.get("/api/v1/partners/search", headers=h1)
    assert search_res.status_code == 200
    data = search_res.json()
    assert data["total"] == 1
    partner = data["items"][0]
    assert partner["name"] == "Kavya Reddy"
    assert partner["match_percentage"] == 48  # Expected from the documented weighted Jaccard formula for these profiles.
    assert "Python" in partner["overlapping_skills"]
    assert partner["connection_status"] == "none"

    # 4. Student A sends connection request to Student B
    req_res = await client.post("/api/v1/connections/request", json={"receiver_id": user2_id}, headers=h1)
    assert req_res.status_code == 201
    conn_id = req_res.json()["connection_id"]

    # 5. Student B checks pending requests
    pending_res = await client.get("/api/v1/connections/pending", headers=h2)
    assert pending_res.status_code == 200
    inc = pending_res.json()["incoming"]
    assert len(inc) == 1
    assert inc[0]["other_user"]["name"] == "Siddharth Verma"

    # 6. Student B accepts connection request
    respond_res = await client.put(f"/api/v1/connections/{conn_id}/respond", json={"status": "accepted"}, headers=h2)
    assert respond_res.status_code == 200

    # 7. Verify active connections for both students
    my_conn1 = await client.get("/api/v1/connections/my", headers=h1)
    assert my_conn1.status_code == 200
    assert len(my_conn1.json()) == 1
    assert my_conn1.json()[0]["other_user"]["name"] == "Kavya Reddy"

    my_conn2 = await client.get("/api/v1/connections/my", headers=h2)
    assert my_conn2.status_code == 200
    assert len(my_conn2.json()) == 1
    assert my_conn2.json()[0]["other_user"]["name"] == "Siddharth Verma"
