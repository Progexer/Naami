from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, BadRequestError
from app.models.user import UpdateProfileRequest, RateUserRequest
from app.core.logger import logger
from fastapi import UploadFile

ALLOWED_AVATAR_TYPES = {"image/jpeg", "image/png", "image/webp"}


class UserService:

    # ─── Core profile ──────────────────────────────────────────────────────

    @staticmethod
    async def get_profile(user_id: str) -> dict:
        result = supabase.table("users").select(
            "*, colleges!college_id(id, name, city, state, logo_url)"
        ).eq("id", user_id).single().execute()
        if not result.data:
            raise NotFoundError("User not found")
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_profile_enriched(user_id: str) -> dict:
        """
        Full sidebar profile: name, college, course, year, skill tags,
        connections count (mutual follows), and total Naami points.
        """
        # Core profile + college join
        result = supabase.table("users").select(
            "id, email, name, college_id, avatar_url, bio, course, year, phone, secondary_email, points, is_verified, "
            "colleges!college_id(id, name, city, state, logo_url)"
        ).eq("id", user_id).single().execute()
        if not result.data:
            raise NotFoundError("User not found")
        profile = result.data

        # Skill tags from user_skills table
        skills_res = (
            supabase.table("user_skills")
            .select("skill")
            .eq("user_id", user_id)
            .order("created_at", desc=False)
            .execute()
        )
        profile["skill_tags"] = [r["skill"] for r in (skills_res.data or [])]

        # Connections count — people who follow this user AND whom this user follows back
        following_res = (
            supabase.table("user_follows")
            .select("followee_id")
            .eq("follower_id", user_id)
            .execute()
        )
        following_ids = {r["followee_id"] for r in (following_res.data or [])}

        followers_res = (
            supabase.table("user_follows")
            .select("follower_id")
            .eq("followee_id", user_id)
            .execute()
        )
        follower_ids = {r["follower_id"] for r in (followers_res.data or [])}

        mutual = following_ids & follower_ids
        profile["connections_count"] = len(mutual)
        profile["followers_count"] = len(follower_ids)
        profile["following_count"] = len(following_ids)

        # Naami points
        points_res = (
            supabase.table("user_points")
            .select("total_points")
            .eq("user_id", user_id)
            .execute()
        )
        if points_res.data:
            profile["points"] = points_res.data[0]["total_points"]
        # else fall back to profile["points"] already set above

        return {"success": True, "data": profile}

    @staticmethod
    async def update_profile(user_id: str, body: UpdateProfileRequest) -> dict:
        updates = body.model_dump(exclude_none=True)
        if not updates:
            raise BadRequestError("No fields to update")

        if updates.get("college_id"):
            college = supabase.table("colleges").select("id").eq("id", updates["college_id"]).single().execute()
            if not college.data:
                raise BadRequestError("Invalid college_id")

        result = supabase.table("users").update(updates).eq("id", user_id).execute()
        return {"success": True, "data": result.data[0] if result.data else {}}

    @staticmethod
    async def upload_avatar(user_id: str, file: UploadFile) -> dict:
        if file.content_type not in ALLOWED_AVATAR_TYPES:
            raise BadRequestError(f"File type {file.content_type} not allowed")
        content = await file.read()
        path = f"avatars/{user_id}/{file.filename}"
        supabase.storage.from_("avatars").upload(path, content, {
            "content-type": file.content_type, "upsert": "true"
        })
        url = supabase.storage.from_("avatars").get_public_url(path)
        supabase.table("users").update({"avatar_url": url}).eq("id", user_id).execute()
        return {"success": True, "data": {"avatar_url": url}}

    # ─── Suggestions ────────────────────────────────────────────────────────

    @staticmethod
    async def get_suggestions(user_id: str, limit: int = 10) -> dict:
        """
        Returns suggested users to follow.
        Prioritises mutual connections; falls back to same-college peers.
        Each result includes mutual_connection_names and mutual_connections_count.
        """
        # People the current user follows
        following_res = (
            supabase.table("user_follows")
            .select("followee_id")
            .eq("follower_id", user_id)
            .execute()
        )
        following_ids = {r["followee_id"] for r in (following_res.data or [])}
        already_following = list(following_ids) + [user_id]

        # 2nd-degree: people followed by people I follow
        mutual_map: dict[str, list[str]] = {}  # candidate_id -> [mutual_name, ...]
        if following_ids:
            second_res = (
                supabase.table("user_follows")
                .select("follower_id, followee_id")
                .in_("follower_id", list(following_ids))
                .execute()
            )
            for row in (second_res.data or []):
                candidate = row["followee_id"]
                if candidate not in already_following:
                    mutual_map.setdefault(candidate, []).append(row["follower_id"])

        candidate_ids = list(mutual_map.keys())[:limit * 3]

        # Resolve user details
        suggestions = []
        if candidate_ids:
            users_res = (
                supabase.table("users")
                .select("id, name, username, avatar_url, college_id, followers_count, "
                        "colleges!college_id(name)")
                .in_("id", candidate_ids)
                .limit(limit)
                .execute()
            )
            # Fetch mutual user names for display
            all_mutual_ids = list({mid for ids in mutual_map.values() for mid in ids})
            mutual_names_map: dict[str, str] = {}
            if all_mutual_ids:
                names_res = (
                    supabase.table("users")
                    .select("id, name")
                    .in_("id", all_mutual_ids)
                    .execute()
                )
                mutual_names_map = {r["id"]: r["name"] for r in (names_res.data or [])}

            for u in (users_res.data or []):
                mutual_ids_for_user = mutual_map.get(u["id"], [])
                mutual_names = [mutual_names_map[mid] for mid in mutual_ids_for_user if mid in mutual_names_map]
                u["mutual_connections_count"] = len(mutual_ids_for_user)
                u["mutual_connection_names"] = mutual_names[:3]  # show max 3 names in UI
                u["college_name"] = (u.get("colleges") or {}).get("name")
                suggestions.append(u)

        # Backfill with same-college users if not enough mutual candidates
        if len(suggestions) < limit:
            user_res = supabase.table("users").select("college_id").eq("id", user_id).single().execute()
            college_id = (user_res.data or {}).get("college_id")
            if college_id:
                existing_ids = already_following + [s["id"] for s in suggestions]
                extra_res = (
                    supabase.table("users")
                    .select("id, name, username, avatar_url, college_id, followers_count, "
                            "colleges!college_id(name)")
                    .eq("college_id", college_id)
                    .not_.in_("id", existing_ids)
                    .order("followers_count", desc=True)
                    .limit(limit - len(suggestions))
                    .execute()
                )
                for u in (extra_res.data or []):
                    u["mutual_connections_count"] = 0
                    u["mutual_connection_names"] = []
                    u["college_name"] = (u.get("colleges") or {}).get("name")
                    suggestions.append(u)

        return {"success": True, "data": suggestions[:limit]}

    # ─── Follow / Unfollow ──────────────────────────────────────────────────

    @staticmethod
    async def follow(follower_id: str, followee_id: str) -> dict:
        if follower_id == followee_id:
            raise BadRequestError("You cannot follow yourself")

        # Check target user exists
        target = supabase.table("users").select("id").eq("id", followee_id).execute()
        if not target.data:
            raise NotFoundError("User not found")

        # Use user_follows table instead (dedicated user-to-user follows)
        existing = (
            supabase.table("user_follows")
            .select("id")
            .eq("follower_id", follower_id)
            .eq("followee_id", followee_id)
            .execute()
        )
        if existing.data:
            return {"success": True, "message": "Already following", "following": True}

        supabase.table("user_follows").insert({
            "follower_id": follower_id,
            "followee_id": followee_id,
        }).execute()

        logger.info("user_followed", follower=follower_id, followee=followee_id)
        return {"success": True, "message": "Now following", "following": True}

    @staticmethod
    async def unfollow(follower_id: str, followee_id: str) -> dict:
        supabase.table("user_follows").delete().eq(
            "follower_id", follower_id
        ).eq("followee_id", followee_id).execute()
        logger.info("user_unfollowed", follower=follower_id, followee=followee_id)
        return {"success": True, "message": "Unfollowed", "following": False}

    # ─── Events ────────────────────────────────────────────────────────────

    @staticmethod
    async def get_hosted_events(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = (
            supabase.table("events")
            .select("*")
            .eq("creator_id", user_id)
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_attended_events(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = (
            supabase.table("registrations")
            .select("*, events(title, start_at, venue, cover_image_url)")
            .eq("user_id", user_id)
            .eq("attended", True)
            .order("registered_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": result.data}

    @staticmethod
    async def rate_user(rater_id: str, body: RateUserRequest) -> dict:
        if not 1.0 <= body.rating <= 5.0:
            raise BadRequestError("Rating must be between 1.0 and 5.0")
        supabase.table("user_ratings").upsert({
            "rater_id": rater_id,
            "rated_id": body.user_id,
            "event_id": body.event_id,
            "rating": body.rating,
        }).execute()
        # Recalculate average rating
        ratings = supabase.table("user_ratings").select("rating").eq("rated_id", body.user_id).execute()
        if ratings.data:
            avg = sum(r["rating"] for r in ratings.data) / len(ratings.data)
            supabase.table("users").update({"rating": round(avg, 2)}).eq("id", body.user_id).execute()
        return {"success": True, "message": "Rating submitted"}
