from typing import Annotated, Optional, List
from fastapi import APIRouter, Depends, Form, File, UploadFile, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.group import (
    GroupCreate,
    GroupResponse,
    GroupSearchResponse,
    PostCreate,
    PostUpdate,
    PostReactionRequest,
    PostResponse,
    ResourceResponse,
    GroupMemberResponse,
)
from app.services import group as group_service

router = APIRouter(prefix="/groups", tags=["Academic Collaboration Hub"])


@router.post("/create", response_model=GroupResponse, status_code=201)
async def create_study_group(
    data: GroupCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Create a new academic study group."""
    return await group_service.create_group(db, current_user, data)


@router.get("/discover", response_model=GroupSearchResponse, status_code=200)
async def discover_groups(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    department: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    query: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
):
    """Discover study groups with search and filters."""
    return await group_service.discover_groups(
        db, current_user, department=department, subject=subject, query=query, page=page, limit=limit
    )


@router.get("/my", response_model=List[GroupResponse], status_code=200)
async def get_my_groups(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get list of study groups joined by current user."""
    return await group_service.get_my_groups(db, current_user)


@router.get("/{id}", response_model=GroupResponse, status_code=200)
async def get_group_details(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get details of a specific study group."""
    return await group_service.get_group_detail(db, current_user, id)


@router.post("/{id}/join", response_model=GroupResponse, status_code=200)
async def join_group(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Join a study group."""
    return await group_service.join_group(db, current_user, id)


@router.post("/{id}/leave", status_code=200)
async def leave_group(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Leave a study group."""
    return await group_service.leave_group(db, current_user, id)


# ─── Group Feed & Discussions ───────────────────────────────────────────────

@router.get("/{id}/posts", response_model=List[PostResponse], status_code=200)
async def get_group_posts(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get discussion feed posts for a study group."""
    return await group_service.get_group_posts(db, current_user, id)


@router.post("/{id}/posts", response_model=PostResponse, status_code=201)
async def create_group_post(
    id: str,
    data: PostCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Create a discussion post in a study group."""
    return await group_service.create_post(db, current_user, id, data)


@router.put("/{id}/posts/{post_id}", response_model=PostResponse, status_code=200)
async def update_group_post(
    id: str,
    post_id: str,
    data: PostUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Update a discussion post."""
    return await group_service.update_post(db, current_user, id, post_id, data)


@router.delete("/{id}/posts/{post_id}", status_code=200)
async def delete_group_post(
    id: str,
    post_id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Delete a discussion post."""
    return await group_service.delete_post(db, current_user, id, post_id)


@router.post("/{id}/posts/{post_id}/react", response_model=PostResponse, status_code=200)
async def react_to_post(
    id: str,
    post_id: str,
    data: PostReactionRequest,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Toggle emoji reaction on a post."""
    return await group_service.toggle_post_reaction(db, current_user, post_id, data.emoji)


# ─── Group Notes & Resources ─────────────────────────────────────────────────

@router.get("/{id}/resources", response_model=List[ResourceResponse], status_code=200)
async def get_group_resources(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get study materials & notes uploaded to a group."""
    return await group_service.get_group_resources(db, id)


@router.post("/{id}/resources", response_model=ResourceResponse, status_code=201)
async def upload_group_resource(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    title: str = Form(...),
    description: Optional[str] = Form(None),
    file: UploadFile = File(...),
):
    """Upload notes or PDF resources for group members."""
    return await group_service.upload_group_resource(db, current_user, id, file, title, description)


@router.get("/{id}/members", response_model=List[GroupMemberResponse], status_code=200)
async def get_group_members(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get member list of a study group."""
    return await group_service.get_group_members(db, id)
