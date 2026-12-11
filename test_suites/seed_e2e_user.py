"""Seed a dedicated verified test student and sample data for live Selenium Web E2E tests."""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import sys
import uuid

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select  # noqa: E402

from app.core.security import get_password_hash  # noqa: E402
from app.db.database import AsyncSessionLocal, create_tables  # noqa: E402
from app.db.models import Event, MarketplaceListing, Profile, StudyGroup, User  # noqa: E402


async def seed() -> None:
    await create_tables()
    async with AsyncSessionLocal() as db:
        email = os.getenv("E2E_USER_EMAIL", "e2e.student@saveetha.com")
        password = os.getenv("E2E_USER_PASSWORD", "SeleniumPass123")

        res = await db.execute(select(User).where(User.email == email))
        user = res.scalar_one_or_none()
        if not user:
            user = User(
                id=str(uuid.uuid4()),
                email=email,
                name="Selenium E2E Student",
                hashed_password=get_password_hash(password),
                role="student",
                is_verified=True,
                is_active=True,
            )
            db.add(user)
            await db.flush()

            db.add(
                Profile(
                    id=str(uuid.uuid4()),
                    user_id=user.id,
                    department="Computer Science & Engineering (CSE)",
                    year_of_study=3,
                    bio="Automated E2E Test Student at Saveetha University.",
                    subjects=["DBMS", "Algorithms", "Operating Systems"],
                    academic_interests=["AI", "Web Development"],
                    skills=["Python", "React", "TypeScript", "FastAPI"],
                    career_interests=["Software Engineer"],
                    availability={"weekdays": "Evening"},
                )
            )
            db.add(
                StudyGroup(
                    id=str(uuid.uuid4()),
                    name="Saveetha CSE Study Circle",
                    description="Collaborative study group for algorithms and systems.",
                    department="Computer Science & Engineering (CSE)",
                    subject="Algorithms",
                    admin_id=user.id,
                )
            )
            db.add(
                Event(
                    id=str(uuid.uuid4()),
                    title="Saveetha Tech Summit 2026",
                    description="Annual engineering showcase and coding hackathon.",
                    event_type="hackathon",
                    event_date=datetime.now(timezone.utc) + timedelta(days=14),
                    venue="Main Auditorium",
                    organizer="CSE Association",
                    organizer_id=user.id,
                    max_participants=250,
                )
            )
            db.add(
                MarketplaceListing(
                    id=str(uuid.uuid4()),
                    title="CLRS Algorithms Textbook",
                    description="4th Edition Introduction to Algorithms in great condition.",
                    category="Textbooks",
                    price=550.0,
                    condition="Like New",
                    seller_id=user.id,
                    status="available",
                )
            )
            await db.commit()
            print(f"Seeded E2E test user: {email}")
        else:
            print(f"E2E test user already exists: {email}")


if __name__ == "__main__":
    asyncio.run(seed())
