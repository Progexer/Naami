from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


class UserProfile(BaseModel):
    id: str
    email: EmailStr
    name: str
    username: Optional[str] = None
    college_id: Optional[str] = None
    course: Optional[str] = None
    year: Optional[str] = None
    phone: Optional[str] = None
    secondary_email: Optional[EmailStr] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    is_verified: bool = False
    rating: float = 0.0
    events_hosted: int = 0
    events_attended: int = 0
    points: int = 0
    created_at: Optional[datetime] = None


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    college_id: Optional[str] = None
    course: Optional[str] = None
    year: Optional[str] = None
    phone: Optional[str] = None
    secondary_email: Optional[EmailStr] = None
    bio: Optional[str] = None


class RateUserRequest(BaseModel):
    rating: float  # 1.0 to 5.0
    event_id: str


# ── Extended User Profile for Home Page ─────────────────────────────
class UserSkillProfile(BaseModel):
    id: str
    name: str
    username: Optional[str] = None
    avatar_url: Optional[str] = None
    college_name: Optional[str] = None
    course: Optional[str] = None
    year: Optional[str] = None
    skills: List[str] = []  # React, UI/UX, Python etc
    connections_count: int = 0
    naami_points: int = 0
    rating: float = 0.0


class UserSuggestion(BaseModel):
    id: str
    name: str
    username: Optional[str] = None
    profile_photo: Optional[str] = None
    college_name: Optional[str] = None
    mutual_connections: List[str] = []  # List of mutual connection names
    mutual_count: int = 0
    is_followed: bool = False


class FollowRequest(BaseModel):
    user_id: str
