from fastapi import APIRouter, Depends
from app.modules.gamification.service import GamificationService
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/gamification", tags=["Gamification"])


@router.get("/leaderboard")
async def leaderboard(limit: int = 50):
    return await GamificationService.get_leaderboard(limit)


@router.get("/my-points")
async def my_points(user_id: str = Depends(get_current_user_id)):
    return await GamificationService.get_my_points(user_id)
