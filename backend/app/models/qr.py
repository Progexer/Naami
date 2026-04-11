from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class QRTicket(BaseModel):
    id: str
    registration_id: str
    user_id: str
    event_id: str
    qr_code: str  # base64 encoded QR image
    token: str    # unique scannable token
    is_used: bool = False
    scanned_at: Optional[datetime] = None
    created_at: Optional[datetime] = None


class ScanQRRequest(BaseModel):
    token: str
    event_id: str
