from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    attachments: List[str] = Field(default_factory=list)


class MessageUpdate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    attachments: Optional[List[str]] = None


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    sender_id: str
    sender_name: str
    sender_avatar: Optional[str] = None
    content: str
    attachments: List[str] = []
    read_at: Optional[datetime] = None
    is_mine: bool = False
    is_edited: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class ParticipantResponse(BaseModel):
    user_id: str
    name: str
    email: str
    avatar_url: Optional[str] = None
    last_read_at: datetime


class ConversationCreate(BaseModel):
    participant_user_id: Optional[str] = None  # Direct 1-on-1 chat
    participant_ids: Optional[List[str]] = None # Group chat
    name: Optional[str] = None


class ConversationResponse(BaseModel):
    id: str
    type: str  # direct, group
    name: Optional[str] = None
    participants: List[ParticipantResponse] = []
    unread_count: int = 0
    last_message: Optional[MessageResponse] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
