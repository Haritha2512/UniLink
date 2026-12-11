"""Full E2E Test Suite — 500 end-to-end multi-step user journeys across UniLink."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.schemas.event import EVENT_TYPES
from app.schemas.marketplace import ITEM_CONDITIONS, MARKETPLACE_CATEGORIES
from app.schemas.profile import DEPARTMENTS
from helpers import register_and_verify


async def _get_e2e_cohort(client, suite_redis):
    cohort = getattr(suite_redis, "_e2e_cohort", None)
    if cohort is None:
        u1 = await register_and_verify(client, suite_redis, name="E2E Student One", email="e2e_s1@saveetha.com")
        u2 = await register_and_verify(client, suite_redis, name="E2E Student Two", email="e2e_s2@saveetha.com")
        await client.post(
            "/api/v1/profile",
            json={
                "department": "Computer Science & Engineering (CSE)",
                "year_of_study": 3,
                "bio": "Fullstack & AI student",
                "skills": ["Python", "React", "FastAPI"],
                "subjects": ["DBMS", "Algorithms"],
                "academic_interests": ["AI", "Systems"],
            },
            headers=u1["headers"],
        )
        await client.post(
            "/api/v1/profile",
            json={
                "department": "Computer Science & Engineering (CSE)",
                "year_of_study": 3,
                "bio": "ML & Mobile student",
                "skills": ["Python", "Kotlin", "FastAPI"],
                "subjects": ["DBMS", "Machine Learning"],
                "academic_interests": ["AI", "Android"],
            },
            headers=u2["headers"],
        )
        cohort = (u1, u2)
        suite_redis._e2e_cohort = cohort
    return cohort


# ---------------------------------------------------------------------------
# 1. Student Onboarding & Profile Lifecycle (100 cases: 40 + 60)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(40))
@pytest.mark.asyncio
async def test_e2e_onboarding_register_verify_login_profile(client, suite_redis, idx: int):
    email = f"e2e_onboard_{idx}@saveetha.com"
    await register_and_verify(client, suite_redis, name=f"Onboard Student {idx}", email=email)

    login_res = await client.post("/api/v1/auth/login", json={"email": email, "password": "StrongPass123"})
    assert login_res.status_code == 200
    headers = {"Authorization": f"Bearer {login_res.json()['tokens']['access_token']}"}

    dept = DEPARTMENTS[idx % len(DEPARTMENTS)]
    p_res = await client.post(
        "/api/v1/profile",
        json={"department": dept, "year_of_study": (idx % 4) + 1, "skills": ["Python", "SQL"]},
        headers=headers,
    )
    assert p_res.status_code == 201 and p_res.json()["department"] == dept


@pytest.mark.parametrize("idx", range(60))
@pytest.mark.asyncio
async def test_e2e_profile_update_and_public_view_cycle(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    new_bio = f"E2E updated research bio iteration {idx}"
    upd = await client.put("/api/v1/profile/me", json={"bio": new_bio}, headers=u1["headers"])
    assert upd.status_code == 200 and upd.json()["bio"] == new_bio
    view = await client.get(f"/api/v1/profile/{u1['user_id']}", headers=u2["headers"])
    assert view.status_code == 200 and view.json()["bio"] == new_bio


# ---------------------------------------------------------------------------
# 2. Study Partner Discovery & Connections (100 cases: 50 + 10 + 40)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_partner_discovery_and_match_ranking(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    endpoint = "/api/v1/partners/search" if idx % 2 == 0 else "/api/v1/partners/recommendations"
    res = await client.get(endpoint, headers=u1["headers"])
    assert res.status_code == 200
    items = res.json()["items"]
    assert any(p["id"] == u2["user_id"] and p["match_percentage"] > 0 for p in items)


@pytest.mark.parametrize("idx", range(10))
@pytest.mark.asyncio
async def test_e2e_connection_request_pending_accept_cycle(isolated_client, idx: int):
    ac, redis = isolated_client
    a = await register_and_verify(ac, redis, name=f"E2E CA {idx}", email=f"e2eca_{idx}@saveetha.com")
    b = await register_and_verify(ac, redis, name=f"E2E CB {idx}", email=f"e2ecb_{idx}@saveetha.com")
    await ac.post("/api/v1/profile", json={"department": "Computer Science & Engineering (CSE)", "year_of_study": 3, "skills": ["Python"]}, headers=a["headers"])
    await ac.post("/api/v1/profile", json={"department": "Computer Science & Engineering (CSE)", "year_of_study": 3, "skills": ["Python"]}, headers=b["headers"])
    req = await ac.post("/api/v1/connections/request", json={"receiver_id": b["user_id"]}, headers=a["headers"])
    assert req.status_code == 201
    cid = req.json()["connection_id"]
    pend = await ac.get("/api/v1/connections/pending", headers=b["headers"])
    assert len(pend.json()["incoming"]) == 1
    acc = await ac.put(f"/api/v1/connections/{cid}/respond", json={"status": "accepted"}, headers=b["headers"])
    assert acc.status_code == 200
    my = await ac.get("/api/v1/connections/my", headers=a["headers"])
    assert len(my.json()) == 1


@pytest.mark.parametrize("idx", range(40))
@pytest.mark.asyncio
async def test_e2e_connection_status_and_pending_listing(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    pend = await client.get("/api/v1/connections/pending", headers=u1["headers"])
    assert pend.status_code == 200 and "incoming" in pend.json() and "outgoing" in pend.json()
    my = await client.get("/api/v1/connections/my", headers=u2["headers"])
    assert my.status_code == 200


# ---------------------------------------------------------------------------
# 3. Study Groups Collaboration Journey (100 cases: 50 + 50)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_group_create_discover_join_and_leave(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    g = await client.post(
        "/api/v1/groups/create",
        json={
            "name": f"E2E Squad {idx}",
            "description": f"E2E collaboration squad {idx}",
            "department": DEPARTMENTS[idx % len(DEPARTMENTS)],
            "subject": f"Topic {idx}",
        },
        headers=u1["headers"],
    )
    assert g.status_code == 201
    gid = g.json()["id"]
    j = await client.post(f"/api/v1/groups/{gid}/join", headers=u2["headers"])
    assert j.status_code == 200 and j.json()["is_member"] is True
    leave = await client.post(f"/api/v1/groups/{gid}/leave", headers=u2["headers"])
    assert leave.status_code == 200


@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_group_post_react_and_feed_retrieval(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    g = await client.post(
        "/api/v1/groups/create",
        json={
            "name": f"E2E Feed Group {idx}",
            "description": "Discussion feed E2E",
            "department": DEPARTMENTS[0],
            "subject": "Distributed Systems",
        },
        headers=u1["headers"],
    )
    gid = g.json()["id"]
    await client.post(f"/api/v1/groups/{gid}/join", headers=u2["headers"])
    p = await client.post(f"/api/v1/groups/{gid}/posts", json={"content": f"E2E message {idx}"}, headers=u2["headers"])
    assert p.status_code == 201
    pid = p.json()["id"]
    react = await client.post(f"/api/v1/groups/{gid}/posts/{pid}/react", json={"emoji": "🔥"}, headers=u1["headers"])
    assert react.status_code == 200 and react.json()["reaction_counts"]["🔥"] == 1
    feed = await client.get(f"/api/v1/groups/{gid}/posts", headers=u1["headers"])
    assert feed.status_code == 200 and len(feed.json()) == 1


# ---------------------------------------------------------------------------
# 4. Events & Marketplace End-to-End Journeys (100 cases: 50 + 50)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_event_publish_register_and_unregister(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    future = (datetime.now(timezone.utc) + timedelta(days=10 + (idx % 15))).isoformat()
    ev = await client.post(
        "/api/v1/events/create",
        data={
            "title": f"E2E Event {idx}",
            "description": f"Saveetha campus E2E event number {idx} with full details.",
            "event_type": EVENT_TYPES[idx % len(EVENT_TYPES)],
            "event_date": future,
            "venue": f"Auditorium {idx}",
            "organizer": "UniLink E2E",
            "max_participants": 200,
        },
        headers=u1["headers"],
    )
    assert ev.status_code == 201
    eid = ev.json()["id"]
    reg = await client.post(f"/api/v1/events/{eid}/register", headers=u2["headers"])
    assert reg.status_code == 200 and reg.json()["is_registered"] is True
    unreg = await client.delete(f"/api/v1/events/{eid}/register", headers=u2["headers"])
    assert unreg.status_code == 200


@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_marketplace_publish_browse_and_sold(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    cat = MARKETPLACE_CATEGORIES[idx % len(MARKETPLACE_CATEGORIES)]
    cond = ITEM_CONDITIONS[idx % len(ITEM_CONDITIONS)]
    cr = await client.post(
        "/api/v1/marketplace/create",
        data={
            "title": f"E2E Listing {idx}",
            "description": f"Verified student marketplace item {idx} in great shape.",
            "category": cat,
            "price": str(50 + idx * 5),
            "condition": cond,
        },
        headers=u1["headers"],
    )
    assert cr.status_code == 201
    lid = cr.json()["id"]
    detail = await client.get(f"/api/v1/marketplace/{lid}", headers=u2["headers"])
    assert detail.status_code == 200 and detail.json()["is_seller"] is False
    sold = await client.put(f"/api/v1/marketplace/{lid}/mark-sold", headers=u1["headers"])
    assert sold.status_code == 200 and sold.json()["status"] == "sold"


# ---------------------------------------------------------------------------
# 5. Messaging, Notifications & Session Lifecycle (100 cases: 50 + 50)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_chat_send_read_and_notifications(client, suite_redis, idx: int):
    u1, u2 = await _get_e2e_cohort(client, suite_redis)
    conv = await client.post("/api/v1/chat/conversations", json={"participant_user_id": u2["user_id"]}, headers=u1["headers"])
    assert conv.status_code == 200
    cid = conv.json()["id"]
    msg = await client.post(f"/api/v1/chat/conversations/{cid}/messages", json={"content": f"E2E Chat {idx}"}, headers=u1["headers"])
    assert msg.status_code == 201
    read = await client.post(f"/api/v1/chat/conversations/{cid}/read", headers=u2["headers"])
    assert read.status_code == 200
    notifs = await client.get("/api/v1/notifications/my", headers=u2["headers"])
    assert notifs.status_code == 200


@pytest.mark.parametrize("idx", range(50))
@pytest.mark.asyncio
async def test_e2e_token_refresh_and_session_verification(client, suite_redis, idx: int):
    # First 10 perform full refresh + logout revocation; remaining 40 verify active session + device token update
    if idx < 10:
        fresh = await register_and_verify(client, suite_redis, name=f"E2E Sess {idx}", email=f"e2e_sess_{idx}@saveetha.com")
        ref = await client.post("/api/v1/auth/refresh", json={"refresh_token": fresh["refresh_token"]})
        assert ref.status_code == 200
        tok = ref.json()["access_token"]
        out = await client.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {tok}"})
        assert out.status_code == 200
        chk = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tok}"})
        assert chk.status_code == 401
    else:
        u1, _ = await _get_e2e_cohort(client, suite_redis)
        fcm = await client.put("/api/v1/auth/fcm-token", json={"fcm_token": f"e2e_fcm_{idx}"}, headers=u1["headers"])
        assert fcm.status_code == 200
        me = await client.get("/api/v1/auth/me", headers=u1["headers"])
        assert me.status_code == 200
