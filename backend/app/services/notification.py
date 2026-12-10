import json
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from fastapi import HTTPException, status

from app.db.models import User, Notification
from app.schemas.notification import NotificationResponse
from app.core.redis import get_redis_client


async def register_device_token(db: AsyncSession, user: User, fcm_token: str) -> dict:
    user.fcm_token = fcm_token
    await db.flush()
    return {"message": "FCM device token registered successfully."}


async def create_notification(
    db: AsyncSession,
    user_id: str,
    type: str,
    title: str,
    body: str,
    data: Optional[Dict[str, Any]] = None,
) -> NotificationResponse:
    notif = Notification(
        user_id=user_id,
        type=type,
        title=title,
        body=body,
        data=data or {},
        is_read=False,
    )
    db.add(notif)
    await db.flush()

    resp = NotificationResponse.model_validate(notif)

    # Publish to Redis for real-time in-app delivery
    try:
        redis = get_redis_client()
        if redis:
            payload = {
                "type": "notification",
                "notification": resp.model_dump(mode="json"),
            }
            await redis.publish(f"user:{user_id}:notifications", json.dumps(payload))
    except Exception:
        pass

    # Send FCM Push if token present
    try:
        user_res = await db.execute(select(User).where(User.id == user_id))
        target_user = user_res.scalar_one_or_none()
        if target_user and target_user.fcm_token:
            _dispatch_fcm_push(target_user.fcm_token, title, body, data or {})
    except Exception:
        pass

    return resp


async def list_my_notifications(db: AsyncSession, user: User, limit: int = 50) -> List[NotificationResponse]:
    stmt = (
        select(Notification)
        .where(Notification.user_id == user.id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
    )
    res = await db.execute(stmt)
    items = res.scalars().all()
    return [NotificationResponse.model_validate(n) for n in items]


async def mark_notification_read(db: AsyncSession, user: User, notification_id: str) -> dict:
    stmt = select(Notification).where(
        Notification.id == notification_id,
        Notification.user_id == user.id,
    )
    res = await db.execute(stmt)
    notif = res.scalar_one_or_none()
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")

    notif.is_read = True
    await db.flush()
    return {"message": "Notification marked as read."}


async def mark_all_notifications_read(db: AsyncSession, user: User) -> dict:
    stmt = (
        update(Notification)
        .where(
            Notification.user_id == user.id,
            Notification.is_read == False,
        )
        .values(is_read=True)
    )
    await db.execute(stmt)
    await db.flush()
    return {"message": "All notifications marked as read."}


async def get_unread_count(db: AsyncSession, user: User) -> int:
    stmt = select(func.count(Notification.id)).where(
        Notification.user_id == user.id,
        Notification.is_read == False,
    )
    res = await db.execute(stmt)
    return res.scalar() or 0


def _dispatch_fcm_push(fcm_token: str, title: str, body: str, data: dict):
    """Simulated FCM HTTP v1 push dispatch for notification delivery."""
    print(f"📲 FCM Push sent to {fcm_token[:10]}... | Title: {title} | Body: {body}")
