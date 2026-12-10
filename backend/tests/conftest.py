import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from unittest.mock import AsyncMock

from app.main import app
from app.db.database import Base, get_db
from app.core.redis import get_redis

# ─── Test Database ─────────────────────────────────────────────────────────────
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_unilink.db"

test_engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="function")
async def db_session():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with TestSessionLocal() as session:
        yield session
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def redis_mock():
    mock = AsyncMock()
    mock.get = AsyncMock(return_value=None)
    mock.setex = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=True)
    mock.exists = AsyncMock(return_value=0)
    return mock


@pytest_asyncio.fixture
async def client(db_session, redis_mock):
    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_redis] = lambda: redis_mock
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()

def pytest_addoption(parser):
    parser.addoption(
        "--excel-report",
        action="store",
        default=None,
        help="Path to save the Excel test report",
    )


import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment


def pytest_configure(config):
    config.excel_test_results = {}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    results = item.config.excel_test_results
    nodeid = report.nodeid

    if nodeid not in results:
        results[nodeid] = {
            "nodeid": nodeid,
            "status": "Passed",
            "duration": 0,
            "details": "",
        }

    result = results[nodeid]
    result["duration"] += report.duration

    if report.failed:
        result["status"] = "Failed"
        result["details"] = str(report.longrepr)

    elif report.skipped and result["status"] != "Failed":
        result["status"] = "Skipped"
        result["details"] = str(report.longrepr)


def pytest_sessionfinish(session, exitstatus):
    report_path = session.config.getoption("--excel-report")

    if not report_path:
        return

    results = list(session.config.excel_test_results.values())

    workbook = Workbook()

    summary = workbook.active
    summary.title = "Summary"

    passed = sum(r["status"] == "Passed" for r in results)
    failed = sum(r["status"] == "Failed" for r in results)
    skipped = sum(r["status"] == "Skipped" for r in results)
    total = len(results)
    pass_rate = (passed / total * 100) if total else 0

    summary.append(["UniLink Backend Test Report"])
    summary.append(["Metric", "Value"])
    summary.append(["Total Tests", total])
    summary.append(["Passed", passed])
    summary.append(["Failed", failed])
    summary.append(["Skipped", skipped])
    summary.append(["Pass Percentage", f"{pass_rate:.2f}%"])

    summary["A1"].font = Font(bold=True, size=16)
    summary["A2"].font = Font(bold=True)
    summary["B2"].font = Font(bold=True)

    details = workbook.create_sheet("Test Results")
    details.append([
        "Test ID",
        "Test Name",
        "Status",
        "Duration (seconds)",
        "Failure Details",
    ])

    for cell in details[1]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")

    for index, result in enumerate(results, start=1):
        details.append([
            index,
            result["nodeid"],
            result["status"],
            round(result["duration"], 4),
            result["details"],
        ])

    for column, width in {
        "A": 12,
        "B": 65,
        "C": 15,
        "D": 20,
        "E": 80,
    }.items():
        details.column_dimensions[column].width = width

    details.freeze_panes = "A2"
    details.auto_filter.ref = details.dimensions

    os.makedirs(os.path.dirname(os.path.abspath(report_path)), exist_ok=True)
    workbook.save(report_path)

    print(f"\nExcel report saved to: {report_path}")
