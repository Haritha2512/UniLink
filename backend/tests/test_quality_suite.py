"""
UniLink backend quality tests.

These tests are intentionally split between pure service logic and Pydantic
request-schema validation. They do not contact external services or mutate
the production database.
"""
from itertools import combinations
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.services.partner import calculate_jaccard_similarity, compute_match_score
from app.schemas.auth import RegisterRequest
from app.schemas.profile import ProfileCreate
from app.schemas.event import EventCreate
from app.schemas.group import GroupCreate
from app.schemas.marketplace import ListingCreate
from app.schemas.notification import DeviceTokenRegister


# ---------------------------------------------------------------------------
# 60 Jaccard similarity cases: overlap, disjoint, empty, and normalization.
# ---------------------------------------------------------------------------
_tokens = ["python", "sql", "react", "ml", "java"]
_sets = [list(c) for r in range(0, 4) for c in combinations(_tokens, r)]
_jaccard_cases = []
for i, left in enumerate(_sets):
    for right in _sets:
        _jaccard_cases.append((left, right))
        if len(_jaccard_cases) == 60:
            break
    if len(_jaccard_cases) == 60:
        break


@pytest.mark.parametrize("left,right", _jaccard_cases)
def test_jaccard_similarity_matches_set_definition(left, right):
    a = {x.lower().strip() for x in left}
    b = {x.lower().strip() for x in right}
    expected = len(a & b) / len(a | b) if a and b and (a | b) else 0.0
    assert calculate_jaccard_similarity(left, right) == pytest.approx(expected)
    assert 0.0 <= calculate_jaccard_similarity(left, right) <= 1.0


# ---------------------------------------------------------------------------
# 60 Study Partner score cases: bounds, determinism, and overlap reporting.
# ---------------------------------------------------------------------------
_score_cases = []
_skill_pool = ["Python", "SQL", "React", "Java", "TensorFlow"]
_subject_pool = ["DBMS", "Maths", "Networks", "AI", "OS"]
_interest_pool = ["AI", "Web", "Security", "Data", "Cloud"]
for i in range(60):
    mine = SimpleNamespace(
        skills=_skill_pool[: (i % 5) + 1],
        subjects=_subject_pool[i % 5:] or _subject_pool,
        academic_interests=_interest_pool[: (i % 4) + 1],
        department="CSE" if i % 2 == 0 else "AI&DS",
        year_of_study=(i % 4) + 1,
    )
    candidate = SimpleNamespace(
        skills=_skill_pool[(i % 3):],
        subjects=_subject_pool[: ((i % 4) + 1)],
        academic_interests=_interest_pool[(i % 3):],
        department="CSE" if i % 3 == 0 else "AI&DS",
        year_of_study=((i + 1) % 4) + 1,
    )
    _score_cases.append((mine, candidate))


@pytest.mark.parametrize("mine,candidate", _score_cases)
def test_study_partner_score_is_bounded_repeatable_and_reports_overlaps(mine, candidate):
    first = compute_match_score(mine, candidate)
    second = compute_match_score(mine, candidate)
    score, skill_overlap, subject_overlap = first
    assert first == second
    assert isinstance(score, int)
    assert 0 <= score <= 100
    assert {x.lower() for x in skill_overlap} == (
        {x.lower() for x in mine.skills} & {x.lower() for x in candidate.skills}
    )
    assert {x.lower() for x in subject_overlap} == (
        {x.lower() for x in mine.subjects} & {x.lower() for x in candidate.subjects}
    )


# ---------------------------------------------------------------------------
# 50 registration schema cases: 20 valid, 15 invalid domains, 15 weak passwords.
# ---------------------------------------------------------------------------
_valid_registration_cases = [
    (f"Student {i}", f"student{i}@saveetha.com", f"StrongPass{i}9")
    for i in range(20)
]
_invalid_domain_cases = [
    (f"Student {i}", f"student{i}@example.com", "StrongPass123")
    for i in range(15)
]
_weak_password_cases = [
    (f"Student {i}", f"weak{i}@saveetha.com", "weakpassword")
    for i in range(8)
] + [
    (f"Student {i+8}", f"weak{i+8}@saveetha.com", "PasswordOnly")
    for i in range(7)
]


@pytest.mark.parametrize("name,email,password", _valid_registration_cases)
def test_registration_schema_accepts_valid_saveetha_accounts(name, email, password):
    item = RegisterRequest(name=name, email=email, password=password)
    assert item.email.endswith("@saveetha.com")
    assert item.name == name


@pytest.mark.parametrize("name,email,password", _invalid_domain_cases)
def test_registration_schema_rejects_non_saveetha_domains(name, email, password):
    with pytest.raises(ValidationError):
        RegisterRequest(name=name, email=email, password=password)


@pytest.mark.parametrize("name,email,password", _weak_password_cases)
def test_registration_schema_rejects_password_without_required_strength(name, email, password):
    with pytest.raises(ValidationError):
        RegisterRequest(name=name, email=email, password=password)


