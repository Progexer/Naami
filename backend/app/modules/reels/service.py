"""
naami/server/app/modules/reels/service.py
"""
from uuid import UUID
from fastapi import HTTPException
from datetime import datetime, timezone

from app.core.supabase_client import get_supabase
from app.models.reel import ReelCreate


class ReelService:
    def __init__(self):
        self.sb = get_supabase()

    async def create(self, creator_id: UUID, payload: ReelCreate) -> dict:
        data = payload.model_dump()
        data["creator_id"] = str(creator_id)
        # Stringify UUID fields
        for key in ("college_id", "club_id", "event_id"):
            if data.get(key):
                data[key] = str(data[key])

        res = self.sb.table("reels").insert(data).execute()
        if not res.data:
            raise HTTPException(status_code=500, detail="Failed to create reel")
        return res.data[0]

    async def record_view(self, reel_id: UUID, user_id: UUID, watch_duration: int | None) -> None:
        # Upsert view (one row per reel+user per session is fine)
        self.sb.table("reel_views").insert(
            {
                "reel_id": str(reel_id),
                "user_id": str(user_id),
                "watch_duration": watch_duration,
            }
        ).execute()
        # Increment views_count atomically via DB function
        self.sb.rpc("increment_reel_views", {"p_reel_id": str(reel_id)}).execute()

    async def toggle_like(self, reel_id: UUID, user_id: UUID) -> bool:
        existing = (
            self.sb.table("reel_likes")
            .select("reel_id")
            .eq("reel_id", str(reel_id))
            .eq("user_id", str(user_id))
            .execute()
            .data
        )
        if existing:
            self.sb.table("reel_likes").delete().eq("reel_id", str(reel_id)).eq("user_id", str(user_id)).execute()
            self.sb.table("reels").update({"likes_count": self.sb.rpc("decrement", {"x": 1})}).eq("id", str(reel_id)).execute()
            return False
        else:
            self.sb.table("reel_likes").insert({"reel_id": str(reel_id), "user_id": str(user_id)}).execute()
            self.sb.table("reels").update({"likes_count": self.sb.rpc("increment", {"x": 1})}).eq("id", str(reel_id)).execute()
            return True

    async def delete(self, reel_id: UUID, user_id: UUID) -> None:
        reel = (
            self.sb.table("reels")
            .select("creator_id")
            .eq("id", str(reel_id))
            .single()
            .execute()
            .data
        )
        if not reel:
            raise HTTPException(status_code=404, detail="Reel not found")
        if str(reel["creator_id"]) != str(user_id):
            raise HTTPException(status_code=403, detail="Not your reel")
        self.sb.table("reels").update({"is_active": False}).eq("id", str(reel_id)).execute()

    # ─── DISCOVER PAGE ENDPOINTS ──────────────────────────────────────

    async def get_reels_paginated(
        self,
        page: int = 1,
        limit: int = 12,
        category: str | None = None,
        user_id: str | None = None,
    ) -> dict:
        """
        Paginated reel grid for Discover page.
        Supports category filter.
        Returns organizer info and event details.
        """
        offset = (page - 1) * limit
        
        query = (
            self.sb.table("reels")
            .select(
                "id, thumbnail_url, duration_secs, caption, tags, "
                "event_id, "
                "users!creator_id(id, name, avatar_url, college_id, colleges!college_id(name))"
            )
            .eq("is_active", True)
            .order("created_at", desc=True)
        )
        
        # Apply category filter
        res = query.execute()
        reels = res.data or []
        
        if category:
            reels = [r for r in reels if category in (r.get("tags") or [])]
        
        total = len(reels)
        reels = reels[offset:offset + limit]
        
        # Format response
        formatted = []
        for r in reels:
            creator = r.get("users") or {}
            college = creator.get("colleges") or {}
            formatted.append({
                "id": r["id"],
                "thumbnail_url": r.get("thumbnail_url"),
                "duration_secs": r.get("duration_secs"),
                "caption": r.get("caption"),
                "tags": r.get("tags") or [],
                
                # Organizer
                "creator_id": creator.get("id"),
                "creator_name": creator.get("name"),
                "creator_avatar": creator.get("avatar_url"),
                "creator_college": college.get("name"),
                
                # Event
                "event_id": r.get("event_id"),
                "event_name": None,  # Will be fetched separately if needed
                
                # Counts
                "views_count": r.get("views_count", 0),
                "likes_count": r.get("likes_count", 0),
                "comments_count": r.get("comments_count", 0),
            })
        
        return {
            "success": True,
            "data": formatted,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit,
            }
        }

    async def get_categories_with_counts(self) -> dict:
        """
        Fetch all categories from reel tags with reel counts.
        """
        res = (
            self.sb.table("reels")
            .select("tags")
            .eq("is_active", True)
            .execute()
        )
        reels = res.data or []
        
        # Aggregate category counts
        category_counts: dict[str, int] = {}
        for r in reels:
            tags = r.get("tags") or []
            for tag in tags:
                category_counts[tag] = category_counts.get(tag, 0) + 1
        
        # Sort by count descending
        categories = [
            {
                "id": cat.lower().replace(" ", "-"),
                "name": cat,
                "icon": None,
                "reel_count": count,
            }
            for cat, count in sorted(category_counts.items(), key=lambda x: -x[1])
        ]
        
        return {"success": True, "data": categories}

    async def get_reel_detail(self, reel_id: str, user_id: str | None = None) -> dict:
        """
        Get full reel details for the viewer popup - left panel.
        Includes organizer info, stats, and user interaction state.
        """
        res = (
            self.sb.table("reels")
            .select(
                "id, thumbnail_url, video_url, duration_secs, caption, created_at, "
                "likes_count, comments_count, views_count, event_id, "
                "users!creator_id(id, name, avatar_url, college_id, colleges!college_id(name))"
            )
            .eq("id", reel_id)
            .eq("is_active", True)
            .single()
            .execute()
        )
        
        if not res.data:
            raise HTTPException(status_code=404, detail="Reel not found")
        
        reel = res.data
        creator = reel.get("users") or {}
        college = creator.get("colleges") or {}
        
        # Check user interactions
        is_liked = False
        is_saved = False
        is_following_creator = False
        
        if user_id:
            like_res = (
                self.sb.table("reel_likes")
                .select("id")
                .eq("reel_id", reel_id)
                .eq("user_id", user_id)
                .execute()
            )
            is_liked = bool(like_res.data)
            
            save_res = (
                self.sb.table("reel_saves")
                .select("id")
                .eq("reel_id", reel_id)
                .eq("user_id", user_id)
                .execute()
            )
            is_saved = bool(save_res.data)
            
            follow_res = (
                self.sb.table("follows")
                .select("id")
                .eq("follower_id", user_id)
                .eq("followee_id", creator.get("id"))
                .eq("followee_type", "user")
                .execute()
            )
            is_following_creator = bool(follow_res.data)
        
        return {
            "success": True,
            "data": {
                "id": reel["id"],
                "thumbnail_url": reel.get("thumbnail_url"),
                "video_url": reel["video_url"],
                "duration_secs": reel.get("duration_secs"),
                "caption": reel.get("caption"),
                "created_at": reel["created_at"],
                
                # Organizer
                "creator_id": creator.get("id"),
                "creator_name": creator.get("name"),
                "creator_avatar": creator.get("avatar_url"),
                "creator_college": college.get("name"),
                
                # Stats
                "views_count": reel.get("views_count", 0),
                "likes_count": reel.get("likes_count", 0),
                "comments_count": reel.get("comments_count", 0),
                
                # User interaction state
                "is_liked": is_liked,
                "is_saved": is_saved,
                "is_following_creator": is_following_creator,
                
                # Linked event ID
                "event_id": reel.get("event_id"),
            }
        }

    async def toggle_save(self, reel_id: str, user_id: str) -> bool:
        """
        Save/unsave a reel. Returns True if now saved, False if now unsaved.
        """
        existing = (
            self.sb.table("reel_saves")
            .select("id")
            .eq("reel_id", reel_id)
            .eq("user_id", user_id)
            .execute()
        )
        
        if existing.data:
            # Unsave
            self.sb.table("reel_saves").delete().eq("reel_id", reel_id).eq("user_id", user_id).execute()
            return False
        else:
            # Save
            self.sb.table("reel_saves").insert({
                "reel_id": reel_id,
                "user_id": user_id,
            }).execute()
            return True

    async def get_comments(self, reel_id: str, user_id: str | None = None) -> dict:
        """
        Get all comments for a reel, latest first.
        Includes user interaction state for each comment.
        """
        res = (
            self.sb.table("reel_comments")
            .select(
                "id, user_id, text, likes_count, created_at, "
                "users!user_id(id, name, avatar_url)"
            )
            .eq("reel_id", reel_id)
            .order("created_at", desc=True)
            .execute()
        )
        
        comments = res.data or []
        
        formatted = []
        for c in comments:
            user = c.get("users") or {}
            
            # Check if current user liked this comment
            is_liked = False
            if user_id:
                like_res = (
                    self.sb.table("reel_comment_likes")
                    .select("id")
                    .eq("comment_id", c["id"])
                    .eq("user_id", user_id)
                    .execute()
                )
                is_liked = bool(like_res.data)
            
            formatted.append({
                "id": c["id"],
                "user_id": user.get("id"),
                "user_name": user.get("name"),
                "user_avatar": user.get("avatar_url"),
                "text": c["text"],
                "likes_count": c.get("likes_count", 0),
                "is_liked_by_current_user": is_liked,
                "created_at": c["created_at"],
            })
        
        return {"success": True, "data": formatted}

    async def post_comment(self, reel_id: str, user_id: str, text: str) -> dict:
        """
        Post a new comment on a reel.
        """
        # Get user info
        user_res = (
            self.sb.table("users")
            .select("name, avatar_url")
            .eq("id", user_id)
            .single()
            .execute()
        )
        user = user_res.data or {}
        
        # Create comment
        comment_res = (
            self.sb.table("reel_comments")
            .insert({
                "reel_id": reel_id,
                "user_id": user_id,
                "text": text,
            })
            .execute()
        )
        
        if not comment_res.data:
            raise HTTPException(status_code=500, detail="Failed to post comment")
        
        comment = comment_res.data[0]
        
        # Update reel comments count
        self.sb.table("reels").update({"comments_count": self.sb.rpc("increment", {"x": 1})}).eq("id", reel_id).execute()
        
        return {
            "success": True,
            "data": {
                "id": comment["id"],
                "user_id": user_id,
                "user_name": user.get("name"),
                "user_avatar": user.get("avatar_url"),
                "text": comment["text"],
                "likes_count": 0,
                "is_liked_by_current_user": False,
                "created_at": comment["created_at"],
            }
        }

    async def toggle_comment_like(self, comment_id: str, user_id: str) -> bool:
        """
        Like/unlike a comment. Returns True if now liked, False if now unliked.
        """
        existing = (
            self.sb.table("reel_comment_likes")
            .select("id")
            .eq("comment_id", comment_id)
            .eq("user_id", user_id)
            .execute()
        )
        
        # Get the reel_id first to update comments table
        comment_res = (
            self.sb.table("reel_comments")
            .select("reel_id")
            .eq("id", comment_id)
            .single()
            .execute()
        )
        
        if not comment_res.data:
            raise HTTPException(status_code=404, detail="Comment not found")
        
        if existing.data:
            # Unlike
            self.sb.table("reel_comment_likes").delete().eq("comment_id", comment_id).eq("user_id", user_id).execute()
            self.sb.table("reel_comments").update({"likes_count": self.sb.rpc("decrement", {"x": 1})}).eq("id", comment_id).execute()
            return False
        else:
            # Like
            self.sb.table("reel_comment_likes").insert({
                "comment_id": comment_id,
                "user_id": user_id,
            }).execute()
            self.sb.table("reel_comments").update({"likes_count": self.sb.rpc("increment", {"x": 1})}).eq("id", comment_id).execute()
            return True
