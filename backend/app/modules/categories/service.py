from app.core.supabase_client import supabase
from app.core.logger import logger
from datetime import datetime, timezone


class CategoryService:

    @staticmethod
    async def get_all() -> dict:
        """
        Return all categories (from both events and reels) with their counts.
        Counts approved, upcoming events and active reels per category/tag.
        """
        try:
            # Fetch distinct categories with live event counts
            result = supabase.rpc("get_event_categories_with_counts").execute()
            if result.data:
                categories = result.data
            else:
                categories = []
        except Exception:
            categories = []

        # Fallback: pull from events table directly
        if not categories:
            result = (
                supabase.table("events")
                .select("category")
                .eq("status", "approved")
                .gte("end_at", datetime.now(timezone.utc).isoformat())
                .execute()
            )
            rows = result.data or []

            counts: dict[str, int] = {}
            for row in rows:
                cat = row.get("category") or "Other"
                counts[cat] = counts.get(cat, 0) + 1

            categories = [
                {"name": cat, "event_count": count}
                for cat, count in sorted(counts.items(), key=lambda x: -x[1])
            ]

        # Now get reel counts by tag
        reel_result = (
            supabase.table("reels")
            .select("tags")
            .eq("is_active", True)
            .execute()
        )
        reels = reel_result.data or []
        
        reel_counts: dict[str, int] = {}
        for r in reels:
            tags = r.get("tags") or []
            for tag in tags:
                reel_counts[tag] = reel_counts.get(tag, 0) + 1
        
        # Merge event and reel counts
        all_tags: set[str] = set()
        for cat in categories:
            cat_name = cat.get("name") or cat.get("category", "")
            if cat_name:
                all_tags.add(cat_name)
        all_tags.update(reel_counts.keys())
        
        result_data = []
        for tag in sorted(all_tags):
            event_count = next((c.get("event_count", c.get("count", 0)) for c in categories if c.get("name") == tag or c.get("category") == tag), 0)
            result_data.append({
                "id": tag.lower().replace(" ", "-"),
                "name": tag,
                "icon": None,
                "event_count": event_count,
                "reel_count": reel_counts.get(tag, 0),
            })
        
        # Sort by total count
        result_data.sort(key=lambda x: -(x["event_count"] + x["reel_count"]))
        
        return {"success": True, "data": result_data}
