"""
naami/server/app/modules/feed/router.py
"""
from uuid import UUID
from fastapi import APIRouter, Depends, Query
from typing import Literal, Optional
from pydantic import BaseModel

from app.middleware.auth import get_current_user, get_current_user_id
from app.modules.feed import recommendation as rec
from app.modules.feed.service import FeedService
from app.models.feed import (
    ExtendedFeedPost, PostComment, CreateCommentRequest, 
    CreatePostRequest, HighlightFeed, CreateHighlightRequest
)

router = APIRouter(prefix="/feed", tags=["feed"])


# ─── Main feed (personalised) ────────────────────────────────────────────────

@router.get("/posts")
async def get_feed(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
):
    """
    Personalised main feed — posts from followed clubs, colleges, and users.
    Ordered by latest first with recommendation ranking applied.
    Each post includes: author info, caption, images, event details, like/comment counts.
    """
    posts = await rec.get_recommended_feed(
        user_id=current_user["user_id"],
        limit=limit,
        offset=offset,
        college_only=False,
    )
    return {"success": True, "data": posts, "limit": limit, "offset": offset}


# ─── My College feed ─────────────────────────────────────────────────────────

@router.get("/my-college")
async def get_my_college_feed(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
):
    data = await rec.get_my_college_feed(
        user_id=current_user["user_id"],
        limit=limit,
        offset=offset,
    )
    return data


# ─── Hashtag feed ─────────────────────────────────────────────────────────────

@router.get("/hashtag/{tag}")
async def get_hashtag_feed(
    tag: str,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    user_id: str = Depends(get_current_user_id),
):
    """Posts containing a specific hashtag, latest first."""
    return await FeedService.get_hashtag_feed(tag, limit, offset)


# ─── Account recommendations ─────────────────────────────────────────────────

@router.get("/recommendations/accounts")
async def get_account_recommendations(
    type: Literal["user", "college", "club"] = Query("user"),
    limit: int = Query(10, ge=1, le=30),
    current_user=Depends(get_current_user),
):
    accounts = await rec.get_recommended_accounts(
        user_id=current_user["user_id"],
        entity_type=type,
        limit=limit,
    )
    return {"data": accounts, "type": type}


# ─── Signal recording ────────────────────────────────────────────────────────

@router.post("/signal")
async def record_signal(
    entity_type: str,
    entity_id: UUID,
    signal_type: str,
    current_user=Depends(get_current_user),
):
    await rec.record_signal(
        user_id=current_user["user_id"],
        entity_type=entity_type,
        entity_id=entity_id,
        signal_type=signal_type,
    )
    return {"ok": True}


# ──────────────────────── HOME PAGE ENDPOINTS ──────────────────────────

# ─── Posts (Create, Like, Save, Comments) ────────────────────────────

@router.post("/posts")
async def create_post(
    body: CreatePostRequest,
    current_user=Depends(get_current_user),
):
    """Create a new post with mentions and hashtags."""
    return await FeedService.create_post(current_user["user_id"], body)


@router.get("/posts/{post_id}")
async def get_post(
    post_id: str,
    current_user=Depends(get_current_user),
):
    """Get single post details with author, images, event info."""
    return await FeedService.get_post_detail(post_id, current_user["user_id"])


@router.post("/posts/{post_id}/like")
async def like_post(
    post_id: str,
    current_user=Depends(get_current_user),
):
    """Like a post — toggles like state and updates count."""
    return await FeedService.like_post(post_id, current_user["user_id"])


@router.delete("/posts/{post_id}/like")
async def unlike_post(
    post_id: str,
    current_user=Depends(get_current_user),
):
    """Unlike a post."""
    return await FeedService.unlike_post(post_id, current_user["user_id"])


@router.post("/posts/{post_id}/save")
async def save_post(
    post_id: str,
    current_user=Depends(get_current_user),
):
    """Save a post to collection."""
    return await FeedService.save_post(post_id, current_user["user_id"])


@router.delete("/posts/{post_id}/save")
async def unsave_post(
    post_id: str,
    current_user=Depends(get_current_user),
):
    """Unsave a post."""
    return await FeedService.unsave_post(post_id, current_user["user_id"])


