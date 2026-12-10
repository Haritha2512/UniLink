from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ModerationReportCreate(BaseModel):
    content_type: str = Field(..., description="post, resource, listing, user")
    content_id: str
    reason: str = Field(..., min_length=5, max_length=1000)


class ModerationReportResponse(BaseModel):
    id: str
    reporter_id: str
    reporter_name: str
    content_type: str
    content_id: str
    reason: str
    status: str  # pending, action_taken, dismissed
    created_at: datetime

    model_config = {"from_attributes": True}


class AdminUserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    is_active: bool
    is_verified: bool
    department: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalyticsOverviewResponse(BaseModel):
    total_users: int
    total_study_groups: int
    total_events: int
    active_listings: int
    pending_reports: int
    total_connections: int


class AuditLogResponse(BaseModel):
    id: str
    admin_id: str
    admin_name: str
    action: str
    target_type: str
    target_id: str
    details: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
