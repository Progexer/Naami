from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HighlightCreate(BaseModel):
    image_url: str
    caption: Optional[str] = None
    duration: int = 10  # seconds to display


class HighlightResponse(BaseModel):
    id: str
    user_id: str
    image_url: str
    caption: Optional[str] = None
    duration: int = 10
    expires_at: datetime
    created_at: datetime
    # joined fields
    user_name: Optional[str] = None
    user_avatar: Optional[str] = None
    user_college: Optional[str] = None
    seen: bool = False  # whether the requesting user has seen this highlight
