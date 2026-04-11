from app.core.supabase_client import supabase
from app.modules.notifications.fcm_service import FCMService
from app.core.logger import logger


class NotificationService:

    @staticmethod
    async def send_registration_update(user_id: str, status: str) -> None:
        title = "Registration Update"
        body = f"Your registration has been {status}"
        await NotificationService._notify(user_id, title, body, "registration_update", {"status": status})

    @staticmethod
    async def send_event_reminder(user_id: str, event_title: str, event_id: str) -> None:
        title = "Event Reminder"
        body = f"{event_title} is starting soon!"
        await NotificationService._notify(user_id, title, body, "event_reminder", {"event_id": event_id})

    @staticmethod
    async def send_payment_success(user_id: str, event_title: str) -> None:
        title = "Payment Successful"
        body = f"Your payment for {event_title} was successful. QR ticket ready!"
        await NotificationService._notify(user_id, title, body, "payment_success", {})

    @staticmethod
    async def _notify(user_id: str, title: str, body: str, notif_type: str, data: dict) -> None:
        # Save to DB
        supabase.table("notifications").insert({
            "user_id": user_id,
            "title": title,
            "body": body,
            "type": notif_type,
            "data": data,
            "is_read": False
        }).execute()

        # Push via FCM
        user = supabase.table("users").select("fcm_token").eq("id", user_id).single().execute()
        if user.data and user.data.get("fcm_token"):
            try:
                await FCMService.send(user.data["fcm_token"], title, body, data)
            except Exception as e:
                logger.warning("fcm_push_failed", user_id=user_id, error=str(e))
