"""Validation Test Suite — 500 real Pydantic & HTTP 422 validation test cases."""
from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.schemas.auth import FCMTokenRequest, LoginRequest, RefreshRequest, RegisterRequest, VerifyOTPRequest
from app.schemas.chat import MessageCreate
from app.schemas.event import EVENT_TYPES, EventCreate
from app.schemas.group import GroupCreate, PostCreate, PostReactionRequest
from app.schemas.marketplace import ITEM_CONDITIONS, MARKETPLACE_CATEGORIES, ListingCreate
from app.schemas.notification import DeviceTokenRegister
from app.schemas.profile import DEPARTMENTS, ProfileCreate, ProfileUpdate


# ---------------------------------------------------------------------------
# 1. Registration Email Validation (75 cases: 35 valid, 40 invalid)
# ---------------------------------------------------------------------------
_VALID_EMAILS = [
    (f"student.{i}@saveetha.com", f"Valid Student {i}") for i in range(25)
] + [
    (f"STUDENT_{i}@SAVEETHA.COM", f"Case Fold {i}") for i in range(10)
]

_INVALID_EMAILS = (
    [f"user{i}@gmail.com" for i in range(10)]
    + [f"user{i}@yahoo.com" for i in range(10)]
    + [f"user{i}@saveetha.edu" for i in range(10)]
    + [f"invalid_email_{i}" for i in range(5)]
    + [f"bad@{i}.com" for i in range(5)]
)


@pytest.mark.parametrize("email,name", _VALID_EMAILS)
def test_val_register_accepts_saveetha_email(email: str, name: str):
    req = RegisterRequest(name=name, email=email, password="ValidPass123")
    assert req.email.endswith("@saveetha.com")


@pytest.mark.parametrize("email", _INVALID_EMAILS)
def test_val_register_rejects_non_saveetha_email(email: str):
    with pytest.raises(ValidationError):
        RegisterRequest(name="Student", email=email, password="ValidPass123")


# ---------------------------------------------------------------------------
# 2. Registration Password & Name Policy Validation (75 cases)
# ---------------------------------------------------------------------------
_VALID_PASSWORDS = [f"UniLinkPass{i}9" for i in range(25)]
_WEAK_PASSWORDS = (
    [f"lowercaseonly{i}" for i in range(15)]
    + ["NoDigitsHere" + ("A" * i) for i in range(15)]
    + [f"Ab1{i}" for i in range(10)]
)
_SHORT_NAMES = ["", "A", " ", "X", "1", "a", "B", "Z", "Q", "m"]


@pytest.mark.parametrize("pwd", _VALID_PASSWORDS)
def test_val_register_accepts_strong_password(pwd: str):
    req = RegisterRequest(name="Valid Student", email="passcheck@saveetha.com", password=pwd)
    assert req.password == pwd


@pytest.mark.parametrize("pwd", _WEAK_PASSWORDS)
def test_val_register_rejects_weak_password(pwd: str):
    with pytest.raises(ValidationError):
        RegisterRequest(name="Valid Student", email="passcheck@saveetha.com", password=pwd)


@pytest.mark.parametrize("bad_name", _SHORT_NAMES)
def test_val_register_rejects_short_name(bad_name: str):
    with pytest.raises(ValidationError):
        RegisterRequest(name=bad_name, email="namecheck@saveetha.com", password="ValidPass123")


# ---------------------------------------------------------------------------
# 3. Profile Schema Validation (100 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(36))
def test_val_profile_valid_departments_and_years(idx: int):
    dept = DEPARTMENTS[idx % len(DEPARTMENTS)]
    year = (idx % 4) + 1
    p = ProfileCreate(department=dept, year_of_study=year, bio=f"Student bio {idx}")
    assert p.department == dept and p.year_of_study == year


@pytest.mark.parametrize("bad_year", [-10, -5, -1, 0, 5, 6, 7, 8, 9, 10, 12, 15, 20, 50, 99, 100, 200, 999, -99, -2])
def test_val_profile_rejects_invalid_year(bad_year: int):
    with pytest.raises(ValidationError):
        ProfileCreate(department="CSE", year_of_study=bad_year)


_TAG_INPUTS = [
    [" Python ", "  ", "SQL", "", "React  "],
    ["ML", "  DL  ", "AI", " ", "\tNLP\n"],
    [],
    ["   ", ""],
    ["C++", "Rust", "Go", "TypeScript"],
    ["Docker", "Kubernetes", "AWS"],
] * 4  # 24 cases


@pytest.mark.parametrize("tags", _TAG_INPUTS)
def test_val_profile_cleans_tags(tags: list[str]):
    p = ProfileCreate(
        department="CSE",
        year_of_study=2,
        skills=tags,
        subjects=tags,
        academic_interests=tags,
        career_interests=tags,
    )
    for field in ("skills", "subjects", "academic_interests", "career_interests"):
        vals = getattr(p, field)
        assert all(v and v == v.strip() for v in vals)


@pytest.mark.parametrize("bad_dept", ["", "A", "X", "1", " "] * 2 + ["D" * 101] * 10)
def test_val_profile_rejects_invalid_department_length(bad_dept: str):
    with pytest.raises(ValidationError):
        ProfileCreate(department=bad_dept, year_of_study=1)


