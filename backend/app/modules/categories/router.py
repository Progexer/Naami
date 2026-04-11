from fastapi import APIRouter
from app.modules.categories.service import CategoryService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("/")
async def get_categories():
    """Return all event categories with their upcoming-event counts."""
    return await CategoryService.get_all()
