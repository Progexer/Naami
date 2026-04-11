from app.core.supabase_client import supabase


class GamificationService:

    @staticmethod
    async def get_leaderboard(limit: int = 50) -> dict:
        result = supabase.table("users").select("id, name, username, avatar_url, points, events_hosted, events_attended, rating").order("points", desc=True).limit(limit).execute()
        leaderboard = [{"rank": i + 1, **user} for i, user in enumerate(result.data)]
        return {"success": True, "data": leaderboard}

    @staticmethod
    async def get_my_points(user_id: str) -> dict:
        user = supabase.table("users").select("points").eq("id", user_id).single().execute()
        log = supabase.table("points_log").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(20).execute()
        return {
            "success": True,
            "data": {
                "total_points": user.data["points"] if user.data else 0,
                "history": log.data
            }
        }

    @staticmethod
    async def sync_points(user_id: str) -> None:
        """Recalculate and sync total points for a user from points_log."""
        log = supabase.table("points_log").select("points").eq("user_id", user_id).execute()
        total = sum(row["points"] for row in (log.data or []))
        supabase.table("users").update({"points": total}).eq("id", user_id).execute()
