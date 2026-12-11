"""Pytest configuration and shared fixtures for UniLink 500-case CI test suites."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = REPO_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

# Set safe testing environment variables before importing FastAPI app/settings
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("SECRET_KEY", "unilink-ci-test-secret-key-minimum-32-chars-long")
os.environ.setdefault("ENVIRONMENT", "testing")
os.environ.setdefault("RESEND_API_KEY", "")

from app.core.redis import get_redis  # noqa: E402
from app.db.database import Base, get_db  # noqa: E402
from app.db import models  # noqa: E402, F401
from app.main import app  # noqa: E402
from excel_utils import write_suite_excel_report  # noqa: E402


class InMemoryRedis:
    """Async Redis test double backed by an in-memory dictionary."""

    def __init__(self) -> None:
        self.store: dict[str, str] = {}

    async def get(self, key: str):
        return self.store.get(key)

    async def setex(self, key: str, _seconds: int, value: str) -> bool:
        self.store[key] = value
        return True

    async def delete(self, *keys: str) -> int:
        removed = 0
        for key in keys:
            if key in self.store:
                del self.store[key]
                removed += 1
        return removed

    async def exists(self, key: str) -> int:
        return 1 if key in self.store else 0


@pytest_asyncio.fixture(scope="module")
async def suite_engine():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="module")
async def suite_redis():
    return InMemoryRedis()


@pytest_asyncio.fixture(scope="function")
async def db_session(suite_engine):
    session_factory = async_sessionmaker(suite_engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture(scope="function")
async def client(suite_engine, suite_redis):
    session_factory = async_sessionmaker(suite_engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = lambda: suite_redis

    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def isolated_client():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    redis = InMemoryRedis()

    async def override_get_db():
        async with session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = lambda: redis

    with patch("app.services.email.resend.Emails.send", return_value=MagicMock()):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac, redis

    app.dependency_overrides.clear()
    await engine.dispose()


# ─── Excel Reporting Hook ──────────────────────────────────────────────────────

def pytest_addoption(parser):
    parser.addoption(
        "--excel-report",
        action="store",
        default=None,
        help="Path to save the formatted Excel test report (.xlsx)",
    )
    parser.addoption(
        "--suite-name",
        action="store",
        default="UniLink Test Suite",
        help="Display name for the Excel report",
    )


def pytest_configure(config):
    config.ci_excel_results = {}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    results = item.config.ci_excel_results
    nodeid = report.nodeid

    if nodeid not in results:
        module_name = item.module.__name__.replace("test_", "").replace("_500", "").replace("_", " ").title()
        # Extract clean human-readable test name
        short_name = item.name
        results[nodeid] = {
            "nodeid": nodeid,
            "name": short_name,
            "module": module_name,
            "status": "Passed",
            "duration": 0.0,
            "details": "Assertion passed",
        }

    entry = results[nodeid]
    entry["duration"] += float(report.duration)

    if report.failed:
        entry["status"] = "Failed"
        entry["details"] = str(report.longrepr)
    elif report.skipped and entry["status"] != "Failed":
        entry["status"] = "Skipped"
        entry["details"] = str(report.longrepr)


def pytest_sessionfinish(session, exitstatus):
    report_path = session.config.getoption("--excel-report")
    if not report_path:
        return

    suite_name = session.config.getoption("--suite-name")
    results = list(session.config.ci_excel_results.values())
    for idx, item in enumerate(results, start=1):
        item["test_id"] = f"TC-{idx:03d}"

    out = write_suite_excel_report(report_path, suite_name, results)
    print(f"\nExcel report saved to: {out} ({len(results)} test cases)")
