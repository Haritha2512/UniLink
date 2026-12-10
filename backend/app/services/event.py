import os
import uuid
import math
from datetime import datetime, timezone
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status, UploadFile

from app.db.models import User, Event, EventRegistration
from app.schemas.event import (
    EventCreate,
    EventResponse,
    EventSearchResponse,
    EventRegistrationResponse,
)

BANNER_UPLOAD_DIR = os.path.join(os.getcwd(), "uploads", "banners")
os.makedirs(BANNER_UPLOAD_DIR, exist_ok=True)


async def create_event(
    db: AsyncSession, user: User, data: EventCreate, banner_file: Optional[UploadFile] = None
) -> EventResponse:
    banner_url = None
    if banner_file:
        contents = await banner_file.read()
        if len(contents) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Banner size exceeds 10MB.")

        ext = banner_file.filename.split(".")[-1].lower() if banner_file.filename and "." in banner_file.filename else "jpg"
        filename = f"banner_{uuid.uuid4().hex[:8]}.{ext}"
        filepath = os.path.join(BANNER_UPLOAD_DIR, filename)

        with open(filepath, "wb") as f:
            f.write(contents)

        banner_url = f"/static/banners/{filename}"

    event = Event(
        title=data.title.strip(),
        description=data.description.strip(),
        event_type=data.event_type.lower().strip(),
        event_date=data.event_date,
        venue=data.venue.strip(),
        organizer=data.organizer.strip(),
        organizer_id=user.id,
        registration_link=data.registration_link.strip() if data.registration_link else None,
        banner_url=banner_url,
        max_participants=data.max_participants,
    )
    db.add(event)
    await db.flush()

    return EventResponse(
        id=event.id,
        title=event.title,
        description=event.description,
        event_type=event.event_type,
        event_date=event.event_date,
        venue=event.venue,
        organizer=event.organizer,
        organizer_id=event.organizer_id,
        registration_link=event.registration_link,
        banner_url=event.banner_url,
        max_participants=event.max_participants,
        registration_count=0,
        is_registered=False,
        is_organizer=True,
        created_at=event.created_at,
        updated_at=event.updated_at,
    )


async def list_events(
    db: AsyncSession,
    user: User,
    event_type: Optional[str] = None,
    upcoming_only: bool = True,
    query: Optional[str] = None,
    page: int = 1,
    limit: int = 12,
) -> EventSearchResponse:
    stmt = select(Event)

    if upcoming_only:
        stmt = stmt.where(Event.event_date >= datetime.now(timezone.utc))

    if event_type and event_type.lower() != "all":
        stmt = stmt.where(Event.event_type == event_type.lower())

    if query:
        q = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                Event.title.ilike(q),
                Event.description.ilike(q),
                Event.venue.ilike(q),
                Event.organizer.ilike(q),
            )
        )

    stmt = stmt.order_by(Event.event_date.asc())
    res = await db.execute(stmt)
    all_events = res.scalars().all()

    # Get my registrations
    my_regs_res = await db.execute(
        select(EventRegistration).where(EventRegistration.user_id == user.id)
    )
    my_reg_event_ids = {r.event_id for r in my_regs_res.scalars().all()}

    items: List[EventResponse] = []
    for ev in all_events:
        cnt_res = await db.execute(
            select(func.count(EventRegistration.id)).where(EventRegistration.event_id == ev.id)
        )
        reg_count = cnt_res.scalar() or 0

        items.append(
            EventResponse(
                id=ev.id,
                title=ev.title,
                description=ev.description,
                event_type=ev.event_type,
                event_date=ev.event_date,
                venue=ev.venue,
                organizer=ev.organizer,
                organizer_id=ev.organizer_id,
                registration_link=ev.registration_link,
                banner_url=ev.banner_url,
                max_participants=ev.max_participants,
                registration_count=reg_count,
                is_registered=ev.id in my_reg_event_ids,
                is_organizer=ev.organizer_id == user.id,
                created_at=ev.created_at,
                updated_at=ev.updated_at,
            )
        )

    total = len(items)
    pages = math.ceil(total / limit) if total > 0 else 1
    offset = (page - 1) * limit
    paginated = items[offset : offset + limit]

    return EventSearchResponse(items=paginated, total=total, page=page, pages=pages)


async def get_event_detail(db: AsyncSession, user: User, event_id: str) -> EventResponse:
    res = await db.execute(select(Event).where(Event.id == event_id))
    ev = res.scalar_one_or_none()

    if not ev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")

    cnt_res = await db.execute(
        select(func.count(EventRegistration.id)).where(EventRegistration.event_id == ev.id)
    )
    reg_count = cnt_res.scalar() or 0

    reg_res = await db.execute(
        select(EventRegistration).where(
            and_(EventRegistration.event_id == ev.id, EventRegistration.user_id == user.id)
        )
    )
    is_registered = reg_res.scalar_one_or_none() is not None

    return EventResponse(
        id=ev.id,
        title=ev.title,
        description=ev.description,
        event_type=ev.event_type,
        event_date=ev.event_date,
        venue=ev.venue,
        organizer=ev.organizer,
        organizer_id=ev.organizer_id,
        registration_link=ev.registration_link,
        banner_url=ev.banner_url,
        max_participants=ev.max_participants,
        registration_count=reg_count,
        is_registered=is_registered,
        is_organizer=ev.organizer_id == user.id,
        created_at=ev.created_at,
        updated_at=ev.updated_at,
    )


async def register_for_event(db: AsyncSession, user: User, event_id: str) -> EventResponse:
    res = await db.execute(select(Event).where(Event.id == event_id))
    ev = res.scalar_one_or_none()

    if not ev:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Event not found.")

    # Check if already registered
    existing_res = await db.execute(
        select(EventRegistration).where(
            and_(EventRegistration.event_id == event_id, EventRegistration.user_id == user.id)
        )
    )
    if existing_res.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are already registered for this event.")

    # Check max_participants
    if ev.max_participants:
        cnt_res = await db.execute(
            select(func.count(EventRegistration.id)).where(EventRegistration.event_id == event_id)
        )
        curr_count = cnt_res.scalar() or 0
        if curr_count >= ev.max_participants:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Event is full.")

    reg = EventRegistration(event_id=event_id, user_id=user.id)
    db.add(reg)
    await db.flush()

    return await get_event_detail(db, user, event_id)


async def cancel_event_registration(db: AsyncSession, user: User, event_id: str) -> dict:
    reg_res = await db.execute(
        select(EventRegistration).where(
            and_(EventRegistration.event_id == event_id, EventRegistration.user_id == user.id)
        )
    )
    reg = reg_res.scalar_one_or_none()

    if not reg:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are not registered for this event.")

    await db.delete(reg)
    await db.flush()

    return {"message": "Registration cancelled successfully."}


async def get_my_registrations(db: AsyncSession, user: User) -> List[EventRegistrationResponse]:
    stmt = (
        select(EventRegistration)
        .options(selectinload(EventRegistration.event))
        .where(EventRegistration.user_id == user.id)
        .order_by(EventRegistration.registered_at.desc())
    )
    res = await db.execute(stmt)
    regs = res.scalars().all()

    items: List[EventRegistrationResponse] = []
    for r in regs:
        if not r.event:
            continue
        ev_detail = await get_event_detail(db, user, r.event_id)
        items.append(
            EventRegistrationResponse(
                id=r.id,
                event_id=r.event_id,
                user_id=r.user_id,
                registered_at=r.registered_at,
                event=ev_detail,
            )
        )

    return items
