from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "naami",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.modules.notifications.tasks",
        "app.modules.gamification.tasks",
        "app.workers.reminder_tasks",
        "app.workers.email_tasks",
        "app.workers.points_tasks",
    ]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)

# Scheduled tasks
celery_app.conf.beat_schedule = {
    "send-event-reminders-every-hour": {
        "task": "send_event_reminders",
        "schedule": crontab(minute=0),  # every hour
    },
    "sync-all-points-daily": {
        "task": "sync_all_user_points",
        "schedule": crontab(hour=2, minute=0),  # every day at 2am IST
    },
}
