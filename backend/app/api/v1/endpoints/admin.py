from typing import Annotated, List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser, AdminUser
from app.schemas.admin import (
    ModerationReportCreate,
    ModerationReportResponse,
    AdminUserResponse,
    AnalyticsOverviewResponse,
    AuditLogResponse,
)
from app.services import admin as admin_service

router = APIRouter(prefix="/admin", tags=["Admin & Moderation"])


@router.post("/reports", response_model=ModerationReportResponse, status_code=201)
async def create_report(
    data: ModerationReportCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Submit a moderation report / flag for inappropriate content or user behavior."""
    return await admin_service.create_report(db, current_user, data)


@router.get("/analytics", response_model=AnalyticsOverviewResponse, status_code=200)
async def get_analytics_overview(
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get platform-wide analytics summary metrics (Admin only)."""
    return await admin_service.get_analytics_overview(db, admin_user)


@router.get("/users", response_model=List[AdminUserResponse], status_code=200)
async def list_users_admin(
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(100, ge=1, le=500),
):
    """List registered users with status and department info (Admin only)."""
    return await admin_service.list_users_admin(db, admin_user, limit=limit)


@router.post("/users/{id}/ban", status_code=200)
async def ban_user(
    id: str,
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    reason: Optional[str] = Query(None),
):
    """Ban/Deactivate a student user account (Admin only)."""
    return await admin_service.ban_user(db, admin_user, id, reason=reason)


@router.post("/users/{id}/unban", status_code=200)
async def unban_user(
    id: str,
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Unban/Activate a student user account (Admin only)."""
    return await admin_service.unban_user(db, admin_user, id)


@router.delete("/content/{content_type}/{content_id}", status_code=200)
async def remove_flagged_content(
    content_type: str,
    content_id: str,
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Remove flagged content item (post, resource, or marketplace listing) (Admin only)."""
    return await admin_service.remove_flagged_content(db, admin_user, content_type, content_id)


@router.get("/reports", response_model=List[ModerationReportResponse], status_code=200)
async def list_reports(
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    status_filter: Optional[str] = Query(None),
):
    """List content moderation queue reports (Admin only)."""
    return await admin_service.list_reports(db, admin_user, status_filter=status_filter)


@router.put("/reports/{id}/resolve", status_code=200)
async def resolve_report(
    id: str,
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    action: str = Query("action_taken", description="action_taken or dismissed"),
):
    """Resolve a moderation report status (Admin only)."""
    return await admin_service.resolve_report(db, admin_user, id, action=action)


@router.get("/audit-logs", response_model=List[AuditLogResponse], status_code=200)
async def list_audit_logs(
    admin_user: AdminUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(50, ge=1, le=200),
):
    """List administrative audit trail logs (Admin only)."""
    return await admin_service.list_audit_logs(db, admin_user, limit=limit)
