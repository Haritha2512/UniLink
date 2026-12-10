from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class PartnerCardResponse(BaseModel):
    id: str  # user_id
    name: str
    email: str
    profile_picture_url: Optional[str] = None
    department: str
    year_of_study: int
    bio: Optional[str] = None
    subjects: List[str] = Field(default_factory=list)
    academic_interests: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    career_interests: List[str] = Field(default_factory=list)
    availability: Dict[str, Any] = Field(default_factory=dict)
    
    # Recommendation metrics
    match_percentage: int = 0
    overlapping_skills: List[str] = Field(default_factory=list)
    overlapping_subjects: List[str] = Field(default_factory=list)
    
    # Connection state relative to requestor
    connection_status: str = "none"  # "none", "pending_sent", "pending_received", "accepted", "rejected"
    connection_id: Optional[str] = None

    model_config = {"from_attributes": True}


class PartnerSearchResponse(BaseModel):
    items: List[PartnerCardResponse]
    total: int
    page: int
    pages: int


class ConnectionRequest(BaseModel):
    receiver_id: str


class ConnectionRespondRequest(BaseModel):
    status: str  # "accepted" or "rejected"


class ConnectionItemResponse(BaseModel):
    id: str
    status: str
    created_at: datetime
    other_user: PartnerCardResponse
