"""
naami/server/app/modules/reels/router.py
"""
from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, Path

from app.middleware.auth import get_current_user, get_current_user_id
from app.models.reel import ReelCreate, ReelResponse, ReelViewPayload, ReelCommentCreate
from app.modules.reels.service import ReelService
from app.modules.feed import recommendation as rec

router = APIRouter(prefix="/reels", tags=["reels"])


@router.get("/")
async def get_reels(
    limit: int = Query(10, ge=1, le=30),
    after_id: Optional[str] = Query(None, description="Cursor: last reel id seen"),
    college_only: bool = Query(False, description="Only reels from my college"),
    current_user=Depends(get_current_user),
):
    """
    Personalised reel feed.
    - Skips already-watched reels
    - Ranked by: follows → tags → watch-complete rate → recency
    college_only=true → only reels from the user's college
    """
    reels = await rec.get_recommended_reels(
        user_id=current_user["id"],
        limit=limit,
        after_id=after_id,
        college_only=college_only,
    )
    return {"data": reels}


@router.post("/", response_model=ReelResponse, status_code=201)
async def create_reel(
    payload: ReelCreate,
    current_user=Depends(get_current_user),
):
    """Upload a new reel."""
    service = ReelService()
    reel = await service.create(creator_id=current_user["id"], payload=payload)
    return reel


@router.post("/{reel_id}/view")
async def record_view(
    reel_id: UUID,
    payload: ReelViewPayload,
    current_user=Depends(get_current_user),
):
    """
    Record that the user watched this reel.
    Increments view count + stores watch_duration for recommendation signals.
    """
    service = ReelService()
    await service.record_view(
        reel_id=reel_id,
        user_id=current_user["id"],
        watch_duration=payload.watch_duration,
    )
    # Record signal for recommendation engine
    signal = "watch_complete" if (payload.watch_duration or 0) > 5 else "view"
    await rec.record_signal(
        user_id=current_user["id"],
        entity_type="reel",
        entity_id=reel_id,
        signal_type=signal,
        metadata={"watch_duration": payload.watch_duration},
    )
    return {"ok": True}


@router.post("/{reel_id}/like")
async def like_reel(
    reel_id: UUID,
    current_user=Depends(get_current_user),
):
    service = ReelService()
    liked = await service.toggle_like(reel_id=reel_id, user_id=current_user["id"])
    if liked:
        await rec.record_signal(
            user_id=current_user["id"],
            entity_type="reel",
            entity_id=reel_id,
            signal_type="like",
        )
    return {"liked": liked}


@router.delete("/{reel_id}", status_code=204)
async def delete_reel(
    reel_id: UUID,
    current_user=Depends(get_current_user),
):
    service = ReelService()
    await service.delete(reel_id=reel_id, user_id=current_user["id"])


# ─── DISCOVER PAGE ENDPOINTS ──────────────────────────────────────────────────

@router.get("/discover/grid")
async def get_discover_reels_grid(
    page: int = Query(1, ge=1),
    limit: int = Query(12, ge=1, le=50),
    category: Optional[str] = Query(None),
    user_id: str = Depends(get_current_user_id),
):
    """
    Paginated reel grid for Discover page.
    Returns 12 reels per page with organizer info.
    Supports category filtering.
    """
    service = ReelService()
    return await service.get_reels_paginated(
        page=page,
        limit=limit,
        category=category,
        user_id=user_id,
    )


@router.get("/discover/categories")
async def get_discover_categories():
    """
    All reel categories (tags) with reel counts.
    Used for filter tabs on Discover page.
    """
    service = ReelService()
    return await service.get_categories_with_counts()


@router.get("/{reel_id}/detail")
async def get_reel_detail(
    reel_id: str = Path(...),
    user_id: Optional[str] = Depends(get_current_user_id),
):
    """
    Get full reel details for viewer popup.
    Includes organizer info, stats, and user interaction state.
    Used by Discover page reel viewer - left panel.
    """
    service = ReelService()
    return await service.get_reel_detail(reel_id, user_id=user_id)


@router.post("/{reel_id}/save")
async def save_reel(
    reel_id: str = Path(...),
    user_id: str = Depends(get_current_user_id),
):
    """
    Save a reel. Can be toggled on/off.
    """
    service = ReelService()
    is_saved = await service.toggle_save(reel_id, user_id)
    return {"is_saved": is_saved}


@router.delete("/{reel_id}/save")
async def unsave_reel(
    reel_id: str = Path(...),
    user_id: str = Depends(get_current_user_id),
):
    """
    Unsave a reel.
    """
    service = ReelService()
    is_saved = await service.toggle_save(reel_id, user_id)
    return {"is_saved": is_saved}


# ─── COMMENTS ENDPOINTS ──────────────────────────────────────────────────────

@router.get("/{reel_id}/comments")
async def get_reel_comments(
    reel_id: str = Path(...),
    user_id: Optional[str] = Depends(get_current_user_id),
):
    """
    Get all comments for a reel, latest first.
    Includes like state for current user.
    """
    service = ReelService()
    return await service.get_comments(reel_id, user_id=user_id)


@router.post("/{reel_id}/comments")
async def post_reel_comment(
    reel_id: str = Path(...),
    payload: ReelCommentCreate = None,
    user_id: str = Depends(get_current_user_id),
):
    """
    Post a new comment on a reel.
    """
    service = ReelService()
    return await service.post_comment(reel_id, user_id, payload.text)


@router.post("/{reel_id}/comments/{comment_id}/like")
async def like_reel_comment(
    reel_id: str = Path(...),
    comment_id: str = Path(...),
    user_id: str = Depends(get_current_user_id),
):
    """
    Like a comment on a reel.
    """
    service = ReelService()
    is_liked = await service.toggle_comment_like(comment_id, user_id)
    return {"is_liked": is_liked}


@router.delete("/{reel_id}/comments/{comment_id}/like")
async def unlike_reel_comment(
    reel_id: str = Path(...),
    comment_id: str = Path(...),
    user_id: str = Depends(get_current_user_id),
):
    """
    Unlike a comment on a reel.
    """
    service = ReelService()
    is_liked = await service.toggle_comment_like(comment_id, user_id)
    return {"is_liked": is_liked}
