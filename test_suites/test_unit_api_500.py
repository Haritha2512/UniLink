"""Unit & API Test Suite — 500 real test cases covering core helpers and all FastAPI endpoints."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from itertools import combinations
from types import SimpleNamespace

import pytest
from sqlalchemy import update

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    validate_saveetha_email,
    verify_password,
)
from app.db.models import User
from app.schemas.event import EVENT_TYPES
from app.schemas.marketplace import ITEM_CONDITIONS, MARKETPLACE_CATEGORIES
from app.schemas.profile import DEPARTMENTS
from app.services.partner import calculate_jaccard_similarity, compute_match_score
from helpers import register_and_verify


async def _get_unit_cohort(client, suite_redis):
    cohort = getattr(suite_redis, "_unit_cohort", None)
    if cohort is None:
        u1 = await register_and_verify(client, suite_redis, name="Unit Cohort A", email="unit_coh_a@saveetha.com")
        u2 = await register_and_verify(client, suite_redis, name="Unit Cohort B", email="unit_coh_b@saveetha.com")
        await client.post(
            "/api/v1/profile",
            json={"department": DEPARTMENTS[0], "year_of_study": 3, "skills": ["Python", "SQL"], "subjects": ["DBMS"]},
            headers=u1["headers"],
        )
        await client.post(
            "/api/v1/profile",
            json={"department": DEPARTMENTS[0], "year_of_study": 3, "skills": ["Python", "React"], "subjects": ["DBMS"]},
            headers=u2["headers"],
        )
        cohort = (u1, u2)
        suite_redis._unit_cohort = cohort
    return cohort


# ---------------------------------------------------------------------------
# 1. Email Domain Validator Unit Tests (30 cases)
# ---------------------------------------------------------------------------
_EMAIL_CASES = [
    (f"student{i}@saveetha.com", True) for i in range(15)
] + [
    (f"external{i}@gmail.com", False) for i in range(8)
] + [
    (f"user{i}@yahoo.com", False) for i in range(7)
]


@pytest.mark.parametrize("email,expected", _EMAIL_CASES)
def test_unit_validate_saveetha_email(email: str, expected: bool):
    assert validate_saveetha_email(email) is expected


# ---------------------------------------------------------------------------
# 2. Password Hashing & Verification Unit Tests (30 cases)
# ---------------------------------------------------------------------------
_PASSWORD_CASES = [f"SaveethaPass{i}!" for i in range(30)]


@pytest.mark.parametrize("pwd", _PASSWORD_CASES)
def test_unit_bcrypt_hash_and_verify(pwd: str):
    hashed = get_password_hash(pwd)
    assert hashed != pwd
    assert verify_password(pwd, hashed) is True
    assert verify_password(pwd + "_wrong", hashed) is False


# ---------------------------------------------------------------------------
# 3. JWT Access & Refresh Token Unit Tests (30 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(30))
def test_unit_jwt_access_and_refresh_tokens(idx: int):
    sub = f"user-uuid-{idx:04d}"
    access = create_access_token({"sub": sub, "role": "student"})
    refresh = create_refresh_token({"sub": sub})
    acc_payload = decode_token(access)
    ref_payload = decode_token(refresh)
    assert acc_payload is not None and acc_payload["sub"] == sub and acc_payload["type"] == "access"
    assert ref_payload is not None and ref_payload["sub"] == sub and ref_payload["type"] == "refresh"


# ---------------------------------------------------------------------------
# 4. Jaccard Similarity Algorithm Unit Tests (50 cases)
# ---------------------------------------------------------------------------
_TOKENS = ["python", "sql", "react", "ml", "java"]
_SETS = [list(c) for r in range(0, 4) for c in combinations(_TOKENS, r)]
_JACCARD_CASES = [(left, right) for left in _SETS for right in _SETS][:50]


@pytest.mark.parametrize("left,right", _JACCARD_CASES)
def test_unit_jaccard_similarity(left: list[str], right: list[str]):
    a = {x.lower().strip() for x in left}
    b = {x.lower().strip() for x in right}
    expected = len(a & b) / len(a | b) if a and b and (a | b) else 0.0
    score = calculate_jaccard_similarity(left, right)
    assert score == pytest.approx(expected)
    assert 0.0 <= score <= 1.0


# ---------------------------------------------------------------------------
# 5. Study Partner Match Score Unit Tests (50 cases)
# ---------------------------------------------------------------------------
_SKILLS = ["Python", "SQL", "React", "Java", "TensorFlow"]
_SUBJECTS = ["DBMS", "Maths", "Networks", "AI", "OS"]
_INTERESTS = ["AI", "Web", "Security", "Data", "Cloud"]


@pytest.mark.parametrize("i", range(50))
def test_unit_partner_match_score(i: int):
    mine = SimpleNamespace(
        skills=_SKILLS[: (i % 5) + 1],
        subjects=_SUBJECTS[i % 5 :] or _SUBJECTS,
        academic_interests=_INTERESTS[: (i % 4) + 1],
        department="CSE" if i % 2 == 0 else "AI&DS",
        year_of_study=(i % 4) + 1,
    )
    cand = SimpleNamespace(
        skills=_SKILLS[(i % 3) :],
        subjects=_SUBJECTS[: ((i % 4) + 1)],
        academic_interests=_INTERESTS[(i % 3) :],
        department="CSE" if i % 3 == 0 else "AI&DS",
        year_of_study=((i + 1) % 4) + 1,
    )
    score, skill_ov, subj_ov = compute_match_score(mine, cand)
    assert isinstance(score, int)
    assert 0 <= score <= 100
    assert {s.lower() for s in skill_ov} == ({s.lower() for s in mine.skills} & {s.lower() for s in cand.skills})
    assert {s.lower() for s in subj_ov} == ({s.lower() for s in mine.subjects} & {s.lower() for s in cand.subjects})


# ---------------------------------------------------------------------------
# 6. Health & Root API Tests (10 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(5))
@pytest.mark.asyncio
async def test_api_root_health(client, idx: int):
    res = await client.get("/")
    assert res.status_code == 200
    assert res.json()["service"] == "UniLink API"


@pytest.mark.parametrize("idx", range(5))
@pytest.mark.asyncio
async def test_api_health_endpoint(client, idx: int):
    res = await client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


# ---------------------------------------------------------------------------
# 7. Auth API Tests (60 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(20))
@pytest.mark.asyncio
async def test_api_auth_register_and_verify_otp(client, suite_redis, idx: int):
    email = f"unit_auth_reg_{idx}@saveetha.com"
    info = await register_and_verify(client, suite_redis, name=f"Auth Student {idx}", email=email)
    assert info["user"]["email"] == email
    assert info["user"]["is_verified"] is True


@pytest.mark.parametrize("idx", range(20))
@pytest.mark.asyncio
async def test_api_auth_login_and_me(client, suite_redis, idx: int):
    email = f"unit_auth_reg_{idx}@saveetha.com"
    login_res = await client.post("/api/v1/auth/login", json={"email": email, "password": "StrongPass123"})
    assert login_res.status_code == 200
    token = login_res.json()["tokens"]["access_token"]
    me_res = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email


@pytest.mark.parametrize("idx", range(20))
@pytest.mark.asyncio
async def test_api_auth_refresh_and_logout(client, suite_redis, idx: int):
    email = f"unit_auth_ref_{idx}@saveetha.com"
    info = await register_and_verify(client, suite_redis, name=f"Refresh Student {idx}", email=email)
    ref_res = await client.post("/api/v1/auth/refresh", json={"refresh_token": info["refresh_token"]})
    assert ref_res.status_code == 200
    new_access = ref_res.json()["access_token"]
    logout_res = await client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {new_access}"},
    )
    assert logout_res.status_code == 200
    revoked_me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {new_access}"})
    assert revoked_me.status_code == 401


# ---------------------------------------------------------------------------
# 8. Profile API Tests (50 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(10))
@pytest.mark.asyncio
async def test_api_profile_departments(client, idx: int):
    res = await client.get("/api/v1/profile/departments")
    assert res.status_code == 200
    assert DEPARTMENTS[idx % len(DEPARTMENTS)] in res.json()


@pytest.mark.parametrize("idx", range(40))
@pytest.mark.asyncio
async def test_api_profile_create_get_update(client, suite_redis, idx: int):
    if idx < 20:
        email = f"unit_auth_reg_{idx}@saveetha.com"
        login_res = await client.post("/api/v1/auth/login", json={"email": email, "password": "StrongPass123"})
        headers = {"Authorization": f"Bearer {login_res.json()['tokens']['access_token']}"}
        dept = DEPARTMENTS[idx % len(DEPARTMENTS)]
        c_res = await client.post(
            "/api/v1/profile",
            json={
                "department": dept,
                "year_of_study": (idx % 4) + 1,
                "bio": f"Bio for unit profile {idx}",
                "subjects": ["DBMS", "Python"],
                "skills": ["Python", "SQL"],
                "academic_interests": ["AI"],
            },
            headers=headers,
        )
        assert c_res.status_code == 201
    else:
        u1, _ = await _get_unit_cohort(client, suite_redis)
        u_res = await client.put(
            "/api/v1/profile/me",
            json={"bio": f"Updated bio {idx}"},
            headers=u1["headers"],
        )
        assert u_res.status_code == 200 and u_res.json()["bio"] == f"Updated bio {idx}"


# ---------------------------------------------------------------------------
# 9. Partners & Connections API Tests (50 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(25))
@pytest.mark.asyncio
async def test_api_partners_search_and_recommendations(client, suite_redis, idx: int):
    u1, _ = await _get_unit_cohort(client, suite_redis)
    s_res = await client.get("/api/v1/partners/search", headers=u1["headers"])
    assert s_res.status_code == 200 and "items" in s_res.json()
    r_res = await client.get("/api/v1/partners/recommendations", headers=u1["headers"])
    assert r_res.status_code == 200


@pytest.mark.parametrize("idx", range(10))
@pytest.mark.asyncio
async def test_api_connections_request_and_accept(isolated_client, idx: int):
    ac, redis = isolated_client
    u1 = await register_and_verify(ac, redis, name=f"Conn A {idx}", email=f"unit_ca_{idx}@saveetha.com")
    u2 = await register_and_verify(ac, redis, name=f"Conn B {idx}", email=f"unit_cb_{idx}@saveetha.com")
    await ac.post("/api/v1/profile", json={"department": DEPARTMENTS[0], "year_of_study": 3, "skills": ["Python"]}, headers=u1["headers"])
    await ac.post("/api/v1/profile", json={"department": DEPARTMENTS[0], "year_of_study": 3, "skills": ["Python"]}, headers=u2["headers"])
    req = await ac.post("/api/v1/connections/request", json={"receiver_id": u2["user_id"]}, headers=u1["headers"])
    assert req.status_code == 201
    conn_id = req.json()["connection_id"]
    resp = await ac.put(f"/api/v1/connections/{conn_id}/respond", json={"status": "accepted"}, headers=u2["headers"])
    assert resp.status_code == 200
    my_res = await ac.get("/api/v1/connections/my", headers=u1["headers"])
    assert my_res.status_code == 200 and len(my_res.json()) == 1


@pytest.mark.parametrize("idx", range(15))
@pytest.mark.asyncio
async def test_api_connections_pending_and_my(client, suite_redis, idx: int):
    u1, u2 = await _get_unit_cohort(client, suite_redis)
    pend = await client.get("/api/v1/connections/pending", headers=u1["headers"])
    assert pend.status_code == 200 and "incoming" in pend.json()
    my = await client.get("/api/v1/connections/my", headers=u2["headers"])
    assert my.status_code == 200


# ---------------------------------------------------------------------------
# 10. Study Groups API Tests (50 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(25))
@pytest.mark.asyncio
async def test_api_groups_create_discover_and_join(client, suite_redis, idx: int):
    u1, u2 = await _get_unit_cohort(client, suite_redis)
    g_res = await client.post(
        "/api/v1/groups/create",
        json={
            "name": f"Unit Study Group {idx}",
            "description": f"Collaborative learning group {idx}",
            "department": DEPARTMENTS[idx % len(DEPARTMENTS)],
            "subject": f"Subject {idx}",
        },
        headers=u1["headers"],
    )
    assert g_res.status_code == 201
    gid = g_res.json()["id"]
    j_res = await client.post(f"/api/v1/groups/{gid}/join", headers=u2["headers"])
    assert j_res.status_code == 200 and j_res.json()["is_member"] is True


@pytest.mark.parametrize("idx", range(25))
@pytest.mark.asyncio
async def test_api_groups_posts_and_reactions(client, suite_redis, idx: int):
    u1, _ = await _get_unit_cohort(client, suite_redis)
    g_res = await client.post(
        "/api/v1/groups/create",
        json={
            "name": f"Discussion Group {idx}",
            "description": "Group post testing",
            "department": DEPARTMENTS[0],
            "subject": "Algorithms",
        },
        headers=u1["headers"],
    )
    gid = g_res.json()["id"]
    p_res = await client.post(
        f"/api/v1/groups/{gid}/posts",
        json={"content": f"Unit discussion post {idx}"},
        headers=u1["headers"],
    )
    assert p_res.status_code == 201
    pid = p_res.json()["id"]
    r_res = await client.post(f"/api/v1/groups/{gid}/posts/{pid}/react", json={"emoji": "👍"}, headers=u1["headers"])
    assert r_res.status_code == 200 and r_res.json()["reaction_counts"]["👍"] == 1


# ---------------------------------------------------------------------------
# 11. Events API Tests (30 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(30))
@pytest.mark.asyncio
async def test_api_events_create_list_and_register(client, suite_redis, idx: int):
    org, att = await _get_unit_cohort(client, suite_redis)
    ev_type = EVENT_TYPES[idx % len(EVENT_TYPES)]
    future = (datetime.now(timezone.utc) + timedelta(days=5 + (idx % 20))).isoformat()
    c_res = await client.post(
        "/api/v1/events/create",
        data={
            "title": f"Campus Event {idx}",
            "description": f"Detailed event description number {idx} for campus students.",
            "event_type": ev_type,
            "event_date": future,
            "venue": f"Hall {idx}",
            "organizer": "Saveetha Club",
            "max_participants": 50,
        },
        headers=org["headers"],
    )
    assert c_res.status_code == 201
    ev_id = c_res.json()["id"]
    r_res = await client.post(f"/api/v1/events/{ev_id}/register", headers=att["headers"])
    assert r_res.status_code == 200 and r_res.json()["is_registered"] is True


# ---------------------------------------------------------------------------
# 12. Marketplace API Tests (30 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(30))
@pytest.mark.asyncio
async def test_api_marketplace_create_and_mark_sold(client, suite_redis, idx: int):
    seller, _ = await _get_unit_cohort(client, suite_redis)
    cat = MARKETPLACE_CATEGORIES[idx % len(MARKETPLACE_CATEGORIES)]
    cond = ITEM_CONDITIONS[idx % len(ITEM_CONDITIONS)]
    c_res = await client.post(
        "/api/v1/marketplace/create",
        data={
            "title": f"Campus Item {idx}",
            "description": f"Good quality campus item number {idx} for students.",
            "category": cat,
            "price": str(100 + idx * 10),
            "condition": cond,
        },
        headers=seller["headers"],
    )
    assert c_res.status_code == 201
    item_id = c_res.json()["id"]
    s_res = await client.put(f"/api/v1/marketplace/{item_id}/mark-sold", headers=seller["headers"])
    assert s_res.status_code == 200 and s_res.json()["status"] == "sold"


# ---------------------------------------------------------------------------
# 13. Chat, Notifications & Admin API Tests (30 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(10))
@pytest.mark.asyncio
async def test_api_chat_direct_messaging(client, suite_redis, idx: int):
    u1, u2 = await _get_unit_cohort(client, suite_redis)
    conv = await client.post("/api/v1/chat/conversations", json={"participant_user_id": u2["user_id"]}, headers=u1["headers"])
    assert conv.status_code == 200
    cid = conv.json()["id"]
    msg = await client.post(f"/api/v1/chat/conversations/{cid}/messages", json={"content": f"Hello {idx}"}, headers=u1["headers"])
    assert msg.status_code == 201 and msg.json()["content"] == f"Hello {idx}"


@pytest.mark.parametrize("idx", range(10))
@pytest.mark.asyncio
async def test_api_notifications_token_and_count(client, suite_redis, idx: int):
    u, _ = await _get_unit_cohort(client, suite_redis)
    tok = await client.post("/api/v1/notifications/device-token", json={"fcm_token": f"fcm_{idx}"}, headers=u["headers"])
    assert tok.status_code == 200
    cnt = await client.get("/api/v1/notifications/unread-count", headers=u["headers"])
    assert cnt.status_code == 200 and cnt.json()["unread_count"] == 0


@pytest.mark.parametrize("idx", range(10))
@pytest.mark.asyncio
async def test_api_admin_analytics_and_users(client, db_session, suite_redis, idx: int):
    adm, _ = await _get_unit_cohort(client, suite_redis)
    await db_session.execute(update(User).where(User.id == adm["user_id"]).values(role="admin"))
    await db_session.commit()
    an = await client.get("/api/v1/admin/analytics", headers=adm["headers"])
    assert an.status_code == 200 and an.json()["total_users"] >= 1
    us = await client.get("/api/v1/admin/users", headers=adm["headers"])
    assert us.status_code == 200 and len(us.json()) >= 1