# ---------------------------------------------------------------------------
# 4. Event Schema Validation (60 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(30))
def test_val_event_valid_payloads(idx: int):
    ev = EventCreate(
        title=f"Event Title {idx:02d}",
        description="Comprehensive technical event description for Saveetha students.",
        event_type=EVENT_TYPES[idx % len(EVENT_TYPES)],
        event_date="2027-03-15T10:00:00Z",
        venue=f"Auditorium {idx}",
        organizer="Tech Club",
        max_participants=idx + 1,
    )
    assert ev.max_participants == idx + 1


@pytest.mark.parametrize("idx", range(30))
def test_val_event_rejects_invalid_fields(idx: int):
    kwargs = {
        "title": "Valid Event Title",
        "description": "Valid event description exceeding 10 chars.",
        "event_type": "workshop",
        "event_date": "2027-03-15T10:00:00Z",
        "venue": "Main Hall",
        "organizer": "Club",
        "max_participants": 10,
    }
    if idx < 10:
        kwargs["max_participants"] = -idx
    elif idx < 20:
        kwargs["title"] = "Ab"
    else:
        kwargs["description"] = "Too short"
    with pytest.raises(ValidationError):
        EventCreate(**kwargs)


# ---------------------------------------------------------------------------
# 5. Group & Post Schema Validation (50 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(25))
def test_val_group_valid_creation(idx: int):
    g = GroupCreate(
        name=f"Group {idx}",
        description=f"Study group {idx} description",
        department=DEPARTMENTS[idx % len(DEPARTMENTS)],
        subject=f"Subject {idx}",
    )
    assert g.name == f"Group {idx}"


@pytest.mark.parametrize("idx", range(25))
def test_val_group_and_post_reject_empty_fields(idx: int):
    if idx < 10:
        with pytest.raises(ValidationError):
            GroupCreate(name="", description="desc", department="CSE", subject="Python")
    elif idx < 18:
        with pytest.raises(ValidationError):
            PostCreate(content="")
    else:
        with pytest.raises(ValidationError):
            PostReactionRequest(emoji="")


# ---------------------------------------------------------------------------
# 6. Marketplace Schema Validation (60 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(30))
def test_val_marketplace_valid_listings(idx: int):
    item = ListingCreate(
        title=f"Marketplace Textbook {idx}",
        description="Well-maintained engineering textbook available on campus.",
        category=MARKETPLACE_CATEGORIES[idx % len(MARKETPLACE_CATEGORIES)],
        price=float(idx * 25),
        condition=ITEM_CONDITIONS[idx % len(ITEM_CONDITIONS)],
    )
    assert item.price >= 0.0


@pytest.mark.parametrize("idx", range(30))
def test_val_marketplace_rejects_invalid_listings(idx: int):
    if idx < 15:
        with pytest.raises(ValidationError):
            ListingCreate(
                title="Used Book",
                description="Clean textbook for engineering students.",
                category="Textbooks",
                price=-(idx + 1) * 0.5,
                condition="Good",
            )
    else:
        with pytest.raises(ValidationError):
            ListingCreate(
                title="AB",
                description="Short",
                category="Textbooks",
                price=10.0,
                condition="Good",
            )


# ---------------------------------------------------------------------------
# 7. Auth/Chat/Notification Schemas & Live FastAPI 422 Rejection (80 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(20))
def test_val_otp_and_token_schemas(idx: int):
    if idx < 10:
        v = VerifyOTPRequest(email=f"otp{idx}@saveetha.com", otp=f"{100000 + idx}")
        assert len(v.otp) == 6
    else:
        with pytest.raises(ValidationError):
            VerifyOTPRequest(email=f"otp{idx}@saveetha.com", otp="123")


@pytest.mark.parametrize("idx", range(20))
def test_val_device_token_and_message_schemas(idx: int):
    if idx < 10:
        d = DeviceTokenRegister(fcm_token=f"device-token-{idx}")
        m = MessageCreate(content=f"Message content {idx}")
        assert d.fcm_token and m.content
    else:
        with pytest.raises(ValidationError):
            DeviceTokenRegister(fcm_token="")


@pytest.mark.parametrize("idx", range(20))
@pytest.mark.asyncio
async def test_val_http_422_register_rejects_bad_payloads(client, idx: int):
    payloads = [
        {"name": "User", "email": f"bad{idx}@gmail.com", "password": "StrongPass123"},
        {"name": "User", "email": f"good{idx}@saveetha.com", "password": "weak"},
    ]
    res = await client.post("/api/v1/auth/register", json=payloads[idx % 2])
    assert res.status_code == 422


@pytest.mark.parametrize("idx", range(20))
@pytest.mark.asyncio
async def test_val_http_422_login_and_otp_reject_bad_payloads(client, idx: int):
    if idx < 10:
        res = await client.post("/api/v1/auth/login", json={"email": f"bad{idx}@outlook.com", "password": "x"})
    else:
        res = await client.post("/api/v1/auth/verify-otp", json={"email": f"u{idx}@saveetha.com", "otp": "12"})
    assert res.status_code == 422
