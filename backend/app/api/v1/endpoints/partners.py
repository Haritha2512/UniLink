from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.partner import PartnerSearchResponse
from app.services import partner as partner_service

router = APIRouter(prefix="/partners", tags=["Study Partner Matching"])


@router.get("/search", response_model=PartnerSearchResponse, status_code=200)
async def search_partners(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    department: Optional[str] = Query(None, description="Filter by department"),
    year_of_study: Optional[int] = Query(None, ge=1, le=4, description="Filter by year"),
    subject: Optional[str] = Query(None, description="Filter by subject"),
    skill: Optional[str] = Query(None, description="Filter by skill"),
    query: Optional[str] = Query(None, description="Search term for name, skills, bio"),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
):
    """
    Search and filter study partners with similarity match score recommendations.
    """
    return await partner_service.search_study_partners(
        db=db,
        current_user_id=current_user.id,
        department=department,
        year_of_study=year_of_study,
        subject=subject,
        skill=skill,
        query=query,
        page=page,
        limit=limit,
    )


@router.get("/recommendations", response_model=PartnerSearchResponse, status_code=200)
async def get_top_recommendations(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(6, ge=1, le=20),
):
    """
    Get top AI-recommended study partners based on vector similarity.
    """
    return await partner_service.search_study_partners(
        db=db,
        current_user_id=current_user.id,
        page=1,
        limit=limit,
    )
