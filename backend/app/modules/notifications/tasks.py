from app.workers.celery_app import celery_app
from app.modules.notifications.service import NotificationService
import asyncio


@celery_app.task(name="send_event_reminders")
def send_event_reminders():
    """Celery task: runs hourly — finds events starting in ~1hr and notifies registrants."""
    from app.core.supabase_client import supabase
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)
    one_hour_later = now + timedelta(hours=1)

    events = supabase.table("events").select("id, title").gte("start_date", now.isoformat()).lte("start_date", one_hour_later.isoformat()).execute()

    for event in (events.data or []):
        registrations = supabase.table("registrations").select("user_id").eq("event_id", event["id"]).eq("status", "approved").execute()
        for reg in (registrations.data or []):
            asyncio.run(NotificationService.send_event_reminder(reg["user_id"], event["title"], event["id"]))
