from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    limit: int
    has_next: bool


class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None


class TimestampMixin(BaseModel):
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
