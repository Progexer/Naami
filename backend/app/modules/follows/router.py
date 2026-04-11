from fastapi import APIRouter, Depends
from app.middleware.auth import get_current_user
from app.modules.follows.service import FollowService

router = APIRouter(prefix="/follows", tags=["Follows"])


@router.post("/college/{college_id}")
async def follow_college(college_id: str, current_user: dict = Depends(get_current_user)):
    return await FollowService.follow_college(current_user["id"], college_id)


@router.delete("/college/{college_id}")
async def unfollow_college(college_id: str, current_user: dict = Depends(get_current_user)):
    return await FollowService.unfollow_college(current_user["id"], college_id)


@router.post("/club/{club_id}")
async def follow_club(club_id: str, current_user: dict = Depends(get_current_user)):
    return await FollowService.follow_club(current_user["id"], club_id)


@router.delete("/club/{club_id}")
async def unfollow_club(club_id: str, current_user: dict = Depends(get_current_user)):
    return await FollowService.unfollow_club(current_user["id"], club_id)


@router.get("/")
async def get_my_follows(current_user: dict = Depends(get_current_user)):
    return await FollowService.get_user_follows(current_user["id"])