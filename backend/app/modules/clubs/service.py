from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models.club import CreateClubRequest, UpdateClubRequest


class ClubService:

    @staticmethod
    async def create_club(user_id: str, body: CreateClubRequest) -> dict:
        data = body.model_dump()
        data["created_by"] = user_id
        result = supabase.table("clubs").insert(data).execute()
        return {"success": True, "data": result.data[0]}

    @staticmethod
    async def get_club(club_id: str) -> dict:
        result = supabase.table("clubs").select("*, colleges(name, logo_url)").eq("id", club_id).single().execute()
        if not result.data:
            raise NotFoundError("Club not found")
        return {"success": True, "data": result.data}

    @staticmethod
    async def update_club(user_id: str, club_id: str, body: UpdateClubRequest) -> dict:
        club = supabase.table("clubs").select("created_by").eq("id", club_id).single().execute()
        if not club.data:
            raise NotFoundError("Club not found")
        if club.data["created_by"] != user_id:
            raise ForbiddenError("Only the club creator can update it")
        updates = body.model_dump(exclude_none=True)
        result = supabase.table("clubs").update(updates).eq("id", club_id).execute()
        return {"success": True, "data": result.data[0]}

    @staticmethod
    async def get_events(club_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("events").select("*").eq("club_id", club_id).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def follow(user_id: str, club_id: str) -> dict:
        existing = supabase.table("follows").select("id").eq("follower_id", user_id).eq("entity_id", club_id).eq("entity_type", "club").execute()
        if existing.data:
            return {"success": True, "message": "Already following"}
        supabase.table("follows").insert({
            "follower_id": user_id, "entity_id": club_id, "entity_type": "club"
        }).execute()
        return {"success": True, "message": "Following club"}

    @staticmethod
    async def unfollow(user_id: str, club_id: str) -> dict:
        supabase.table("follows").delete().eq("follower_id", user_id).eq("entity_id", club_id).eq("entity_type", "club").execute()
        return {"success": True, "message": "Unfollowed club"}
