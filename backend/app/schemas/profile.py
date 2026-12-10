from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime

DEPARTMENTS = [
    "Artificial Intelligence & Data Science (AI&DS)",
    "Computer Science & Engineering (CSE)",
    "Electronics & Communication Engineering (ECE)",
    "Electrical & Electronics Engineering (EEE)",
    "Information Technology (IT)",
    "Mechanical Engineering (MECH)",
    "Civil Engineering (CIVIL)",
    "Biomedical Engineering",
    "Chemical Engineering",
    "Master of Business Administration (MBA)",
    "Bachelor of Business Administration (BBA)",
    "Other",
]


class ProfileBase(BaseModel):
    department: str = Field(..., min_length=2, max_length=100)
    year_of_study: int = Field(..., ge=1, le=4, description="Year of study (1 to 4)")
    bio: Optional[str] = Field(None, max_length=1000)
    subjects: List[str] = Field(default_factory=list)
    academic_interests: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    career_interests: List[str] = Field(default_factory=list)
    availability: Dict[str, Any] = Field(default_factory=dict)

    @field_validator("subjects", "academic_interests", "skills", "career_interests", mode="before")
    @classmethod
    def clean_tags(cls, v: Any) -> List[str]:
        if isinstance(v, list):
            return [str(item).strip() for item in v if str(item).strip()]
        return []


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(BaseModel):
    department: Optional[str] = Field(None, min_length=2, max_length=100)
    year_of_study: Optional[int] = Field(None, ge=1, le=4)
    bio: Optional[str] = Field(None, max_length=1000)
    subjects: Optional[List[str]] = None
    academic_interests: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    career_interests: Optional[List[str]] = None
    availability: Optional[Dict[str, Any]] = None


class ProfileResponse(ProfileBase):
    id: str
    user_id: str
    name: str
    email: str
    profile_picture_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
