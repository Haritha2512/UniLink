from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

EVENT_TYPES = ["hackathon", "seminar", "workshop", "cultural", "sports", "other"]


class EventCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10, max_length=5000)
    event_type: str = Field(..., min_length=2, max_length=50)
    event_date: datetime
    venue: str = Field(..., min_length=2, max_length=255)
    organizer: str = Field(..., min_length=2, max_length=255)
    registration_link: Optional[str] = Field(None, max_length=512)
    max_participants: Optional[int] = Field(None, ge=1)


class EventResponse(BaseModel):
    id: str
    title: str
    description: str
    event_type: str
    event_date: datetime
    venue: str
    organizer: str
    organizer_id: str
    registration_link: Optional[str] = None
    banner_url: Optional[str] = None
    max_participants: Optional[int] = None
    registration_count: int = 0
    is_registered: bool = False
    is_organizer: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EventSearchResponse(BaseModel):
    items: List[EventResponse]
    total: int
    page: int
    pages: int


class EventRegistrationResponse(BaseModel):
    id: str
    event_id: str
    user_id: str
    registered_at: datetime
    event: EventResponse
