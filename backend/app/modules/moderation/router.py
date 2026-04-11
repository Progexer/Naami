from fastapi import APIRouter, Depends
from app.modules.moderation.service import ModerationService
from app.middleware.auth import get_current_user_id
from pydantic import BaseModel
from typing import Optional


class ReportRequest(BaseModel):
    entity_id: str
    entity_type: str  # "event", "user", "post"
    reason: str
    description: Optional[str] = None


router = APIRouter(prefix="/moderation", tags=["Moderation"])


@router.post("/report")
async def report(body: ReportRequest, user_id: str = Depends(get_current_user_id)):
    return await ModerationService.report(user_id, body)


# Admin-only routes (add admin check middleware in production)
@router.get("/reports")
async def list_reports(status: str = "pending", page: int = 1, limit: int = 20):
    return await ModerationService.list_reports(status, page, limit)


@router.put("/reports/{report_id}/resolve")
async def resolve_report(report_id: str, action: str):
    return await ModerationService.resolve_report(report_id, action)


@router.put("/users/{user_id}/ban")
async def ban_user(user_id: str):
    return await ModerationService.ban_user(user_id)


@router.put("/events/{event_id}/remove")
async def remove_event(event_id: str):
    return await ModerationService.remove_event(event_id)
