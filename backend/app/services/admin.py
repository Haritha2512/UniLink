from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status

from app.db.models import (
    User,
    Profile,
    StudyGroup,
    Event,
    MarketplaceListing,
    Connection,
    ModerationReport,
    AuditLog,
    Post,
    Resource,
)
from app.schemas.admin import (
    ModerationReportCreate,
    ModerationReportResponse,
    AdminUserResponse,
    AnalyticsOverviewResponse,
    AuditLogResponse,
)


async def create_report(
    db: AsyncSession, user: User, data: ModerationReportCreate
) -> ModerationReportResponse:
    report = ModerationReport(
        reporter_id=user.id,
        content_type=data.content_type.lower(),
        content_id=data.content_id,
        reason=data.reason.strip(),
        status="pending",
    )
    db.add(report)
    await db.flush()

    return ModerationReportResponse(
        id=report.id,
        reporter_id=user.id,
        reporter_name=user.name,
        content_type=report.content_type,
        content_id=report.content_id,
        reason=report.reason,
        status=report.status,
        created_at=report.created_at,
    )


async def get_analytics_overview(db: AsyncSession, admin_user: User) -> AnalyticsOverviewResponse:
    u_cnt = (await db.execute(select(func.count(User.id)))).scalar() or 0
    g_cnt = (await db.execute(select(func.count(StudyGroup.id)))).scalar() or 0
    e_cnt = (await db.execute(select(func.count(Event.id)))).scalar() or 0
    m_cnt = (await db.execute(select(func.count(MarketplaceListing.id)).where(MarketplaceListing.status == "available"))).scalar() or 0
    r_cnt = (await db.execute(select(func.count(ModerationReport.id)).where(ModerationReport.status == "pending"))).scalar() or 0
    c_cnt = (await db.execute(select(func.count(Connection.id)).where(Connection.status == "accepted"))).scalar() or 0

    return AnalyticsOverviewResponse(
        total_users=u_cnt,
        total_study_groups=g_cnt,
        total_events=e_cnt,
        active_listings=m_cnt,
        pending_reports=r_cnt,
        total_connections=c_cnt,
    )


async def list_users_admin(db: AsyncSession, admin_user: User, limit: int = 100) -> List[AdminUserResponse]:
    stmt = select(User).options(selectinload(User.profile)).order_by(User.created_at.desc()).limit(limit)
    res = await db.execute(stmt)
    users = res.scalars().all()

    return [
        AdminUserResponse(
            id=u.id,
            name=u.name,
            email=u.email,
            role=u.role,
            is_active=u.is_active,
            is_verified=u.is_verified,
            department=u.profile.department if u.profile else None,
            created_at=u.created_at,
        )
        for u in users
    ]


async def ban_user(db: AsyncSession, admin_user: User, target_user_id: str, reason: Optional[str] = None) -> dict:
    stmt = select(User).where(User.id == target_user_id)
    res = await db.execute(stmt)
    target = res.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    target.is_active = False

    audit = AuditLog(
        admin_id=admin_user.id,
        action="ban_user",
        target_type="user",
        target_id=target.id,
        details=reason or f"Banned user {target.email}",
    )
    db.add(audit)
    await db.flush()

    return {"message": f"User {target.name} has been banned."}


async def unban_user(db: AsyncSession, admin_user: User, target_user_id: str) -> dict:
    stmt = select(User).where(User.id == target_user_id)
    res = await db.execute(stmt)
    target = res.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    target.is_active = True

    audit = AuditLog(
        admin_id=admin_user.id,
        action="unban_user",
        target_type="user",
        target_id=target.id,
        details=f"Unbanned user {target.email}",
    )
    db.add(audit)
    await db.flush()

    return {"message": f"User {target.name} has been unbanned."}


async def remove_flagged_content(db: AsyncSession, admin_user: User, content_type: str, content_id: str) -> dict:
    c_type = content_type.lower()
    if c_type == "post":
        await db.execute(delete(Post).where(Post.id == content_id))
    elif c_type == "resource":
        await db.execute(delete(Resource).where(Resource.id == content_id))
    elif c_type == "listing":
        await db.execute(delete(MarketplaceListing).where(MarketplaceListing.id == content_id))
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported content type.")

    audit = AuditLog(
        admin_id=admin_user.id,
        action="delete_content",
        target_type=c_type,
        target_id=content_id,
        details=f"Deleted flagged {c_type}",
    )
    db.add(audit)
    await db.flush()

    return {"message": f"Content {content_id} removed successfully."}


async def list_reports(db: AsyncSession, admin_user: User, status_filter: Optional[str] = None) -> List[ModerationReportResponse]:
    stmt = select(ModerationReport).options(selectinload(ModerationReport.reporter)).order_by(ModerationReport.created_at.desc())
    if status_filter:
        stmt = stmt.where(ModerationReport.status == status_filter)

    res = await db.execute(stmt)
    reports = res.scalars().all()

    return [
        ModerationReportResponse(
            id=r.id,
            reporter_id=r.reporter_id,
            reporter_name=r.reporter.name if r.reporter else "Student",
            content_type=r.content_type,
            content_id=r.content_id,
            reason=r.reason,
            status=r.status,
            created_at=r.created_at,
        )
        for r in reports
    ]


async def resolve_report(db: AsyncSession, admin_user: User, report_id: str, action: str) -> dict:
    stmt = select(ModerationReport).where(ModerationReport.id == report_id)
    res = await db.execute(stmt)
    report = res.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    report.status = "action_taken" if action == "action_taken" else "dismissed"

    audit = AuditLog(
        admin_id=admin_user.id,
        action="resolve_report",
        target_type="report",
        target_id=report.id,
        details=f"Report resolved with status: {report.status}",
    )
    db.add(audit)
    await db.flush()

    return {"message": f"Report status updated to {report.status}."}


async def list_audit_logs(db: AsyncSession, admin_user: User, limit: int = 50) -> List[AuditLogResponse]:
    stmt = select(AuditLog).options(selectinload(AuditLog.admin)).order_by(AuditLog.created_at.desc()).limit(limit)
    res = await db.execute(stmt)
    logs = res.scalars().all()

    return [
        AuditLogResponse(
            id=l.id,
            admin_id=l.admin_id,
            admin_name=l.admin.name if l.admin else "Admin",
            action=l.action,
            target_type=l.target_type,
            target_id=l.target_id,
            details=l.details,
            created_at=l.created_at,
        )
        for l in logs
    ]
