from typing import Annotated, List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.notification import (
    DeviceTokenRegister,
    NotificationResponse,
    NotificationCountResponse,
)
from app.services import notification as notification_service

router = APIRouter(prefix="/notifications", tags=["Notifications System"])


@router.post("/device-token", status_code=200)
async def register_device_token(
    data: DeviceTokenRegister,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Register Firebase FCM device token for mobile push notifications."""
    return await notification_service.register_device_token(db, current_user, data.fcm_token)


@router.get("/my", response_model=List[NotificationResponse], status_code=200)
async def list_my_notifications(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=100),
):
    """List in-app notifications for the current student."""
    return await notification_service.list_my_notifications(db, current_user, limit=limit)


@router.put("/{id}/read", status_code=200)
async def mark_notification_read(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Mark a single notification as read."""
    return await notification_service.mark_notification_read(db, current_user, id)


@router.put("/read-all", status_code=200)
async def mark_all_notifications_read(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Mark all unread notifications as read."""
    return await notification_service.mark_all_notifications_read(db, current_user)


@router.get("/unread-count", response_model=NotificationCountResponse, status_code=200)
async def get_unread_count(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get count of unread notifications for badge count."""
    cnt = await notification_service.get_unread_count(db, current_user)
    return NotificationCountResponse(unread_count=cnt)