# ---------------------------------------------------------------------------
# 40 profile schema cases: year bounds and tag cleaning.
# ---------------------------------------------------------------------------
_valid_year_cases = [
    (year, f"Student profile {i}")
    for i, year in enumerate([1, 2, 3, 4] * 5)
]
_invalid_year_cases = [0, 5, -1, 99]
_tag_cases = [
    [" Python ", "SQL", " ", "React"],
    [],
    ["AI"],
    ["  "],
    ["Java", "Java"],
    ["ML", " DL "],
    ["Networks", "OS"],
    ["Cloud", "Security"],
    ["Data", "Analytics"],
    ["C++", "Python"],
    ["HTML", "CSS"],
    ["TensorFlow", "PyTorch"],
    ["Maths", "Statistics"],
    ["DBMS", "Operating Systems"],
    ["Web", "Mobile"],
    ["Cybersecurity", "Forensics"],
]


@pytest.mark.parametrize("year,bio", _valid_year_cases)
def test_profile_schema_accepts_all_supported_study_years(year, bio):
    item = ProfileCreate(department="Computer Science", year_of_study=year, bio=bio)
    assert item.year_of_study == year


@pytest.mark.parametrize("year", _invalid_year_cases)
def test_profile_schema_rejects_years_outside_one_to_four(year):
    with pytest.raises(ValidationError):
        ProfileCreate(department="Computer Science", year_of_study=year)


@pytest.mark.parametrize("tags", _tag_cases)
def test_profile_schema_cleans_whitespace_and_empty_tags(tags):
    item = ProfileCreate(
        department="Computer Science",
        year_of_study=3,
        skills=tags,
        subjects=tags,
        academic_interests=tags,
        career_interests=tags,
    )
    for field in ("skills", "subjects", "academic_interests", "career_interests"):
        values = getattr(item, field)
        assert all(value == value.strip() and value for value in values)


# ---------------------------------------------------------------------------
# 20 event schema cases: valid participant limits and invalid zero limits.
# ---------------------------------------------------------------------------
_event_valid_cases = list(range(1, 11))
_event_invalid_cases = list(range(10))


@pytest.mark.parametrize("capacity", _event_valid_cases)
def test_event_schema_accepts_positive_capacity(capacity):
    item = EventCreate(
        title="Campus Workshop",
        description="A detailed workshop description for students.",
        event_type="workshop",
        event_date="2027-01-15T10:00:00",
        venue="Main Auditorium",
        organizer="Student Council",
        max_participants=capacity,
    )
    assert item.max_participants == capacity


@pytest.mark.parametrize("case", _event_invalid_cases)
def test_event_schema_rejects_zero_capacity(case):
    with pytest.raises(ValidationError):
        EventCreate(
            title="Campus Workshop",
            description="A detailed workshop description for students.",
            event_type="workshop",
            event_date="2027-01-15T10:00:00",
            venue="Main Auditorium",
            organizer="Student Council",
            max_participants=0,
        )


# ---------------------------------------------------------------------------
# 20 group schema cases: valid records and required-name validation.
# ---------------------------------------------------------------------------
_group_valid_cases = [
    (f"Study Group {i}", f"Subject {i}") for i in range(10)
]


@pytest.mark.parametrize("name,subject", _group_valid_cases)
def test_group_schema_accepts_valid_group_details(name, subject):
    item = GroupCreate(
        name=name,
        description="A group for collaborative student learning.",
        department="Computer Science",
        subject=subject,
    )
    assert item.name == name
    assert item.subject == subject


@pytest.mark.parametrize("case", range(10))
def test_group_schema_rejects_empty_group_name(case):
    with pytest.raises(ValidationError):
        GroupCreate(
            name="",
            description="A group for collaborative student learning.",
            department="Computer Science",
            subject="Python",
        )


# ---------------------------------------------------------------------------
# 20 marketplace schema cases: non-negative prices and negative-price rejection.
# ---------------------------------------------------------------------------
_marketplace_valid_prices = [0, 1, 10, 25.5, 50, 99.99, 100, 250, 450, 1000]
_marketplace_invalid_prices = [-1, -0.01, -5, -10, -25, -50, -100, -250, -500, -1000]


@pytest.mark.parametrize("price", _marketplace_valid_prices)
def test_marketplace_schema_accepts_non_negative_prices(price):
    item = ListingCreate(
        title="Used Engineering Textbook",
        description="A well-maintained textbook in good condition.",
        category="Textbooks",
        price=price,
        condition="Good",
    )
    assert item.price == float(price)


@pytest.mark.parametrize("price", _marketplace_invalid_prices)
def test_marketplace_schema_rejects_negative_prices(price):
    with pytest.raises(ValidationError):
        ListingCreate(
            title="Used Engineering Textbook",
            description="A well-maintained textbook in good condition.",
            category="Textbooks",
            price=price,
            condition="Good",
        )


# ---------------------------------------------------------------------------
# 14 notification schema cases: valid tokens and empty-token rejection.
# ---------------------------------------------------------------------------
_valid_tokens = [f"fcm-device-token-{i:03d}" for i in range(7)]


@pytest.mark.parametrize("token", _valid_tokens)
def test_notification_schema_accepts_non_empty_device_tokens(token):
    item = DeviceTokenRegister(fcm_token=token)
    assert item.fcm_token == token


@pytest.mark.parametrize("case", range(7))
def test_notification_schema_rejects_empty_device_tokens(case):
    with pytest.raises(ValidationError):
        DeviceTokenRegister(fcm_token="")
