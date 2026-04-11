from __future__ import annotations
from enum import Enum
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field
from datetime import datetime


class EventEligibility(str, Enum):
    ALL = "all"
    COLLEGE_ONLY = "college_only"


class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    college_id: Optional[UUID] = None
    club_id: Optional[UUID] = None
    start_at: datetime
    end_at: datetime
    venue: Optional[str] = None
    cover_image_url: Optional[str] = None
    tags: list[str] = []

    # ── Pricing ──────────────────────────────
    is_paid: bool = False
    price: Optional[float] = Field(None, ge=0, description="Amount in INR. None = free")
    currency: str = "INR"

    # ── Eligibility ──────────────────────────
    eligibility: EventEligibility = EventEligibility.ALL
    eligible_college_id: Optional[UUID] = Field(
        None,
        description=(
            "Required when eligibility=college_only. "
            "Only users whose college matches this id can register."
        ),
    )

    class Config:
        use_enum_values = True


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None
    venue: Optional[str] = None
    cover_image_url: Optional[str] = None
    tags: Optional[list[str]] = None
    is_paid: Optional[bool] = None
    price: Optional[float] = None
    eligibility: Optional[EventEligibility] = None
    eligible_college_id: Optional[UUID] = None


class EventResponse(EventBase):
    id: UUID
    creator_id: UUID
    status: str
    registrations_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── Filter schema used by GET /events ────────────────────────────────────────

class EventFilter(BaseModel):
    """
    Query params for listing / searching events.

    pricing:         free | paid | all  (default: all)
    eligibility:     all | college_only  (default: all)
    college_id:      filter events belonging to a specific college
    my_college_only: shortcut — return only events where
                     eligible_college_id == current user's college_id
    tag:             filter by tag
    search:          full-text search on title / description
    """

    pricing: Optional[str] = Field(None, pattern="^(free|paid|all)$")
    eligibility: Optional[EventEligibility] = None
    college_id: Optional[UUID] = None
    my_college_only: bool = False
    tag: Optional[str] = None
    search: Optional[str] = None
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0)


# ── Explore Page Models ──────────────────────────────────────────────


class EventCardResponse(BaseModel):
    """Card for event grid (Explore page)"""
    id: UUID
    title: str
    cover_image_url: Optional[str] = None
    category: str  # Main tag/category
    college_name: Optional[str] = None
    city: Optional[str] = None
    start_at: datetime
    price: Optional[float] = None
    is_paid: bool = False
    registrations_count: int = 0


class FeaturedEventResponse(BaseModel):
    """Featured/Carousel event for Explore page"""
    id: UUID
    title: str
    cover_image_url: Optional[str] = None
    category: str
    college_name: Optional[str] = None
    city: Optional[str] = None
    start_at: datetime
    prize_pool: Optional[float] = None
    is_sponsored: bool = False
    promotion_priority: int = 0


class CategoryWithCountResponse(BaseModel):
    """Category with event count (filter tabs)"""
    id: str
    name: str
    icon: Optional[str] = None
    event_count: int = 0


class EventSearchResult(BaseModel):
    """Search result item"""
    id: UUID
    title: str
    type: str  # "event" | "college" | "club"
    cover_image_url: Optional[str] = None
    subtitle: Optional[str] = None  # college name or club name


class EventSearchFilters(BaseModel):
    """Search request with filters"""
    query: Optional[str] = None
    category: Optional[str] = None
    city: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    is_paid: Optional[bool] = None
    is_online: Optional[bool] = None
