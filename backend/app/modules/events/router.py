"""
naami/server/app/modules/events/router.py
"""
from uuid import UUID
from typing import Literal, Optional
from fastapi import APIRouter, Depends, Query, HTTPException

from app.middleware.auth import get_current_user, get_current_user_id
from app.models.event import EventCreate, EventUpdate, EventFilter
from app.modules.events.service import EventService
from app.modules.feed import recommendation as rec

router = APIRouter(prefix="/events", tags=["events"])


# ─── Special-purpose home screen endpoints (must be before /{event_id}) ──────

@router.get("/trending")
async def get_trending_events(
    limit: int = Query(10, ge=1, le=30),
    current_user=Depends(get_current_user),
):
    """
    Top trending events nationwide.
    Ranked by registrations in the last 7 days, descending.
    Used by: Right panel — Trending Nationwide card.
    """
    service = EventService()
    return await service.get_trending(limit=limit)


@router.get("/closing-soon")
async def get_closing_soon_events(
    limit: int = Query(10, ge=1, le=30),
    current_user=Depends(get_current_user),
):
    """
    Events whose registration deadline is within 7 days.
    Sorted by closest deadline first.
    Each event includes seats_filled, seats_total for the progress bar.
    Used by: Right panel — Closing Soon card.
    """
    service = EventService()
    return await service.get_closing_soon(limit=limit)


@router.get("/college/{college_id}")
async def get_college_events(
    college_id: UUID,
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
):
    """
    Upcoming events for a specific college, soonest first.
    Used by: Right panel — Your College Events card.
    """
    service = EventService()
    return await service.get_by_college(college_id=college_id, limit=limit, offset=offset)


# ─── List / discover events ──────────────────────────────────────────────────

@router.get("/")
async def list_events(
    pricing: Optional[Literal["free", "paid", "all"]] = Query("all"),
    eligibility: Optional[Literal["all", "college_only"]] = Query(None),
    college_id: Optional[UUID] = Query(None),
    my_college_only: bool = Query(False),
    tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
):
    events = await rec.get_recommended_events(
        user_id=current_user["user_id"],
        limit=limit,
        offset=offset,
        college_only=my_college_only,
        pricing=pricing or "all",
        eligibility_filter=eligibility,
        college_id=college_id,
        tag=tag,
        search=search,
    )
    return {"data": events, "limit": limit, "offset": offset}


@router.get("/my-college")
async def get_my_college_events(
    pricing: Optional[Literal["free", "paid", "all"]] = Query("all"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
):
    events = await rec.get_recommended_events(
        user_id=current_user["user_id"],
        limit=limit,
        offset=offset,
        college_only=True,
        pricing=pricing or "all",
    )
    return {"data": events, "limit": limit, "offset": offset}


# ─── Single event ─────────────────────────────────────────────────────────────

@router.get("/{event_id}")
async def get_event(event_id: UUID, current_user=Depends(get_current_user)):
    service = EventService()
    event = await service.get_by_id(event_id, user_id=current_user["user_id"])
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    await rec.record_signal(
        user_id=current_user["user_id"],
        entity_type="event",
        entity_id=event_id,
        signal_type="view",
    )
    return event


@router.get("/{event_id}/seats")
async def get_event_seats(event_id: UUID, user_id: str = Depends(get_current_user_id)):
    """
    Returns current seat availability for the live progress bar.
    Response: { seats_total, seats_filled, seats_available, is_full }
    """
    service = EventService()
    return await service.get_seat_info(event_id)


# ─── Create / Update ──────────────────────────────────────────────────────────

@router.post("/", status_code=201)
async def create_event(payload: EventCreate, current_user=Depends(get_current_user)):
    service = EventService()
    event = await service.create(creator_id=current_user["user_id"], payload=payload)
    return event


@router.patch("/{event_id}")
async def update_event(
    event_id: UUID,
    payload: EventUpdate,
    current_user=Depends(get_current_user),
):
    service = EventService()
    event = await service.update(event_id=event_id, user_id=current_user["user_id"], payload=payload)
    return event


@router.get("/{event_id}/eligibility")
async def check_eligibility(event_id: UUID, current_user=Depends(get_current_user)):
    service = EventService()
    result = await service.check_eligibility(event_id=event_id, user_id=current_user["user_id"])
    return result


@router.post("/{event_id}/register")
async def register_for_event(event_id: UUID, current_user=Depends(get_current_user)):
    """Shortcut — register current user for this event directly from the event card."""
    from app.modules.registrations.service import RegistrationService
    return await RegistrationService.register(current_user["user_id"], str(event_id))


# ─── EXPLORE PAGE ENDPOINTS ──────────────────────────────────────────────────

@router.get("/explore/featured")
async def get_featured_events_carousel(
    limit: int = Query(10, ge=1, le=50),
):
    """
    Featured/Sponsored events for carousel on Explore page.
    Sorted by promotion priority.
    No auth required for discovery.
    """
    service = EventService()
    return await service.get_featured_events(limit=limit)


@router.get("/explore/categories")
async def get_category_filters():
    """
    All event categories with event counts.
    Used for filter tabs on Explore page.
    """
    service = EventService()
    return await service.get_categories_with_counts()


@router.get("/explore/grid")
async def get_events_grid(
    page: int = Query(1, ge=1),
    limit: int = Query(6, ge=1, le=50),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    """
    Paginated event cards for Explore grid.
    Supports category filter and search.
    """
    service = EventService()
    return await service.get_events_paginated(
        page=page,
        limit=limit,
        category=category,
        search=search,
    )


@router.get("/explore/search")
async def search_events(
    q: str = Query(..., min_length=1),
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    date_from: Optional[str] = Query(None),
    date_to: Optional[str] = Query(None),
    is_paid: Optional[bool] = Query(None),
    is_online: Optional[bool] = Query(None),
):
    """
    Search across events, colleges, and clubs.
    Returns mixed results with type indicator.
    Supports filters: category, city, date range, pricing, online/offline.
    """
    service = EventService()
    return await service.search_events(
        query=q,
        category=category,
        city=city,
        date_from=date_from,
        date_to=date_to,
        is_paid=is_paid,
        is_online=is_online,
    )


@router.get("/{event_id}/registration-status")
async def check_registration_status(
    event_id: UUID,
    current_user=Depends(get_current_user),
):
    """
    Check if current user is already registered for this event.
    """
    from app.modules.registrations.service import RegistrationService
    status = await RegistrationService.get_status(current_user["user_id"], str(event_id))
    return {
        "event_id": str(event_id),
        "user_id": current_user["user_id"],
        "is_registered": status is not None,
        "status": status,
    }
