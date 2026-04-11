from app.core.supabase_client import supabase
from app.core.logger import logger


class LeaderboardService:

    @staticmethod
    async def get_global_leaderboard(limit: int = 50) -> list:
        try:
            result = supabase.table("user_points") \
                .select("user_id, total_points, users(full_name, avatar_url, college_id)") \
                .order("total_points", desc=True).limit(limit).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"Leaderboard error: {e}")
            return []

    @staticmethod
    async def get_college_leaderboard(college_id: str, limit: int = 50) -> list:
        try:
            result = supabase.table("user_points") \
                .select("user_id, total_points, users!inner(full_name, avatar_url, college_id)") \
                .eq("users.college_id", college_id) \
                .order("total_points", desc=True).limit(limit).execute()
            return result.data or []
        except Exception as e:
            logger.error(f"College leaderboard error: {e}")
            return []

    @staticmethod
    async def get_user_rank(user_id: str) -> dict:
        try:
            user_pts = supabase.table("user_points") \
                .select("total_points").eq("user_id", user_id).single().execute()
            if not user_pts.data:
                return {"rank": None, "total_points": 0}
            pts = user_pts.data["total_points"]
            rank_result = supabase.table("user_points") \
                .select("user_id", count="exact").gt("total_points", pts).execute()
            return {"rank": (rank_result.count or 0) + 1, "total_points": pts}
        except Exception as e:
            logger.error(f"User rank error: {e}")
            return {"rank": None, "total_points": 0}