# ─── Comments on Posts ──────────────────────────────────────────────

@router.get("/posts/{post_id}/comments")
async def get_post_comments(
    post_id: str,
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
):
    """Get comments on a post, latest first."""
    return await FeedService.get_comments(
        post_id, limit, offset, current_user["user_id"]
    )


@router.post("/posts/{post_id}/comments")
async def add_comment(
    post_id: str,
    body: CreateCommentRequest,
    current_user=Depends(get_current_user),
):
    """Add comment to post with optional mentions."""
    return await FeedService.add_comment(
        post_id, current_user["user_id"], body
    )


@router.put("/comments/{comment_id}")
async def edit_comment(
    comment_id: str,
    body: CreateCommentRequest,
    current_user=Depends(get_current_user),
):
    """Edit own comment."""
    return await FeedService.edit_comment(
        comment_id, current_user["user_id"], body
    )


@router.delete("/comments/{comment_id}")
async def delete_comment(
    comment_id: str,
    current_user=Depends(get_current_user),
):
    """Delete own comment."""
    return await FeedService.delete_comment(
        comment_id, current_user["user_id"]
    )


# ─── Highlights ────────────────────────────────────────────────────

@router.get("/highlights/feed")
async def get_highlights_feed(
    current_user=Depends(get_current_user),
):
    """Get all highlights from followed accounts, sorted by unseen-first."""
    return await FeedService.get_highlights_feed(current_user["user_id"])


@router.post("/highlights")
async def create_highlight(
    body: CreateHighlightRequest,
    current_user=Depends(get_current_user),
):
    """Upload new highlight — auto-expires after duration hours."""
    return await FeedService.create_highlight(current_user["user_id"], body)


@router.patch("/highlights/{highlight_id}/seen")
async def mark_highlight_seen(
    highlight_id: str,
    current_user=Depends(get_current_user),
):
    """Mark highlight as seen by current user."""
    return await FeedService.mark_highlight_seen(
        highlight_id, current_user["user_id"]
    )


# ─── Single post ─────────────────────────────────────────────────────────────

@router.get("/posts/{post_id}")
async def get_post(post_id: str, user_id: str = Depends(get_current_user_id)):
    """Fetch a single post by ID with full author info, like/save state for current user."""
    return await FeedService.get_post(user_id, post_id)


# ─── Like / Unlike ───────────────────────────────────────────────────────────

@router.post("/posts/{post_id}/like")
async def like_post(post_id: str, user_id: str = Depends(get_current_user_id)):
    """Toggle-like a post. Returns updated like count."""
    return await FeedService.like_post(user_id, post_id)


@router.delete("/posts/{post_id}/like")
async def unlike_post(post_id: str, user_id: str = Depends(get_current_user_id)):
    """Remove a like from a post."""
    return await FeedService.unlike_post(user_id, post_id)


# ─── Save / Unsave ───────────────────────────────────────────────────────────

@router.post("/posts/{post_id}/save")
async def save_post(post_id: str, user_id: str = Depends(get_current_user_id)):
    """Save a post to user's bookmarks."""
    return await FeedService.save_post(user_id, post_id)


@router.delete("/posts/{post_id}/save")
async def unsave_post(post_id: str, user_id: str = Depends(get_current_user_id)):
    """Remove a post from user's bookmarks."""
    return await FeedService.unsave_post(user_id, post_id)


# ─── Comments ────────────────────────────────────────────────────────────────

class CommentBody(BaseModel):
    text: str


@router.get("/posts/{post_id}/comments")
async def get_comments(
    post_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    user_id: str = Depends(get_current_user_id),
):
    """Fetch paginated comments for a post, oldest first."""
    return await FeedService.get_comments(post_id, page, limit)


@router.post("/posts/{post_id}/comments")
async def add_comment(
    post_id: str,
    body: CommentBody,
    user_id: str = Depends(get_current_user_id),
):
    """Add a comment to a post. Updates comment count atomically."""
    return await FeedService.add_comment(user_id, post_id, body.text)
