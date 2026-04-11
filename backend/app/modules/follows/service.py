from app.core.supabase_client import supabase
from app.core.logger import logger


class FollowService:

    @staticmethod
    async def follow_college(user_id: str, college_id: str) -> dict:
        try:
            supabase.table("college_follows").upsert({
                "user_id": user_id, "college_id": college_id
            }).execute()
            return {"message": "Following college"}
        except Exception as e:
            logger.error(f"Follow college error: {e}")
            return {"message": "Already following"}

    @staticmethod
    async def unfollow_college(user_id: str, college_id: str) -> dict:
        try:
            supabase.table("college_follows") \
                .delete().eq("user_id", user_id).eq("college_id", college_id).execute()
            return {"message": "Unfollowed college"}
        except Exception as e:
            logger.error(f"Unfollow college error: {e}")
            return {"message": "Error unfollowing"}

    @staticmethod
    async def follow_club(user_id: str, club_id: str) -> dict:
        try:
            supabase.table("club_follows").upsert({
                "user_id": user_id, "club_id": club_id
            }).execute()
            return {"message": "Following club"}
        except Exception as e:
            logger.error(f"Follow club error: {e}")
            return {"message": "Already following"}

    @staticmethod
    async def unfollow_club(user_id: str, club_id: str) -> dict:
        try:
            supabase.table("club_follows") \
                .delete().eq("user_id", user_id).eq("club_id", club_id).execute()
            return {"message": "Unfollowed club"}
        except Exception as e:
            logger.error(f"Unfollow club error: {e}")
            return {"message": "Error unfollowing"}

    @staticmethod
    async def get_user_follows(user_id: str) -> dict:
        try:
            colleges = supabase.table("college_follows").select("college_id").eq("user_id", user_id).execute()
            clubs = supabase.table("club_follows").select("club_id").eq("user_id", user_id).execute()
            return {
                "college_ids": [r["college_id"] for r in colleges.data],
                "club_ids": [r["club_id"] for r in clubs.data]
            }
        except Exception as e:
            logger.error(f"Get follows error: {e}")
            return {"college_ids": [], "club_ids": []}