from app.workers.celery_app import celery_app


@celery_app.task(name="award_points")
def award_points(user_id: str, action: str, points: int):
    """Award points to a user for a given action."""
    from app.core.supabase_client import supabase
    supabase.table("points_log").insert({
        "user_id": user_id,
        "action": action,
        "points": points
    }).execute()
    # Increment user points
    user = supabase.table("users").select("points").eq("id", user_id).single().execute()
    if user.data:
        supabase.table("users").update({"points": user.data["points"] + points}).eq("id", user_id).execute()
