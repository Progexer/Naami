from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, ForbiddenError
from app.models.feed import CreatePostRequest, CreateCommentRequest, CreateHighlightRequest
from app.core.logger import logger
from datetime import datetime, timedelta


class FeedService:

    # ─── Single post ──────────────────────────────────────────────────────

    @staticmethod
    async def get_post(user_id: str, post_id: str) -> dict:
        """Return a single post with author info and current user's like/save state."""
        result = (
            supabase.table("feed_posts")
            .select(
                "*, "
                "users!creator_id(id, name, username, avatar_url, "
                "  colleges!college_id(name)), "
                "clubs!club_id(id, name, avatar_url)"
            )
            .eq("id", post_id)
            .eq("is_active", True)
            .single()
            .execute()
        )
        if not result.data:
            raise NotFoundError("Post not found")

        post = result.data

        # Annotate liked / saved state for the requesting user
        liked = (
            supabase.table("post_likes")
            .select("id")
            .eq("user_id", user_id)
            .eq("post_id", post_id)
            .execute()
        )
        saved = (
            supabase.table("saved_posts")
            .select("id")
            .eq("user_id", user_id)
            .eq("post_id", post_id)
            .execute()
        )
        post["is_liked"] = bool(liked.data)
        post["is_saved"] = bool(saved.data)

        return {"success": True, "data": post}

    # ─── Feed ─────────────────────────────────────────────────────────────

    @staticmethod
    async def get_feed(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        follows = supabase.table("follows").select("followee_id, followee_type").eq("follower_id", user_id).execute()
        entity_ids = [f["followee_id"] for f in (follows.data or [])]

        if not entity_ids:
            return await FeedService.discover(None, page, limit)

        result = (
            supabase.table("feed_posts")
            .select("*, users!creator_id(name, username, avatar_url, colleges!college_id(name)), "
                    "clubs!club_id(id, name, avatar_url)")
            .in_("creator_id", entity_ids)
            .eq("is_active", True)
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": result.data}

    @staticmethod
    async def discover(category: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        query = supabase.table("events").select("*, users!creator_id(name, avatar_url)").eq("status", "approved")
        if category:
            query = query.eq("category", category)
        result = query.order("registrations_count", desc=True).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def create_post(user_id: str, body: CreatePostRequest) -> dict:
        data = body.model_dump()
        data["creator_id"] = user_id
        result = supabase.table("feed_posts").insert(data).execute()
        return {"success": True, "data": result.data[0]}

    @staticmethod
    async def delete_post(user_id: str, post_id: str) -> dict:
        post = supabase.table("feed_posts").select("creator_id").eq("id", post_id).single().execute()
        if not post.data:
            raise NotFoundError("Post not found")
        if post.data["creator_id"] != user_id:
            raise ForbiddenError("Cannot delete someone else's post")
        supabase.table("feed_posts").update({"is_active": False}).eq("id", post_id).execute()
        return {"success": True, "message": "Post deleted"}

    # ─── Like / Unlike ────────────────────────────────────────────────────

    @staticmethod
    async def like_post(post_id: str, user_id: str) -> dict:
        """Like a post — toggle like state."""
        # Check if already liked
        existing = supabase.table("post_likes").select("id").eq("user_id", user_id).eq("post_id", post_id).execute()
        
        if existing.data:
            # Already liked, so unlike
            supabase.table("post_likes").delete().eq("user_id", user_id).eq("post_id", post_id).execute()
            return {"success": True, "liked": False}
        
        # Insert like
        supabase.table("post_likes").insert({
            "user_id": user_id,
            "post_id": post_id
        }).execute()
        
        # Update likes_count on post
        post = supabase.table("feed_posts").select("likes_count").eq("id", post_id).single().execute()
        new_count = (post.data.get("likes_count", 0) or 0) + 1
        supabase.table("feed_posts").update({"likes_count": new_count}).eq("id", post_id).execute()
        
        return {"success": True, "liked": True}

    @staticmethod
    async def unlike_post(post_id: str, user_id: str) -> dict:
        """Unlike a post."""
        supabase.table("post_likes").delete().eq("user_id", user_id).eq("post_id", post_id).execute()
        
        # Decrement likes_count
        post = supabase.table("feed_posts").select("likes_count").eq("id", post_id).single().execute()
        new_count = max(0, (post.data.get("likes_count", 0) or 0) - 1)
        supabase.table("feed_posts").update({"likes_count": new_count}).eq("id", post_id).execute()
        
        return {"success": True, "liked": False}

    # ─── Save / Unsave ────────────────────────────────────────────────────

    @staticmethod
    async def save_post(post_id: str, user_id: str) -> dict:
        """Save a post to collection."""
        existing = supabase.table("saved_posts").select("id").eq("user_id", user_id).eq("post_id", post_id).execute()
        
        if existing.data:
            return {"success": True, "saved": True, "message": "Already saved"}
        
        supabase.table("saved_posts").insert({
            "user_id": user_id,
            "post_id": post_id
        }).execute()
        
        return {"success": True, "saved": True}

    @staticmethod
    async def unsave_post(post_id: str, user_id: str) -> dict:
        """Unsave a post."""
        supabase.table("saved_posts").delete().eq("user_id", user_id).eq("post_id", post_id).execute()
        return {"success": True, "saved": False}

    # ─── Get Post Detail ──────────────────────────────────────────────────

    @staticmethod
    async def get_post_detail(post_id: str, user_id: str) -> dict:
        """Fetch full post with author, images, event, mentions, hashtags."""
        result = supabase.table("feed_posts").select(
            "*, users!creator_id(id, name, username, avatar_url, colleges!college_id(name)), "
            "events!event_id(id, title, location, category, registrations_count)"
        ).eq("id", post_id).single().execute()
        
        if not result.data:
            raise NotFoundError("Post not found")
        
        post = result.data
        
        # Get user's like/save state
        liked = supabase.table("post_likes").select("id").eq("user_id", user_id).eq("post_id", post_id).execute()
        saved = supabase.table("saved_posts").select("id").eq("user_id", user_id).eq("post_id", post_id).execute()
        
        post["is_liked"] = bool(liked.data)
        post["is_saved"] = bool(saved.data)
        
        return {"success": True, "data": post}

    # ─── Comments ─────────────────────────────────────────────────────────

    @staticmethod
    async def get_comments(post_id: str, limit: int, offset: int, user_id: str) -> dict:
        """Fetch comments on a post, latest first."""
        result = supabase.table("post_comments").select(
            "*, users!user_id(id, name, username, avatar_url)"
        ).eq("post_id", post_id).order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        
        comments = result.data or []
        
        # Check which comments are liked by current user
        for comment in comments:
            liked = supabase.table("comment_likes").select("id").eq("user_id", user_id).eq("comment_id", comment["id"]).execute()
            comment["is_liked"] = bool(liked.data)
        
        return {"success": True, "data": comments, "limit": limit, "offset": offset}

    @staticmethod
    async def add_comment(post_id: str, user_id: str, body: CreateCommentRequest) -> dict:
        """Add comment to post."""
        user = supabase.table("users").select("name, username, avatar_url").eq("id", user_id).single().execute()
        
        result = supabase.table("post_comments").insert({
            "post_id": post_id,
            "user_id": user_id,
            "text": body.text,
            "mentions": body.mentions,
        }).execute()
        
        # Update comments_count on post
        post = supabase.table("feed_posts").select("comments_count").eq("id", post_id).single().execute()
        new_count = (post.data.get("comments_count", 0) or 0) + 1
        supabase.table("feed_posts").update({"comments_count": new_count}).eq("id", post_id).execute()
        
        comment = result.data[0]
        comment["user"] = user.data
        comment["is_liked"] = False
        
        return {"success": True, "data": comment}

    @staticmethod
    async def edit_comment(comment_id: str, user_id: str, body: CreateCommentRequest) -> dict:
        """Edit own comment."""
        comment = supabase.table("post_comments").select("user_id").eq("id", comment_id).single().execute()
        
        if not comment.data or comment.data["user_id"] != user_id:
            raise ForbiddenError("Can only edit own comments")
        
        result = supabase.table("post_comments").update({
            "text": body.text,
            "mentions": body.mentions,
        }).eq("id", comment_id).execute()
        
        return {"success": True, "data": result.data[0] if result.data else {}}

    @staticmethod
    async def delete_comment(comment_id: str, user_id: str) -> dict:
        """Delete own comment."""
        comment = supabase.table("post_comments").select("user_id, post_id").eq("id", comment_id).single().execute()
        
        if not comment.data or comment.data["user_id"] != user_id:
            raise ForbiddenError("Can only delete own comments")
        
        supabase.table("post_comments").delete().eq("id", comment_id).execute()
        
        # Decrement comments_count
        post_id = comment.data["post_id"]
        post = supabase.table("feed_posts").select("comments_count").eq("id", post_id).single().execute()
        new_count = max(0, (post.data.get("comments_count", 0) or 0) - 1)
        supabase.table("feed_posts").update({"comments_count": new_count}).eq("id", post_id).execute()
        
        return {"success": True, "message": "Comment deleted"}

    # ─── Highlights ───────────────────────────────────────────────────────

    @staticmethod
    async def get_highlights_feed(user_id: str) -> dict:
        """Get all highlights from followed users, unseen first."""
        # Get followed users
        follows = supabase.table("follows").select("followee_id").eq("follower_id", user_id).execute()
        followed_ids = [f["followee_id"] for f in (follows.data or [])]

        query = supabase.table("highlights").select(
            "*, users!user_id(id, name, username, avatar_url)"
        )

        if followed_ids:
            followed_ids.append(user_id)  # Include own highlights
            query = query.in_("user_id", followed_ids)

        # Get active highlights
        result = query.eq("is_active", True).order("created_at", desc=True).execute()
        
        highlights = result.data or []
        
        # Check view status per user
        for hl in highlights:
            viewed = supabase.table("highlight_views").select("id").eq("viewer_id", user_id).eq("highlight_id", hl["id"]).execute()
            hl["is_seen"] = bool(viewed.data)
        
        # Group by user
        by_user = {}
        for hl in highlights:
            user_id_key = hl["user_id"]
            if user_id_key not in by_user:
                by_user[user_id_key] = {
                    "user": hl["users"][0] if hl.get("users") else {"id": user_id_key},
                    "stories": []
                }
            by_user[user_id_key]["stories"].append(hl)
        
        # Sort unseen first
        result_list = sorted(by_user.values(), key=lambda x: any(s["is_seen"] for s in x["stories"]))
        
        return {"success": True, "data": result_list}

    @staticmethod
    async def create_highlight(user_id: str, body: CreateHighlightRequest) -> dict:
        """Create new highlight with auto-expiry."""
        expires_at = datetime.now(datetime.UTC) + timedelta(hours=body.duration)
        
        result = supabase.table("highlights").insert({
            "user_id": user_id,
            "image_url": body.image_url,
            "caption": body.caption,
            "duration": body.duration,
            "expires_at": expires_at.isoformat(),
            "is_active": True,
        }).execute()
        
        return {"success": True, "data": result.data[0] if result.data else {}}

    @staticmethod
    async def mark_highlight_seen(highlight_id: str, user_id: str) -> dict:
        """Mark highlight as seen by user."""
        existing = supabase.table("highlight_views").select("id").eq("viewer_id", user_id).eq("highlight_id", highlight_id).execute()
        
        if not existing.data:
            supabase.table("highlight_views").insert({
                "viewer_id": user_id,
                "highlight_id": highlight_id,
            }).execute()
        
        return {"success": True, "message": "Marked as seen"}

    # ─── Like / Unlike ────────────────────────────────────────────────────

    @staticmethod
    async def like_post(user_id: str, post_id: str) -> dict:
        existing = (
            supabase.table("post_likes")
            .select("id")
            .eq("user_id", user_id)
            .eq("post_id", post_id)
            .execute()
        )
        if existing.data:
            return {"success": True, "message": "Already liked", "liked": True}

        supabase.table("post_likes").insert({"user_id": user_id, "post_id": post_id}).execute()

        # Increment likes_count
        post = supabase.table("feed_posts").select("likes_count").eq("id", post_id).single().execute()
        if post.data:
            supabase.table("feed_posts").update(
                {"likes_count": (post.data["likes_count"] or 0) + 1}
            ).eq("id", post_id).execute()

        return {"success": True, "message": "Post liked", "liked": True,
                "likes_count": (post.data["likes_count"] or 0) + 1 if post.data else None}

    @staticmethod
    async def unlike_post(user_id: str, post_id: str) -> dict:
        supabase.table("post_likes").delete().eq("user_id", user_id).eq("post_id", post_id).execute()

        post = supabase.table("feed_posts").select("likes_count").eq("id", post_id).single().execute()
        if post.data and (post.data["likes_count"] or 0) > 0:
            supabase.table("feed_posts").update(
                {"likes_count": post.data["likes_count"] - 1}
            ).eq("id", post_id).execute()

        return {"success": True, "message": "Post unliked", "liked": False,
                "likes_count": max((post.data["likes_count"] or 1) - 1, 0) if post.data else None}

    # ─── Save / Unsave ────────────────────────────────────────────────────

    @staticmethod
    async def save_post(user_id: str, post_id: str) -> dict:
        existing = (
            supabase.table("saved_posts")
            .select("id")
            .eq("user_id", user_id)
            .eq("post_id", post_id)
            .execute()
        )
        if existing.data:
            return {"success": True, "message": "Already saved", "saved": True}
        supabase.table("saved_posts").insert({"user_id": user_id, "post_id": post_id}).execute()
        return {"success": True, "message": "Post saved", "saved": True}

    @staticmethod
    async def unsave_post(user_id: str, post_id: str) -> dict:
        supabase.table("saved_posts").delete().eq("user_id", user_id).eq("post_id", post_id).execute()
        return {"success": True, "message": "Post unsaved", "saved": False}

    @staticmethod
    async def get_saved(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = (
            supabase.table("saved_posts")
            .select("*, feed_posts(*, users!creator_id(name, avatar_url, username))")
            .eq("user_id", user_id)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": result.data}

    # ─── Comments ─────────────────────────────────────────────────────────

    @staticmethod
    async def get_comments(post_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = (
            supabase.table("post_comments")
            .select("*, users!user_id(id, name, username, avatar_url)")
            .eq("post_id", post_id)
            .order("created_at", desc=False)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": result.data}

    @staticmethod
    async def add_comment(user_id: str, post_id: str, text: str) -> dict:
        if not text or not text.strip():
            from app.core.exceptions import BadRequestError
            raise BadRequestError("Comment cannot be empty")

        result = supabase.table("post_comments").insert({
            "post_id": post_id,
            "user_id": user_id,
            "text": text.strip(),
        }).execute()

        # Increment comments_count
        post = supabase.table("feed_posts").select("comments_count").eq("id", post_id).single().execute()
        if post.data:
            supabase.table("feed_posts").update(
                {"comments_count": (post.data["comments_count"] or 0) + 1}
            ).eq("id", post_id).execute()

        # Fetch with author info for immediate UI render
        comment_id = result.data[0]["id"]
        full = (
            supabase.table("post_comments")
            .select("*, users!user_id(id, name, username, avatar_url)")
            .eq("id", comment_id)
            .single()
            .execute()
        )
        logger.info("comment_added", user_id=user_id, post_id=post_id)
        return {"success": True, "data": full.data}

    # ─── Hashtag feed ─────────────────────────────────────────────────────

    @staticmethod
    async def get_hashtag_feed(tag: str, limit: int, offset: int) -> dict:
        """Return posts containing the given hashtag, latest first."""
        # hashtags stored as array column on feed_posts
        result = (
            supabase.table("feed_posts")
            .select("*, users!creator_id(id, name, username, avatar_url, "
                    "colleges!college_id(name))")
            .contains("hashtags", [tag.lstrip("#").lower()])
            .eq("is_active", True)
            .order("created_at", desc=True)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": result.data, "hashtag": tag}
