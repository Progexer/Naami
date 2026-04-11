from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HighlightCreate(BaseModel):
    """Model for creating a new highlight (story)"""
    image_url: str  # Supabase Storage public URL
    caption: Optional[str] = None
    duration_seconds: int = 5  # Display duration (default 5 seconds)


class HighlightResponse(BaseModel):
    """Model for highlight response"""
    id: str
    user_id: str
    image_url: str
    caption: Optional[str] = None
    duration_seconds: int
    is_active: bool
    created_at: datetime
    user: Optional[dict] = None  # User info (id, name, avatar_url)
    seen: bool = False  # Whether current user has seen it
