from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

MARKETPLACE_CATEGORIES = [
    "Textbooks",
    "Electronics",
    "Lab Equipment",
    "Hostel Essentials",
    "Stationery",
    "Other",
]

ITEM_CONDITIONS = ["Brand New", "Like New", "Good", "Fair"]


class ListingCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10, max_length=5000)
    category: str = Field(..., min_length=2, max_length=50)
    price: float = Field(..., ge=0.0)
    condition: str = Field(..., min_length=2, max_length=50)


class ListingUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = Field(None, min_length=10, max_length=5000)
    category: Optional[str] = Field(None, min_length=2, max_length=50)
    price: Optional[float] = Field(None, ge=0.0)
    condition: Optional[str] = Field(None, min_length=2, max_length=50)
    status: Optional[str] = Field(None, max_length=20)


class ListingResponse(BaseModel):
    id: str
    title: str
    description: str
    category: str
    price: float
    condition: str
    images: List[str] = []
    seller_id: str
    seller_name: str
    seller_email: str
    status: str = "available"
    is_seller: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ListingSearchResponse(BaseModel):
    items: List[ListingResponse]
    total: int
    page: int
    pages: int
