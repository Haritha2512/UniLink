import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock
from app.schemas.profile import DEPARTMENTS


@pytest.mark.asyncio
async def test_get_departments(client):
    response = await client.get("/api/v1/profile/departments")
    assert response.status_code == 200
    deps = response.json()
    assert isinstance(deps, list)
    assert "Computer Science & Engineering (CSE)" in deps


@pytest.mark.asyncio
async def test_profile_flow(client, redis_mock):
    # 1. Register & verify user
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Arun Kumar",
            "email": "arunkumar@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="123456")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        verify_res = await client.post("/api/v1/auth/verify-otp", json={
            "email": "arunkumar@saveetha.com",
            "otp": "123456"
        })

    assert verify_res.status_code == 200
    token = verify_res.json()["tokens"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Check profile before creation (should return 404)
    me_res = await client.get("/api/v1/profile/me", headers=headers)
    assert me_res.status_code == 404

    # 3. Create profile
    profile_data = {
        "department": "Artificial Intelligence & Data Science (AI&DS)",
        "year_of_study": 3,
        "bio": "Passionate about ML, Neural Networks, and Web3.",
        "subjects": ["Machine Learning", "Deep Learning", "Data Structures"],
        "academic_interests": ["Artificial Intelligence", "Computer Vision"],
        "skills": ["Python", "PyTorch", "React", "FastAPI"],
        "career_interests": ["AI Engineer", "Data Scientist"],
        "availability": {"weekdays": "Evening", "weekends": "All Day"}
    }

    create_res = await client.post("/api/v1/profile", json=profile_data, headers=headers)
    assert create_res.status_code == 201
    created_p = create_res.json()
    assert created_p["department"] == "Artificial Intelligence & Data Science (AI&DS)"
    assert created_p["year_of_study"] == 3
    assert "Python" in created_p["skills"]
    assert created_p["name"] == "Arun Kumar"

    # 4. Fetch my profile
    get_me = await client.get("/api/v1/profile/me", headers=headers)
    assert get_me.status_code == 200
    assert get_me.json()["bio"] == "Passionate about ML, Neural Networks, and Web3."

    # 5. Update profile
    update_res = await client.put("/api/v1/profile/me", json={
        "year_of_study": 4,
        "bio": "Senior AI Student looking for research collaborators."
    }, headers=headers)
    assert update_res.status_code == 200
    assert update_res.json()["year_of_study"] == 4
    assert update_res.json()["bio"] == "Senior AI Student looking for research collaborators."
