from __future__ import annotations
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field
from datetime import datetime


class ReelBase(BaseModel):
    video_url: str
    thumbnail_url: Optional[str] = None
    caption: Optional[str] = None
    tags: list[str] = []
    duration_secs: Optional[int] = None
    college_id: Optional[UUID] = None
    club_id: Optional[UUID] = None
    event_id: Optional[UUID] = None   # optional link to a related event


class ReelCreate(ReelBase):
    pass


class ReelResponse(ReelBase):
    id: UUID
    creator_id: UUID
    views_count: int = 0
    likes_count: int = 0
    shares_count: int = 0
    comments_count: int = 0
    is_liked: bool = False          # populated per-request for authenticated user
    is_saved: bool = False          # populated per-request for authenticated user
    created_at: datetime

    class Config:
        from_attributes = True


class ReelViewPayload(BaseModel):
    watch_duration: Optional[int] = Field(None, ge=0, description="Seconds watched")


# ── Discover Page Models ──────────────────────────────────────


class ReelCardResponse(BaseModel):
    """Reel card for Discover grid"""
    id: UUID
    thumbnail_url: Optional[str] = None
    duration_secs: Optional[int] = None
    caption: Optional[str] = None
    tags: list[str] = []
    
    # Organizer info (top header)
    creator_id: UUID
    creator_name: str
    creator_avatar: Optional[str] = None
    creator_college: Optional[str] = None
    
    # Event link (shown on hover)
    event_id: Optional[UUID] = None
    event_name: Optional[str] = None
    
    # Interaction counts
    views_count: int = 0
    likes_count: int = 0
    comments_count: int = 0


class ReelDetailResponse(BaseModel):
    """Full reel details for viewer popup - left panel"""
    id: UUID
    thumbnail_url: Optional[str] = None
    video_url: str
    duration_secs: Optional[int] = None
    caption: Optional[str] = None
    created_at: datetime
    
    # Organizer info (overlaid at bottom)
    creator_id: UUID
    creator_name: str
    creator_avatar: Optional[str] = None
    creator_college: Optional[str] = None
    
    # Stats
    views_count: int = 0
    likes_count: int = 0
    comments_count: int = 0
    
    # User interaction state
    is_liked: bool = False
    is_saved: bool = False
    is_following_creator: bool = False


class ReelWithEventResponse(BaseModel):
    """Reel with linked event details - right panel"""
    id: UUID
    
    # Reel info
    caption: Optional[str] = None
    likes_count: int = 0
    comments_count: int = 0
    
    # Interaction state
    is_liked: bool = False
    is_saved: bool = False
    is_following_creator: bool = False
    
    # Event details (if linked)
    event: Optional[dict] = None  # Full event details from events endpoint
    

class ReelCommentResponse(BaseModel):
    """Comment on a reel"""
    id: UUID
    user_id: UUID
    user_name: str
    user_avatar: Optional[str] = None
    text: str
    likes_count: int = 0
    is_liked_by_current_user: bool = False
    created_at: datetime


class ReelCommentCreate(BaseModel):
    """Post a new comment"""
    text: str = Field(..., min_length=1, max_length=500)
