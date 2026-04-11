from app.core.supabase_client import supabase
from app.models.chat import SendMessageRequest


class ChatService:

    @staticmethod
    async def get_conversations(user_id: str) -> dict:
        # Get distinct conversation partners with last message
        result = supabase.rpc("get_conversations", {"p_user_id": user_id}).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_messages(user_id: str, other_user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("messages").select("*").or_(
            f"and(sender_id.eq.{user_id},receiver_id.eq.{other_user_id}),and(sender_id.eq.{other_user_id},receiver_id.eq.{user_id})"
        ).order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": list(reversed(result.data))}

    @staticmethod
    async def send_message(user_id: str, body: SendMessageRequest) -> dict:
        result = supabase.table("messages").insert({
            "sender_id": user_id,
            "receiver_id": body.receiver_id,
            "content": body.content,
            "is_read": False
        }).execute()
        # Supabase Realtime will broadcast this automatically to subscribers
        return {"success": True, "data": result.data[0]}

    @staticmethod
    async def mark_read(user_id: str, other_user_id: str) -> dict:
        supabase.table("messages").update({"is_read": True}).eq("sender_id", other_user_id).eq("receiver_id", user_id).eq("is_read", False).execute()
        return {"success": True, "message": "Messages marked as read"}
