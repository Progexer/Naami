from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class RegistrationStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class Registration(BaseModel):
    id: str
    event_id: str
    user_id: str
    status: RegistrationStatus = RegistrationStatus.PENDING
    payment_id: Optional[str] = None
    qr_ticket_id: Optional[str] = None
    attended: bool = False
    registered_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class RegisterRequest(BaseModel):
    event_id: str


class UpdateRegistrationRequest(BaseModel):
    status: RegistrationStatus
    rejection_reason: Optional[str] = None
