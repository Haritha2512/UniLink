from typing import Annotated, List
from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.profile import (
    ProfileCreate,
    ProfileUpdate,
    ProfileResponse,
    DEPARTMENTS,
)
from app.services import profile as profile_service

router = APIRouter(prefix="/profile", tags=["Profile System"])


@router.get("/departments", response_model=List[str], status_code=200)
async def get_departments():
    """Get list of available Saveetha University departments."""
    return DEPARTMENTS


@router.get("/me", response_model=ProfileResponse, status_code=200)
async def get_my_profile(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get profile of the currently authenticated student."""
    return await profile_service.get_profile_by_user_id(db, current_user.id)


@router.get("/{user_id}", response_model=ProfileResponse, status_code=200)
async def get_user_profile(
    user_id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get profile of any student by user ID."""
    return await profile_service.get_profile_by_user_id(db, user_id)


@router.post("", response_model=ProfileResponse, status_code=201)
async def create_profile(
    data: ProfileCreate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Create a new student profile."""
    return await profile_service.create_profile(db, current_user, data)


@router.put("/me", response_model=ProfileResponse, status_code=200)
async def update_profile(
    data: ProfileUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Update profile of the currently authenticated student."""
    return await profile_service.update_profile(db, current_user, data)


@router.post("/picture", status_code=200)
async def upload_picture(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    file: UploadFile = File(...),
):
    """Upload or update student profile picture."""
    url = await profile_service.save_profile_picture(db, current_user, file)
    return {"profile_picture_url": url, "message": "Profile picture uploaded successfully."}
