from fastapi import APIRouter, Depends
from app.modules.registrations.service import RegistrationService
from app.models.registration import RegisterRequest, UpdateRegistrationRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/registrations", tags=["Registrations"])


@router.post("/")
async def register_for_event(body: RegisterRequest, user_id: str = Depends(get_current_user_id)):
    return await RegistrationService.register(user_id, body.event_id)


@router.get("/my")
async def my_registrations(user_id: str = Depends(get_current_user_id), page: int = 1, limit: int = 20):
    return await RegistrationService.get_my_registrations(user_id, page, limit)


@router.get("/{registration_id}")
async def get_registration(registration_id: str, user_id: str = Depends(get_current_user_id)):
    return await RegistrationService.get_registration(user_id, registration_id)


@router.put("/{registration_id}/status")
async def update_registration_status(
    registration_id: str,
    body: UpdateRegistrationRequest,
    user_id: str = Depends(get_current_user_id)
):
    return await RegistrationService.update_status(user_id, registration_id, body)


@router.delete("/{registration_id}")
async def cancel_registration(registration_id: str, user_id: str = Depends(get_current_user_id)):
    return await RegistrationService.cancel(user_id, registration_id)
