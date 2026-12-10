from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class DeviceTokenRegister(BaseModel):
    fcm_token: str = Field(..., min_length=1)


class NotificationResponse(BaseModel):
    id: str
    user_id: str
    type: str
    title: str
    body: str
    data: Dict[str, Any] = {}
    is_read: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationCountResponse(BaseModel):
    unread_count: int
