from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class College(BaseModel):
    id: str
    name: str
    logo_url: Optional[str] = None
    bio: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    followers_count: int = 0
    clubs_count: int = 0
    created_at: Optional[datetime] = None


class CreateCollegeRequest(BaseModel):
    name: str
    bio: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None


class UpdateCollegeRequest(BaseModel):
    name: Optional[str] = None
    bio: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
