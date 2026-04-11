from fastapi import APIRouter, Depends, UploadFile, File
from app.modules.users.service import UserService
from app.models.user import UpdateProfileRequest, RateUserRequest, UserSkillProfile, UserSuggestion, FollowRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/users", tags=["Users"])


# ─── Current user ─────────────────────────────────────────────────────────────

@router.get("/me")
async def get_my_profile(user_id: str = Depends(get_current_user_id)):
    """
    Full profile for the sidebar card.
    Returns: name, college_name, course, year, skill_tags,
             connections_count, points, avatar_url.
    """
    return await UserService.get_profile_enriched(user_id)


@router.put("/me")
async def update_my_profile(body: UpdateProfileRequest, user_id: str = Depends(get_current_user_id)):
    return await UserService.update_profile(user_id, body)


@router.post("/me/avatar")
async def upload_avatar(file: UploadFile = File(...), user_id: str = Depends(get_current_user_id)):
    return await UserService.upload_avatar(user_id, file)


# ─── Suggestions ──────────────────────────────────────────────────────────────

@router.get("/suggestions")
async def get_suggestions(limit: int = 10, user_id: str = Depends(get_current_user_id)):
    """
    Suggested accounts to follow.
    Returns users with mutual_connections_count and mutual_connection_names.
    """
    return await UserService.get_suggestions(user_id, limit)


# ─── Follow / Unfollow ────────────────────────────────────────────────────────

@router.post("/follow/{target_id}")
async def follow_user(target_id: str, user_id: str = Depends(get_current_user_id)):
    """Follow a user. Idempotent — safe to call if already following."""
    return await UserService.follow(user_id, target_id)


@router.delete("/follow/{target_id}")
async def unfollow_user(target_id: str, user_id: str = Depends(get_current_user_id)):
    """Unfollow a user."""
    return await UserService.unfollow(user_id, target_id)


# ─── Public profile ───────────────────────────────────────────────────────────

@router.get("/{target_user_id}")
async def get_user_profile(target_user_id: str):
    return await UserService.get_profile(target_user_id)


@router.post("/rate")
async def rate_user(body: RateUserRequest, user_id: str = Depends(get_current_user_id)):
    return await UserService.rate_user(user_id, body)


@router.get("/{target_user_id}/events/hosted")
async def get_hosted_events(target_user_id: str, page: int = 1, limit: int = 20):
    return await UserService.get_hosted_events(target_user_id, page, limit)


@router.get("/{target_user_id}/events/attended")
async def get_attended_events(target_user_id: str, page: int = 1, limit: int = 20):
    return await UserService.get_attended_events(target_user_id, page, limit)
