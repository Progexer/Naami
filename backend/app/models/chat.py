from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class Message(BaseModel):
    id: str
    sender_id: str
    receiver_id: str
    content: str
    is_read: bool = False
    created_at: Optional[datetime] = None


class SendMessageRequest(BaseModel):
    receiver_id: str
    content: str


class Conversation(BaseModel):
    user_id: str
    name: str
    avatar_url: Optional[str] = None
    last_message: Optional[str] = None
    last_message_at: Optional[datetime] = None
    unread_count: int = 0
