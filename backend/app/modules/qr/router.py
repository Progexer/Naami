from fastapi import APIRouter, Depends
from app.modules.qr.service import QRService
from app.models.qr import ScanQRRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/qr", tags=["QR Tickets"])


@router.get("/ticket/{registration_id}")
async def get_ticket(registration_id: str, user_id: str = Depends(get_current_user_id)):
    return await QRService.get_ticket(user_id, registration_id)


@router.post("/scan")
async def scan_qr(body: ScanQRRequest, user_id: str = Depends(get_current_user_id)):
    return await QRService.scan(user_id, body.token, body.event_id)
