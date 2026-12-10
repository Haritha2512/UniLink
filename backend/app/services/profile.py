import os
import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status, UploadFile

from app.db.models import User, Profile
from app.schemas.profile import ProfileCreate, ProfileUpdate, ProfileResponse

UPLOAD_DIR = os.path.join(os.getcwd(), "uploads", "avatars")
os.makedirs(UPLOAD_DIR, exist_ok=True)


async def get_profile_by_user_id(db: AsyncSession, user_id: str) -> ProfileResponse:
    # Query user with profile loaded
    result = await db.execute(
        select(User).options(selectinload(User.profile)).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    if not user.profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Profile not created yet."
        )

    p = user.profile
    return ProfileResponse(
        id=p.id,
        user_id=user.id,
        name=user.name,
        email=user.email,
        department=p.department,
        year_of_study=p.year_of_study,
        bio=p.bio,
        profile_picture_url=p.profile_picture_url,
        subjects=p.subjects or [],
        academic_interests=p.academic_interests or [],
        skills=p.skills or [],
        career_interests=p.career_interests or [],
        availability=p.availability or {},
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


async def create_profile(
    db: AsyncSession, user: User, data: ProfileCreate
) -> ProfileResponse:
    # Check if profile already exists
    existing = await db.execute(select(Profile).where(Profile.user_id == user.id))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Profile already exists. Use PUT /profile/me to update.",
        )

    profile = Profile(
        user_id=user.id,
        department=data.department,
        year_of_study=data.year_of_study,
        bio=data.bio,
        subjects=data.subjects,
        academic_interests=data.academic_interests,
        skills=data.skills,
        career_interests=data.career_interests,
        availability=data.availability,
    )
    db.add(profile)
    await db.flush()
    await db.refresh(profile)

    return ProfileResponse(
        id=profile.id,
        user_id=user.id,
        name=user.name,
        email=user.email,
        department=profile.department,
        year_of_study=profile.year_of_study,
        bio=profile.bio,
        profile_picture_url=profile.profile_picture_url,
        subjects=profile.subjects,
        academic_interests=profile.academic_interests,
        skills=profile.skills,
        career_interests=profile.career_interests,
        availability=profile.availability,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


async def update_profile(
    db: AsyncSession, user: User, data: ProfileUpdate
) -> ProfileResponse:
    result = await db.execute(select(Profile).where(Profile.user_id == user.id))
    profile = result.scalar_one_or_none()

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Please create a profile first.",
        )

    update_dict = data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if value is not None:
            setattr(profile, field, value)

    await db.flush()
    await db.refresh(profile)

    return ProfileResponse(
        id=profile.id,
        user_id=user.id,
        name=user.name,
        email=user.email,
        department=profile.department,
        year_of_study=profile.year_of_study,
        bio=profile.bio,
        profile_picture_url=profile.profile_picture_url,
        subjects=profile.subjects,
        academic_interests=profile.academic_interests,
        skills=profile.skills,
        career_interests=profile.career_interests,
        availability=profile.availability,
        created_at=profile.created_at,
        updated_at=profile.updated_at,
    )


async def save_profile_picture(
    db: AsyncSession, user: User, file: UploadFile
) -> str:
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image format. Only JPEG, PNG, and WebP are allowed.",
        )

    ext = file.filename.split(".")[-1] if file.filename and "." in file.filename else "jpg"
    filename = f"avatar_{user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    contents = await file.read()
    if len(contents) > 5 * 1024 * 1024:  # 5MB max
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Image size exceeds 5MB limit.",
        )

    with open(filepath, "wb") as f:
        f.write(contents)

    picture_url = f"/static/avatars/{filename}"

    # Update profile picture URL in DB if profile exists
    result = await db.execute(select(Profile).where(Profile.user_id == user.id))
    profile = result.scalar_one_or_none()
    if profile:
        profile.profile_picture_url = picture_url
        await db.flush()

    return picture_url
