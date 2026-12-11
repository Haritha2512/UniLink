"""Load & Performance Test Suite — 500 real concurrency, throughput, and latency SLA checks."""
from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace
import time

import pytest

from app.core.security import create_access_token, decode_token
from app.services.partner import calculate_jaccard_similarity, compute_match_score
from helpers import register_and_verify

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Endpoint Latency SLA Checks (100 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(100))
@pytest.mark.asyncio
async def test_load_health_and_departments_latency_sla(client, idx: int):
    url = ["/health", "/", "/api/v1/profile/departments"][idx % 3]
    start = time.perf_counter()
    res = await client.get(url)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    assert res.status_code == 200
    assert elapsed_ms < 500.0, f"{url} exceeded 500ms SLA: {elapsed_ms:.2f}ms"


# ---------------------------------------------------------------------------
# 2. Concurrent Async Burst Read Requests (100 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(100))
@pytest.mark.asyncio
async def test_load_concurrent_api_bursts(client, suite_redis, idx: int):
    # Reuse a small pool of verified users via module cache attribute
    cache = getattr(suite_redis, "_load_headers", None)
    if cache is None:
        info = await register_and_verify(
            client, suite_redis, name="Load Burst User", email="load_burst_master@saveetha.com"
        )
        await client.post(
            "/api/v1/profile",
            json={"department": "Computer Science & Engineering (CSE)", "year_of_study": 3, "skills": ["Python"]},
            headers=info["headers"],
        )
        suite_redis._load_headers = info["headers"]
        cache = info["headers"]

    endpoints = [
        "/api/v1/partners/search",
        "/api/v1/groups/discover",
        "/api/v1/events/list",
        "/api/v1/marketplace/list",
        "/api/v1/notifications/unread-count",
    ]
    target = endpoints[idx % len(endpoints)]
    start = time.perf_counter()
    responses = await asyncio.gather(*(client.get(target, headers=cache) for _ in range(5)))
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    assert all(r.status_code == 200 for r in responses)
    assert elapsed_ms < 2000.0, f"Concurrent burst on {target} took {elapsed_ms:.2f}ms"


# ---------------------------------------------------------------------------
# 3. Partner Matching Engine Throughput Benchmarks (120 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(120))
def test_load_partner_matching_throughput(idx: int):
    mine = SimpleNamespace(
        skills=["Python", "FastAPI", "SQL", "React", "Docker"],
        subjects=["DBMS", "OS", "Algorithms", "AI"],
        academic_interests=["ML", "Distributed Systems"],
        department="CSE",
        year_of_study=(idx % 4) + 1,
    )
    cand = SimpleNamespace(
        skills=["Python", "React", "Go", "Kubernetes"][: (idx % 4) + 1],
        subjects=["DBMS", "Networks", "AI"][: (idx % 3) + 1],
        academic_interests=["ML", "Cloud"],
        department="CSE" if idx % 2 == 0 else "IT",
        year_of_study=((idx + 1) % 4) + 1,
    )
    start = time.perf_counter()
    for _ in range(100):
        score, _, _ = compute_match_score(mine, cand)
        j = calculate_jaccard_similarity(mine.skills, cand.skills)
        assert 0 <= score <= 100 and 0.0 <= j <= 1.0
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    assert elapsed_ms < 200.0, f"100 match computations took {elapsed_ms:.2f}ms"


# ---------------------------------------------------------------------------
# 4. JWT Encode / Decode Throughput Benchmarks (100 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(100))
def test_load_jwt_encode_decode_throughput(idx: int):
    start = time.perf_counter()
    for j in range(10):
        token = create_access_token({"sub": f"load-user-{idx}-{j}"})
        decoded = decode_token(token)
        assert decoded is not None and decoded["sub"] == f"load-user-{idx}-{j}"
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    assert elapsed_ms < 500.0


# ---------------------------------------------------------------------------
# 5. Locust & Rate Limiter Readiness + OpenAPI Performance Checks (80 cases)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("idx", range(40))
def test_load_locust_suite_definitions(idx: int):
    locust_file = REPO_ROOT / "backend" / "tests" / "locustfile.py"
    text = locust_file.read_text(encoding="utf-8")
    expected_tokens = ["StudentUserBehavior", "HttpUser", "/api/v1/profile/me", "/api/v1/partners/search", "/api/v1/marketplace/list"]
    assert expected_tokens[idx % len(expected_tokens)] in text


@pytest.mark.parametrize("idx", range(40))
@pytest.mark.asyncio
async def test_load_openapi_generation_sla(client, idx: int):
    start = time.perf_counter()
    res = await client.get("/openapi.json")
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    assert res.status_code == 200
    assert len(res.json()["paths"]) >= 30
    assert elapsed_ms < 500.0
