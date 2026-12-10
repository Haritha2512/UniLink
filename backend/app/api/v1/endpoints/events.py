from typing import Annotated, Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, Form, File, UploadFile, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.event import (
    EventCreate,
    EventResponse,
    EventSearchResponse,
    EventRegistrationResponse,
)
from app.services import event as event_service

router = APIRouter(prefix="/events", tags=["Campus Events & Opportunities"])


@router.post("/create", response_model=EventResponse, status_code=201)
async def create_event(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    title: str = Form(...),
    description: str = Form(...),
    event_type: str = Form(...),
    event_date: datetime = Form(...),
    venue: str = Form(...),
    organizer: str = Form(...),
    registration_link: Optional[str] = Form(None),
    max_participants: Optional[int] = Form(None),
    banner_file: Optional[UploadFile] = File(None),
):
    """Create a new campus event or opportunity."""
    data = EventCreate(
        title=title,
        description=description,
        event_type=event_type,
        event_date=event_date,
        venue=venue,
        organizer=organizer,
        registration_link=registration_link,
        max_participants=max_participants,
    )
    return await event_service.create_event(db, current_user, data, banner_file)


@router.get("/list", response_model=EventSearchResponse, status_code=200)
async def list_events(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    event_type: Optional[str] = Query(None),
    upcoming_only: bool = Query(True),
    query: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
):
    """List campus events with category and upcoming filters."""
    return await event_service.list_events(
        db, current_user, event_type=event_type, upcoming_only=upcoming_only, query=query, page=page, limit=limit
    )


@router.get("/my-registrations", response_model=List[EventRegistrationResponse], status_code=200)
async def get_my_registrations(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get list of events current user has registered for."""
    return await event_service.get_my_registrations(db, current_user)


@router.get("/{id}", response_model=EventResponse, status_code=200)
async def get_event_details(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get event details by ID."""
    return await event_service.get_event_detail(db, current_user, id)


@router.post("/{id}/register", response_model=EventResponse, status_code=200)
async def register_for_event(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Register for an event."""
    return await event_service.register_for_event(db, current_user, id)


@router.delete("/{id}/register", status_code=200)
async def cancel_registration(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Cancel event registration."""
    return await event_service.cancel_event_registration(db, current_user, id)
