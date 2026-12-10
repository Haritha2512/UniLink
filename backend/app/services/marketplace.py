import os
import uuid
import math
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, status, UploadFile

from app.db.models import User, MarketplaceListing
from app.schemas.marketplace import (
    ListingCreate,
    ListingUpdate,
    ListingResponse,
    ListingSearchResponse,
)

MARKETPLACE_UPLOAD_DIR = os.path.join(os.getcwd(), "uploads", "marketplace")
os.makedirs(MARKETPLACE_UPLOAD_DIR, exist_ok=True)


async def create_listing(
    db: AsyncSession,
    user: User,
    data: ListingCreate,
    image_files: Optional[List[UploadFile]] = None,
) -> ListingResponse:
    uploaded_image_urls: List[str] = []

    if image_files:
        for file in image_files:
            if not file.filename:
                continue
            contents = await file.read()
            if len(contents) > 10 * 1024 * 1024:  # 10MB limit per image
                continue

            ext = file.filename.split(".")[-1].lower() if "." in file.filename else "jpg"
            filename = f"item_{uuid.uuid4().hex[:8]}.{ext}"
            filepath = os.path.join(MARKETPLACE_UPLOAD_DIR, filename)

            with open(filepath, "wb") as f:
                f.write(contents)

            uploaded_image_urls.append(f"/static/marketplace/{filename}")

    listing = MarketplaceListing(
        title=data.title.strip(),
        description=data.description.strip(),
        category=data.category.strip(),
        price=data.price,
        condition=data.condition.strip(),
        images=uploaded_image_urls,
        seller_id=user.id,
        status="available",
    )
    db.add(listing)
    await db.flush()

    return ListingResponse(
        id=listing.id,
        title=listing.title,
        description=listing.description,
        category=listing.category,
        price=listing.price,
        condition=listing.condition,
        images=listing.images,
        seller_id=user.id,
        seller_name=user.name,
        seller_email=user.email,
        status=listing.status,
        is_seller=True,
        created_at=listing.created_at,
        updated_at=listing.updated_at,
    )


async def list_items(
    db: AsyncSession,
    user: User,
    category: Optional[str] = None,
    condition: Optional[str] = None,
    item_status: str = "available",
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    query: Optional[str] = None,
    page: int = 1,
    limit: int = 12,
) -> ListingSearchResponse:
    stmt = select(MarketplaceListing).options(selectinload(MarketplaceListing.seller))

    if item_status and item_status.lower() != "all":
        stmt = stmt.where(MarketplaceListing.status == item_status.lower())

    if category and category.lower() != "all":
        stmt = stmt.where(MarketplaceListing.category == category)

    if condition and condition.lower() != "all":
        stmt = stmt.where(MarketplaceListing.condition == condition)

    if min_price is not None:
        stmt = stmt.where(MarketplaceListing.price >= min_price)

    if max_price is not None:
        stmt = stmt.where(MarketplaceListing.price <= max_price)

    if query:
        q = f"%{query.strip()}%"
        stmt = stmt.where(
            or_(
                MarketplaceListing.title.ilike(q),
                MarketplaceListing.description.ilike(q),
                MarketplaceListing.category.ilike(q),
            )
        )

    stmt = stmt.order_by(MarketplaceListing.created_at.desc())
    res = await db.execute(stmt)
    all_listings = res.scalars().all()

    items: List[ListingResponse] = []
    for item in all_listings:
        items.append(
            ListingResponse(
                id=item.id,
                title=item.title,
                description=item.description,
                category=item.category,
                price=item.price,
                condition=item.condition,
                images=item.images,
                seller_id=item.seller_id,
                seller_name=item.seller.name if item.seller else "Student Seller",
                seller_email=item.seller.email if item.seller else "",
                status=item.status,
                is_seller=item.seller_id == user.id,
                created_at=item.created_at,
                updated_at=item.updated_at,
            )
        )

    total = len(items)
    pages = math.ceil(total / limit) if total > 0 else 1
    offset = (page - 1) * limit
    paginated = items[offset : offset + limit]

    return ListingSearchResponse(items=paginated, total=total, page=page, pages=pages)


async def get_item_detail(db: AsyncSession, user: User, listing_id: str) -> ListingResponse:
    stmt = (
        select(MarketplaceListing)
        .options(selectinload(MarketplaceListing.seller))
        .where(MarketplaceListing.id == listing_id)
    )
    res = await db.execute(stmt)
    item = res.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found.")

    return ListingResponse(
        id=item.id,
        title=item.title,
        description=item.description,
        category=item.category,
        price=item.price,
        condition=item.condition,
        images=item.images,
        seller_id=item.seller_id,
        seller_name=item.seller.name if item.seller else "Student Seller",
        seller_email=item.seller.email if item.seller else "",
        status=item.status,
        is_seller=item.seller_id == user.id,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


async def update_listing(
    db: AsyncSession, user: User, listing_id: str, data: ListingUpdate
) -> ListingResponse:
    res = await db.execute(select(MarketplaceListing).where(MarketplaceListing.id == listing_id))
    item = res.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found.")
    if item.seller_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only update your own listings.")

    if data.title is not None:
        item.title = data.title.strip()
    if data.description is not None:
        item.description = data.description.strip()
    if data.category is not None:
        item.category = data.category.strip()
    if data.price is not None:
        item.price = data.price
    if data.condition is not None:
        item.condition = data.condition.strip()
    if data.status is not None:
        item.status = data.status.strip()

    await db.flush()
    return await get_item_detail(db, user, listing_id)


async def mark_as_sold(db: AsyncSession, user: User, listing_id: str) -> ListingResponse:
    return await update_listing(db, user, listing_id, ListingUpdate(status="sold"))


async def delete_listing(db: AsyncSession, user: User, listing_id: str) -> dict:
    res = await db.execute(select(MarketplaceListing).where(MarketplaceListing.id == listing_id))
    item = res.scalar_one_or_none()

    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Listing not found.")
    if item.seller_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only delete your own listings.")

    await db.delete(item)
    await db.flush()
    return {"message": "Listing deleted successfully."}


async def get_my_listings(db: AsyncSession, user: User) -> List[ListingResponse]:
    stmt = (
        select(MarketplaceListing)
        .options(selectinload(MarketplaceListing.seller))
        .where(MarketplaceListing.seller_id == user.id)
        .order_by(MarketplaceListing.created_at.desc())
    )
    res = await db.execute(stmt)
    listings = res.scalars().all()

    return [
        ListingResponse(
            id=item.id,
            title=item.title,
            description=item.description,
            category=item.category,
            price=item.price,
            condition=item.condition,
            images=item.images,
            seller_id=item.seller_id,
            seller_name=user.name,
            seller_email=user.email,
            status=item.status,
            is_seller=True,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )
        for item in listings
    ]
