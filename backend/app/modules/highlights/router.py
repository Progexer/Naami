from fastapi import APIRouter, Depends
from app.modules.highlights.service import HighlightService
from app.models.highlight import HighlightCreate
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/highlights", tags=["Highlights"])


@router.get("/feed")
async def get_highlights_feed(user_id: str = Depends(get_current_user_id)):
    """
    Returns highlights from all followed accounts + own highlights.
    Groups by user. Unseen users appear first.
    Each highlight includes a `seen` boolean per the requesting user.
    """
    return await HighlightService.get_feed(user_id)


@router.post("/")
async def post_highlight(body: HighlightCreate, user_id: str = Depends(get_current_user_id)):
    """
    Upload a new highlight (story). Expires after 24 hours.
    The image_url should be a Supabase Storage public URL — upload
    via POST /media/upload/highlight first to get the URL.
    """
    return await HighlightService.create(user_id, body)


@router.patch("/{highlight_id}/seen")
async def mark_highlight_seen(highlight_id: str, user_id: str = Depends(get_current_user_id)):
    """Mark a specific highlight as seen by the current user."""
    return await HighlightService.mark_seen(user_id, highlight_id)
