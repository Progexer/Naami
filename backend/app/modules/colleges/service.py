from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError
from app.models.college import CreateCollegeRequest, UpdateCollegeRequest
from datetime import datetime, timezone


class CollegeService:

    @staticmethod
    async def list_colleges(search: str, state: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        query = supabase.table("colleges").select("*")
        if search:
            query = query.ilike("name", f"%{search}%")
        if state:
            query = query.eq("state", state)
        result = query.range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_college(college_id: str) -> dict:
        result = supabase.table("colleges").select("*, clubs(count)").eq("id", college_id).single().execute()
        if not result.data:
            raise NotFoundError("College not found")
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_clubs(college_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("clubs").select("*").eq("college_id", college_id).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_events(college_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("events").select("*").eq("college_id", college_id).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def follow(user_id: str, college_id: str) -> dict:
        existing = supabase.table("follows").select("id").eq("follower_id", user_id).eq("entity_id", college_id).eq("entity_type", "college").execute()
        if existing.data:
            return {"success": True, "message": "Already following"}
        supabase.table("follows").insert({
            "follower_id": user_id, "entity_id": college_id, "entity_type": "college"
        }).execute()
        supabase.table("colleges").update({"followers_count": supabase.table("colleges").select("followers_count").eq("id", college_id).single().execute().data["followers_count"] + 1}).eq("id", college_id).execute()
        return {"success": True, "message": "Following college"}

    @staticmethod
    async def unfollow(user_id: str, college_id: str) -> dict:
        supabase.table("follows").delete().eq("follower_id", user_id).eq("entity_id", college_id).eq("entity_type", "college").execute()
        return {"success": True, "message": "Unfollowed college"}

    @staticmethod
    async def get_colleges_nearby(college_id: str, limit: int = 6) -> dict:
        """
        Get colleges in the same city/state as the given college.
        Returns colleges with upcoming event counts.
        Limited to avoid too many results.
        """
        # Get the user's college location
        user_college_res = supabase.table("colleges").select("city, state").eq("id", college_id).single().execute()
        if not user_college_res.data:
            raise NotFoundError("College not found")
        
        user_city = user_college_res.data.get("city")
        user_state = user_college_res.data.get("state")
        
        # Get nearby colleges (same city/state, or just state if city not available)
        if user_city:
            nearby_res = supabase.table("colleges").select("id, name, logo_url, city, state").eq("city", user_city).neq("id", college_id).limit(limit).execute()
        else:
            nearby_res = supabase.table("colleges").select("id, name, logo_url, city, state").eq("state", user_state).neq("id", college_id).limit(limit).execute()
        
        colleges = nearby_res.data or []
        
        # Get upcoming event counts for each college
        now_iso = datetime.now(timezone.utc).isoformat()
        for college in colleges:
            events_res = (
                supabase.table("events")
                .select("count", count="exact")
                .eq("college_id", college["id"])
                .eq("status", "approved")
                .gte("end_at", now_iso)
                .execute()
            )
            college["upcoming_events_count"] = events_res.count or 0
        
        return {
            "success": True,
            "data": colleges,
            "location": {
                "city": user_city,
                "state": user_state,
            }
        }

