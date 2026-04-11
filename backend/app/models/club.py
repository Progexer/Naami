from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Club(BaseModel):
    id: str
    college_id: str
    name: str
    description: Optional[str] = None
    avatar_url: Optional[str] = None
    category: Optional[str] = None  # tech, cultural, sports, etc.
    followers_count: int = 0
    events_count: int = 0
    created_by: str
    created_at: Optional[datetime] = None


class CreateClubRequest(BaseModel):
    college_id: str
    name: str
    description: Optional[str] = None
    category: Optional[str] = None


class UpdateClubRequest(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
