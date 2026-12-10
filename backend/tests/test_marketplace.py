import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, patch, MagicMock


@pytest.mark.asyncio
async def test_marketplace_listing_creation_search_and_mark_sold(client, redis_mock):
    # 1. Register Seller (User 1)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Ananya Roy",
            "email": "ananya@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="777777")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v1 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "ananya@saveetha.com",
            "otp": "777777"
        })
    token1 = v1.json()["tokens"]["access_token"]
    h1 = {"Authorization": f"Bearer {token1}"}

    # 2. Register Buyer (User 2)
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        await client.post("/api/v1/auth/register", json={
            "name": "Rahul Verma",
            "email": "rahulv@saveetha.com",
            "password": "TestPassword123"
        })

    redis_mock.get = AsyncMock(return_value="888888")
    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        v2 = await client.post("/api/v1/auth/verify-otp", json={
            "email": "rahulv@saveetha.com",
            "otp": "888888"
        })
    token2 = v2.json()["tokens"]["access_token"]
    h2 = {"Authorization": f"Bearer {token2}"}

    # 3. Create Marketplace Listing as User 1
    create_res = await client.post("/api/v1/marketplace/create", data={
        "title": "Engineering Physics Textbook (Latest Edition)",
        "description": "Clean condition with no highlight marks. Perfect for 1st year B.Tech students.",
        "category": "Textbooks",
        "price": "450.0",
        "condition": "Like New"
    }, headers=h1)

    assert create_res.status_code == 201
    item_data = create_res.json()
    item_id = item_data["id"]
    assert item_data["title"] == "Engineering Physics Textbook (Latest Edition)"
    assert item_data["price"] == 450.0
    assert item_data["status"] == "available"
    assert item_data["is_seller"] is True

    # 4. Buyer searches for Textbooks
    search_res = await client.get("/api/v1/marketplace/list?category=Textbooks", headers=h2)
    assert search_res.status_code == 200
    assert search_res.json()["total"] == 1
    assert search_res.json()["items"][0]["is_seller"] is False

    # 5. Seller marks item as sold
    sold_res = await client.put(f"/api/v1/marketplace/{item_id}/mark-sold", headers=h1)
    assert sold_res.status_code == 200
    assert sold_res.json()["status"] == "sold"

    # 6. Check my-listings
    my_res = await client.get("/api/v1/marketplace/my-listings", headers=h1)
    assert my_res.status_code == 200
    assert len(my_res.json()) == 1
    assert my_res.json()[0]["status"] == "sold"
