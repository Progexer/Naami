from fastapi import APIRouter, Depends, HTTPException
from app.middleware.auth import get_current_user
from app.modules.notifications.service import NotificationService
from app.core.logger import logger

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/")
async def get_notifications(current_user: dict = Depends(get_current_user)):
    try:
        from app.core.supabase_client import supabase
        result = supabase.table("notifications") \
            .select("*") \
            .eq("user_id", current_user["id"]) \
            .order("created_at", desc=True) \
            .limit(50) \
            .execute()
        return {"notifications": result.data}
    except Exception as e:
        logger.error(f"Error fetching notifications: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch notifications")


@router.patch("/{notification_id}/read")
async def mark_as_read(notification_id: str, current_user: dict = Depends(get_current_user)):
    try:
        from app.core.supabase_client import supabase
        supabase.table("notifications") \
            .update({"is_read": True}) \
            .eq("id", notification_id) \
            .eq("user_id", current_user["id"]) \
            .execute()
        return {"message": "Marked as read"}
    except Exception as e:
        logger.error(f"Error marking notification as read: {e}")
        raise HTTPException(status_code=500, detail="Failed to update notification")


@router.patch("/read-all")
async def mark_all_read(current_user: dict = Depends(get_current_user)):
    try:
        from app.core.supabase_client import supabase
        supabase.table("notifications") \
            .update({"is_read": True}) \
            .eq("user_id", current_user["id"]) \
            .execute()
        return {"message": "All notifications marked as read"}
    except Exception as e:
        logger.error(f"Error marking all as read: {e}")
        raise HTTPException(status_code=500, detail="Failed to update notifications")