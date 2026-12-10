from typing import Annotated, Optional, List
from fastapi import APIRouter, Depends, Form, File, UploadFile, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.deps import CurrentUser
from app.schemas.marketplace import (
    ListingCreate,
    ListingUpdate,
    ListingResponse,
    ListingSearchResponse,
)
from app.services import marketplace as marketplace_service

router = APIRouter(prefix="/marketplace", tags=["Campus Marketplace"])


@router.post("/create", response_model=ListingResponse, status_code=201)
async def create_listing(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    price: float = Form(...),
    condition: str = Form(...),
    image_files: Optional[List[UploadFile]] = File(None),
):
    """Create a new marketplace item listing with optional multiple photo uploads."""
    data = ListingCreate(
        title=title,
        description=description,
        category=category,
        price=price,
        condition=condition,
    )
    return await marketplace_service.create_listing(db, current_user, data, image_files)


@router.get("/list", response_model=ListingSearchResponse, status_code=200)
async def list_items(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
    category: Optional[str] = Query(None),
    condition: Optional[str] = Query(None),
    item_status: str = Query("available"),
    min_price: Optional[float] = Query(None),
    max_price: Optional[float] = Query(None),
    query: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
):
    """List marketplace listings with category, condition, price range, and search filters."""
    return await marketplace_service.list_items(
        db,
        current_user,
        category=category,
        condition=condition,
        item_status=item_status,
        min_price=min_price,
        max_price=max_price,
        query=query,
        page=page,
        limit=limit,
    )


@router.get("/my-listings", response_model=List[ListingResponse], status_code=200)
async def get_my_listings(
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get list of marketplace items listed by current user."""
    return await marketplace_service.get_my_listings(db, current_user)


@router.get("/{id}", response_model=ListingResponse, status_code=200)
async def get_item_detail(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get marketplace listing details by ID."""
    return await marketplace_service.get_item_detail(db, current_user, id)


@router.put("/{id}/update", response_model=ListingResponse, status_code=200)
async def update_listing(
    id: str,
    data: ListingUpdate,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Update listing details (seller only)."""
    return await marketplace_service.update_listing(db, current_user, id, data)


@router.put("/{id}/mark-sold", response_model=ListingResponse, status_code=200)
async def mark_as_sold(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Mark marketplace item as sold (seller only)."""
    return await marketplace_service.mark_as_sold(db, current_user, id)


@router.delete("/{id}", status_code=200)
async def delete_listing(
    id: str,
    current_user: CurrentUser,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Delete a listing (seller only)."""
    return await marketplace_service.delete_listing(db, current_user, id)
