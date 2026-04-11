from fastapi import APIRouter, Depends, UploadFile, File, Form
from app.modules.media.service import MediaService
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/media", tags=["Media"])


@router.post("/upload/event-poster")
async def upload_event_poster(
    event_id: str = Form(...),
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id)
):
    return await MediaService.upload_event_poster(user_id, event_id, file)


@router.post("/upload/club-avatar")
async def upload_club_avatar(
    club_id: str = Form(...),
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id)
):
    return await MediaService.upload_club_avatar(user_id, club_id, file)


@router.post("/upload/post-media")
async def upload_post_media(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id)
):
    return await MediaService.upload_post_media(user_id, file)


@router.post("/upload/highlight")
async def upload_highlight_image(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id)
):
    """
    Upload an image for a highlight/story.
    Returns the public URL to pass into POST /highlights.
    """
    return await MediaService.upload_highlight_image(user_id, file)


@router.post("/upload/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user_id)
):
    """Upload a profile avatar image."""
    return await MediaService.upload_avatar_image(user_id, file)
