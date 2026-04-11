from fastapi import APIRouter, Depends, Query, Path
from app.modules.colleges.service import CollegeService
from app.models.college import CreateCollegeRequest, UpdateCollegeRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/colleges", tags=["Colleges"])


@router.get("/")
async def list_colleges(
    search: str = Query(None),
    state: str = Query(None),
    page: int = 1,
    limit: int = 20
):
    return await CollegeService.list_colleges(search, state, page, limit)


@router.get("/{college_id}")
async def get_college(college_id: str):
    return await CollegeService.get_college(college_id)


@router.get("/{college_id}/clubs")
async def get_college_clubs(college_id: str, page: int = 1, limit: int = 20):
    return await CollegeService.get_clubs(college_id, page, limit)


@router.get("/{college_id}/events")
async def get_college_events(college_id: str, page: int = 1, limit: int = 20):
    return await CollegeService.get_events(college_id, page, limit)


@router.get("/{college_id}/nearby")
async def get_nearby_colleges(
    college_id: str = Path(...),
    limit: int = Query(6, ge=1, le=20),
):
    """
    Get colleges near the specified college (same city/state).
    Returns colleges with upcoming event counts.
    Used by Explore page — "Colleges Near You" section.
    """
    return await CollegeService.get_colleges_nearby(college_id, limit=limit)


@router.post("/{college_id}/follow")
async def follow_college(college_id: str, user_id: str = Depends(get_current_user_id)):
    return await CollegeService.follow(user_id, college_id)


@router.delete("/{college_id}/follow")
async def unfollow_college(college_id: str, user_id: str = Depends(get_current_user_id)):
    return await CollegeService.unfollow(user_id, college_id)

