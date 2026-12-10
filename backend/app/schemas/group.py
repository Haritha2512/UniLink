from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class GroupCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=0, max_length=2000)
    department: str = Field(..., min_length=1, max_length=100)
    subject: str = Field(..., min_length=1, max_length=100)


class GroupResponse(BaseModel):
    id: str
    name: str
    description: str
    department: str
    subject: str
    admin_id: str
    admin_name: str
    member_count: int = 1
    is_member: bool = False
    is_admin: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GroupSearchResponse(BaseModel):
    items: List[GroupResponse]
    total: int
    page: int
    pages: int


class PostCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    attachments: List[str] = Field(default_factory=list)


class PostUpdate(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)
    attachments: Optional[List[str]] = None


class PostReactionRequest(BaseModel):
    emoji: str = Field(..., min_length=1, max_length=10)


class PostResponse(BaseModel):
    id: str
    group_id: str
    author_id: str
    author_name: str
    author_avatar: Optional[str] = None
    content: str
    attachments: List[str] = Field(default_factory=list)
    reactions: Dict[str, List[str]] = Field(default_factory=dict)
    reaction_counts: Dict[str, int] = Field(default_factory=dict)
    user_reacted_emoji: Optional[str] = None
    is_mine: bool = False
    is_edited: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class ResourceResponse(BaseModel):
    id: str
    group_id: str
    uploader_id: str
    uploader_name: str
    title: str
    description: Optional[str] = None
    file_url: str
    file_type: str
    file_size: int
    created_at: datetime

    model_config = {"from_attributes": True}


class GroupMemberResponse(BaseModel):
    user_id: str
    name: str
    email: str
    avatar_url: Optional[str] = None
    role: str
    joined_at: datetime
