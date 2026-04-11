from datetime import datetime, timezone, timedelta
from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models.highlight import HighlightCreate
from app.core.logger import logger

# Highlights expire after 24 hours (Instagram-style)
HIGHLIGHT_TTL_HOURS = 24


class HighlightService:

    @staticmethod
    async def get_feed(user_id: str) -> dict:
        """
        Return all highlights from accounts the user follows.
        - Ordered so that users with unseen highlights come first.
        - Within each user, highlights are ordered chronologically.
        - Only returns non-expired highlights (within last 24 h).
        """
        # Get IDs of followed users
        follows = (
            supabase.table("follows")
            .select("followee_id")
            .eq("follower_id", user_id)
            .eq("followee_type", "user")
            .execute()
        )
        followed_ids = [f["followee_id"] for f in (follows.data or [])]

        # Always include the current user's own highlights at the front
        all_ids = [user_id] + [fid for fid in followed_ids if fid != user_id]

        if not all_ids:
            return {"success": True, "data": []}

        cutoff = (datetime.now(timezone.utc) - timedelta(hours=HIGHLIGHT_TTL_HOURS)).isoformat()

        # Fetch highlights with author info
        result = (
            supabase.table("highlights")
            .select("*, users!user_id(id, name, avatar_url, college_id, colleges!college_id(name))")
            .in_("user_id", all_ids)
            .gte("created_at", cutoff)
            .eq("is_active", True)
            .order("created_at", desc=False)
            .execute()
        )
        highlights = result.data or []

        # Fetch which highlights the current user has already seen
        seen_result = (
            supabase.table("highlight_views")
            .select("highlight_id")
            .eq("viewer_id", user_id)
            .execute()
        )
        seen_ids = {r["highlight_id"] for r in (seen_result.data or [])}

        # Group highlights by user, annotate seen status
        grouped: dict[str, dict] = {}
        for h in highlights:
            uid = h["user_id"]
            user_info = h.get("users") or {}
            college_info = user_info.get("colleges") or {}

            h["seen"] = h["id"] in seen_ids
            h["user_name"] = user_info.get("name")
            h["user_avatar"] = user_info.get("avatar_url")
            h["user_college"] = college_info.get("name")

            if uid not in grouped:
                grouped[uid] = {
                    "user_id": uid,
                    "user_name": user_info.get("name"),
                    "user_avatar": user_info.get("avatar_url"),
                    "user_college": college_info.get("name"),
                    "has_unseen": False,
                    "highlights": [],
                }
            grouped[uid]["highlights"].append(h)
            if not h["seen"]:
                grouped[uid]["has_unseen"] = True

        # Sort: current user first, then unseen-first, then seen
        user_groups = list(grouped.values())
        user_groups.sort(key=lambda g: (
            0 if g["user_id"] == user_id else 1,   # own highlights first
            0 if g["has_unseen"] else 1,            # unseen next
        ))

        return {"success": True, "data": user_groups}

    @staticmethod
    async def create(user_id: str, body: HighlightCreate) -> dict:
        expires_at = (datetime.now(timezone.utc) + timedelta(hours=HIGHLIGHT_TTL_HOURS)).isoformat()
        result = supabase.table("highlights").insert({
            "user_id": user_id,
            "image_url": body.image_url,
            "caption": body.caption,
            "duration": body.duration,
            "expires_at": expires_at,
            "is_active": True,
        }).execute()
        logger.info("highlight_created", user_id=user_id)
        return {"success": True, "data": result.data[0]}

    @staticmethod
    async def mark_seen(user_id: str, highlight_id: str) -> dict:
        # Verify the highlight exists
        hl = supabase.table("highlights").select("id").eq("id", highlight_id).execute()
        if not hl.data:
            raise NotFoundError("Highlight not found")

        # Upsert view record (idempotent)
        existing = (
            supabase.table("highlight_views")
            .select("id")
            .eq("viewer_id", user_id)
            .eq("highlight_id", highlight_id)
            .execute()
        )
        if not existing.data:
            supabase.table("highlight_views").insert({
                "viewer_id": user_id,
                "highlight_id": highlight_id,
            }).execute()

        return {"success": True, "message": "Marked as seen"}
