from fastapi import APIRouter, Depends
from app.modules.chat.service import ChatService
from app.models.chat import SendMessageRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.get("/conversations")
async def get_conversations(user_id: str = Depends(get_current_user_id)):
    return await ChatService.get_conversations(user_id)


@router.get("/{other_user_id}/messages")
async def get_messages(other_user_id: str, user_id: str = Depends(get_current_user_id), page: int = 1, limit: int = 50):
    return await ChatService.get_messages(user_id, other_user_id, page, limit)


@router.post("/messages")
async def send_message(body: SendMessageRequest, user_id: str = Depends(get_current_user_id)):
    return await ChatService.send_message(user_id, body)


@router.put("/{other_user_id}/read")
async def mark_read(other_user_id: str, user_id: str = Depends(get_current_user_id)):
    return await ChatService.mark_read(user_id, other_user_id)
