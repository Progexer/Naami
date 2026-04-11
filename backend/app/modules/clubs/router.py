from fastapi import APIRouter, Depends
from app.modules.clubs.service import ClubService
from app.models.club import CreateClubRequest, UpdateClubRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/clubs", tags=["Clubs"])


@router.post("/")
async def create_club(body: CreateClubRequest, user_id: str = Depends(get_current_user_id)):
    return await ClubService.create_club(user_id, body)


@router.get("/{club_id}")
async def get_club(club_id: str):
    return await ClubService.get_club(club_id)


@router.put("/{club_id}")
async def update_club(club_id: str, body: UpdateClubRequest, user_id: str = Depends(get_current_user_id)):
    return await ClubService.update_club(user_id, club_id, body)


@router.get("/{club_id}/events")
async def get_club_events(club_id: str, page: int = 1, limit: int = 20):
    return await ClubService.get_events(club_id, page, limit)


@router.post("/{club_id}/follow")
async def follow_club(club_id: str, user_id: str = Depends(get_current_user_id)):
    return await ClubService.follow(user_id, club_id)


@router.delete("/{club_id}/follow")
async def unfollow_club(club_id: str, user_id: str = Depends(get_current_user_id)):
    return await ClubService.unfollow(user_id, club_id)
