from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError


class ModerationService:

    @staticmethod
    async def report(reporter_id: str, body) -> dict:
        supabase.table("reports").insert({
            "reporter_id": reporter_id,
            "entity_id": body.entity_id,
            "entity_type": body.entity_type,
            "reason": body.reason,
            "description": body.description,
            "status": "pending"
        }).execute()
        return {"success": True, "message": "Report submitted. We will review it shortly."}

    @staticmethod
    async def list_reports(status: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("reports").select("*, users!reporter_id(name, email)").eq("status", status).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def resolve_report(report_id: str, action: str) -> dict:
        supabase.table("reports").update({"status": "resolved", "action_taken": action}).eq("id", report_id).execute()
        return {"success": True, "message": "Report resolved"}

    @staticmethod
    async def ban_user(user_id: str) -> dict:
        supabase.table("users").update({"is_banned": True}).eq("id", user_id).execute()
        return {"success": True, "message": f"User {user_id} has been banned"}

    @staticmethod
    async def remove_event(event_id: str) -> dict:
        supabase.table("events").update({"status": "cancelled", "removed_by_admin": True}).eq("id", event_id).execute()
        return {"success": True, "message": "Event removed by admin"}
