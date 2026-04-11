from app.core.supabase_client import supabase
from app.core.logger import logger


class EventApprovalService:

    @staticmethod
    async def approve_event(event_id: str, admin_id: str) -> dict:
        try:
            result = supabase.table("events") \
                .update({"status": "approved", "approved_by": admin_id}) \
                .eq("id", event_id).execute()
            return {"message": "Event approved", "event": result.data}
        except Exception as e:
            logger.error(f"Approve event error: {e}")
            return {"message": "Error approving event"}

    @staticmethod
    async def reject_event(event_id: str, admin_id: str, reason: str = "") -> dict:
        try:
            result = supabase.table("events") \
                .update({"status": "rejected", "rejection_reason": reason}) \
                .eq("id", event_id).execute()
            return {"message": "Event rejected", "event": result.data}
        except Exception as e:
            logger.error(f"Reject event error: {e}")
            return {"message": "Error rejecting event"}

    @staticmethod
    async def get_pending_events() -> list:
        try:
            result = supabase.table("events") \
                .select("*, colleges(name), clubs(name)") \
                .eq("status", "pending").order("created_at", desc=True).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"Get pending events error: {e}")
            return []