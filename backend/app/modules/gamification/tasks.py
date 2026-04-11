from app.workers.celery_app import celery_app
import asyncio


@celery_app.task(name="sync_all_user_points")
def sync_all_user_points():
    """Daily task: recalculate points for all users."""
    from app.core.supabase_client import supabase
    from app.modules.gamification.service import GamificationService
    users = supabase.table("users").select("id").execute()
    for user in (users.data or []):
        asyncio.run(GamificationService.sync_points(user["id"]))
