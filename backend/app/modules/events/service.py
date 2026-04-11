"""
naami/server/app/modules/events/service.py
"""
from uuid import UUID
from datetime import datetime, timezone, timedelta
from fastapi import HTTPException

from app.core.supabase_client import get_supabase
from app.models.event import EventCreate, EventUpdate


class EventService:
    def __init__(self):
        self.sb = get_supabase()

    # ─── Existing ────────────────────────────────────────────────────────

    async def get_by_id(self, event_id: UUID, user_id: UUID | None = None) -> dict | None:
        res = (
            self.sb.table("events")
            .select(
                "*, "
                "colleges!college_id(id, name, logo_url, city), "
                "clubs!club_id(id, name, avatar_url), "
                "users!creator_id(id, name, avatar_url)"
            )
            .eq("id", str(event_id))
            .single()
            .execute()
        )
        event = res.data
        if not event:
            return None
        if user_id:
            event["can_register"] = await self._is_eligible(user_id, event)
        return event

    async def create(self, creator_id: UUID, payload: EventCreate) -> dict:
        data = payload.model_dump()
        data["creator_id"] = str(creator_id)
        data["status"] = "pending"

        if data.get("eligibility") == "college_only" and not data.get("eligible_college_id"):
            raise HTTPException(status_code=422, detail="eligible_college_id is required when eligibility=college_only")
        if data.get("is_paid") and not data.get("price"):
            raise HTTPException(status_code=422, detail="price is required for paid events")

        for key in ("college_id", "club_id", "eligible_college_id"):
            if data.get(key):
                data[key] = str(data[key])

        res = self.sb.table("events").insert(data).execute()
        if not res.data:
            raise HTTPException(status_code=500, detail="Failed to create event")
        return res.data[0]

    async def update(self, event_id: UUID, user_id: UUID, payload: EventUpdate) -> dict:
        event = await self.get_by_id(event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        if str(event["creator_id"]) != str(user_id):
            raise HTTPException(status_code=403, detail="Not authorised")

        data = {k: v for k, v in payload.model_dump().items() if v is not None}
        if data.get("eligible_college_id"):
            data["eligible_college_id"] = str(data["eligible_college_id"])

        res = self.sb.table("events").update(data).eq("id", str(event_id)).execute()
        return res.data[0] if res.data else event

    async def check_eligibility(self, event_id: UUID, user_id: UUID) -> dict:
        event = await self.get_by_id(event_id)
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        eligible = await self._is_eligible(user_id, event)
        return {
            "event_id": str(event_id),
            "can_register": eligible,
            "eligibility": event.get("eligibility"),
            "is_paid": event.get("is_paid"),
            "price": event.get("price"),
            "currency": event.get("currency", "INR"),
            "reason": None if eligible else "This event is only open to students of a specific college",
        }

    async def _is_eligible(self, user_id: UUID, event: dict) -> bool:
        if event.get("eligibility") != "college_only":
            return True
        eligible_college = str(event.get("eligible_college_id") or "")
        if not eligible_college:
            return True
        user_res = (
            self.sb.table("users")
            .select("college_id")
            .eq("id", str(user_id))
            .single()
            .execute()
        )
        user_college = str((user_res.data or {}).get("college_id") or "")
        return user_college == eligible_college

    # ─── New: home screen endpoints ──────────────────────────────────────

    async def get_trending(self, limit: int = 10) -> dict:
        """
        Nationwide trending events: ranked by registrations in the last 7 days.
        Includes college name, city, cover image, category, and registration count.
        """
        seven_days_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()

        # Count registrations per event in the last 7 days
        reg_res = (
            self.sb.table("registrations")
            .select("event_id")
            .gte("registered_at", seven_days_ago)
            .neq("status", "cancelled")
            .execute()
        )
        regs = reg_res.data or []

        # Tally counts
        counts: dict[str, int] = {}
        for r in regs:
            eid = r["event_id"]
            counts[eid] = counts.get(eid, 0) + 1

        if not counts:
            # Fallback: return most-registered upcoming events
            res = (
                self.sb.table("events")
                .select("*, colleges!college_id(id, name, city, logo_url)")
                .eq("status", "approved")
                .gte("end_at", datetime.now(timezone.utc).isoformat())
                .order("registrations_count", desc=True)
                .limit(limit)
                .execute()
            )
            return {"success": True, "data": res.data or []}

        top_ids = sorted(counts, key=lambda x: -counts[x])[:limit]

        res = (
            self.sb.table("events")
            .select("*, colleges!college_id(id, name, city, logo_url)")
            .in_("id", top_ids)
            .eq("status", "approved")
            .gte("end_at", datetime.now(timezone.utc).isoformat())
            .execute()
        )
        events = res.data or []

        # Attach the 7-day registration count and sort
        for e in events:
            e["recent_registrations"] = counts.get(e["id"], 0)
        events.sort(key=lambda x: -x["recent_registrations"])

        return {"success": True, "data": events}

    async def get_closing_soon(self, limit: int = 10) -> dict:
        """
        Events whose registration_deadline is within the next 7 days.
        Returns events with seats_filled, seats_total, and registration_deadline.
        Sorted by soonest deadline first.
        """
        now = datetime.now(timezone.utc)
        seven_days = (now + timedelta(days=7)).isoformat()
        now_iso = now.isoformat()

        res = (
            self.sb.table("events")
            .select("*, colleges!college_id(id, name, city)")
            .eq("status", "approved")
            .gte("registration_deadline", now_iso)
            .lte("registration_deadline", seven_days)
            .order("registration_deadline", desc=False)
            .limit(limit)
            .execute()
        )
        events = res.data or []

        # Attach live seat info to each event
        for e in events:
            seat_info = await self._get_seats(e["id"])
            e.update(seat_info)

        return {"success": True, "data": events}

    async def get_by_college(self, college_id: UUID, limit: int = 10, offset: int = 0) -> dict:
        """
        Upcoming approved events for a given college, soonest first.
        Used by the right panel's college events mini-calendar card.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        res = (
            self.sb.table("events")
            .select("*, clubs!club_id(id, name, avatar_url)")
            .eq("college_id", str(college_id))
            .eq("status", "approved")
            .gte("start_at", now_iso)
            .order("start_at", desc=False)
            .range(offset, offset + limit - 1)
            .execute()
        )
        return {"success": True, "data": res.data or []}

    async def get_seat_info(self, event_id: UUID) -> dict:
        event = (
            self.sb.table("events")
            .select("max_seats, registrations_count")
            .eq("id", str(event_id))
            .single()
            .execute()
        )
        if not event.data:
            raise HTTPException(status_code=404, detail="Event not found")
        return await self._get_seats(str(event_id), event.data)

    async def _get_seats(self, event_id: str, event_data: dict | None = None) -> dict:
        if event_data is None:
            res = (
                self.sb.table("events")
                .select("max_seats, registrations_count")
                .eq("id", event_id)
                .single()
                .execute()
            )
            event_data = res.data or {}

        seats_total = event_data.get("max_seats")
        seats_filled = event_data.get("registrations_count") or 0

        return {
            "seats_total": seats_total,
            "seats_filled": seats_filled,
            "seats_available": (seats_total - seats_filled) if seats_total else None,
            "is_full": seats_filled >= seats_total if seats_total else False,
        }

    # ─── EXPLORE PAGE ENDPOINTS ──────────────────────────────────────────

    async def get_featured_events(self, limit: int = 10) -> dict:
        """
        Featured/Sponsored events sorted by promotion priority.
        Used by carousel on Explore page.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        res = (
            self.sb.table("events")
            .select(
                "id, title, cover_image_url, tags, start_at, "
                "price, is_paid, "
                "colleges!college_id(name, city), "
                "is_sponsored, promotion_priority"
            )
            .eq("status", "approved")
            .eq("is_sponsored", True)
            .gte("end_at", now_iso)
            .order("promotion_priority", desc=True)
            .order("start_at", desc=False)
            .limit(limit)
            .execute()
        )
        events = res.data or []
        
        # Format response
        formatted = []
        for e in events:
            college = e.get("colleges") or {}
            formatted.append({
                "id": e["id"],
                "title": e["title"],
                "cover_image_url": e.get("cover_image_url"),
                "category": (e.get("tags") or [None])[0],  # First tag is category
                "college_name": college.get("name"),
                "city": college.get("city"),
                "start_at": e["start_at"],
                "prize_pool": e.get("price") if e.get("is_paid") else None,
                "is_sponsored": e.get("is_sponsored", False),
                "promotion_priority": e.get("promotion_priority", 0),
            })
        
        return {"success": True, "data": formatted}

    async def get_categories_with_counts(self) -> dict:
        """
        Fetch all categories with event counts for filter tabs.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        
        # Fetch all approved upcoming events
        res = (
            self.sb.table("events")
            .select("tags")
            .eq("status", "approved")
            .gte("end_at", now_iso)
            .execute()
        )
        events = res.data or []
        
        # Aggregate category counts
        category_counts: dict[str, int] = {}
        for e in events:
            tags = e.get("tags") or []
            for tag in tags:
                category_counts[tag] = category_counts.get(tag, 0) + 1
        
        # Sort by count descending
        categories = [
            {
                "id": cat.lower().replace(" ", "-"),
                "name": cat,
                "icon": None,
                "event_count": count,
            }
            for cat, count in sorted(category_counts.items(), key=lambda x: -x[1])
        ]
        
        return {"success": True, "data": categories}

    async def get_events_paginated(
        self, 
        page: int = 1, 
        limit: int = 6,
        category: str | None = None,
        search: str | None = None,
    ) -> dict:
        """
        Paginated event grid for Explore page.
        Supports category filter and search.
        """
        now_iso = datetime.now(timezone.utc).isoformat()
        offset = (page - 1) * limit
        
        query = (
            self.sb.table("events")
            .select(
                "id, title, cover_image_url, tags, start_at, "
                "price, is_paid, registrations_count, "
                "colleges!college_id(name, city)"
            )
            .eq("status", "approved")
            .gte("end_at", now_iso)
        )
        
        # Apply category filter
        if category:
            # Fetch all and filter client-side (Supabase limitation)
            res = query.execute()
            events = res.data or []
            events = [
                e for e in events 
                if category in (e.get("tags") or [])
            ]
        else:
            res = query.execute()
            events = res.data or []
        
        # Apply search filter
        if search:
            search_lower = search.lower()
            events = [
                e for e in events
                if search_lower in e.get("title", "").lower()
                or search_lower in str(e.get("colleges", {}).get("name", "")).lower()
            ]
        
        # Sort by date
        events.sort(key=lambda x: x.get("start_at") or "")
        
        # Paginate
        total = len(events)
        events = events[offset:offset + limit]
        
        # Format response
        formatted = []
        for e in events:
            college = e.get("colleges") or {}
            formatted.append({
                "id": e["id"],
                "title": e["title"],
                "cover_image_url": e.get("cover_image_url"),
                "category": (e.get("tags") or [None])[0],
                "college_name": college.get("name"),
                "city": college.get("city"),
                "start_at": e["start_at"],
                "price": e.get("price") if e.get("is_paid") else None,
                "is_paid": e.get("is_paid", False),
                "registrations_count": e.get("registrations_count", 0),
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

    async def search_events(
        self,
        query: str,
        category: str | None = None,
        city: str | None = None,
        date_from: str | None = None,
        date_to: str | None = None,
        is_paid: bool | None = None,
        is_online: bool | None = None,
    ) -> dict:
        """
        Search across events, colleges, and clubs.
        Returns mixed results with type indicator.
        """
        results = []
        search_lower = query.lower()
        now_iso = datetime.now(timezone.utc).isoformat()
        
        # Search events
        events_res = (
            self.sb.table("events")
            .select(
                "id, title, cover_image_url, tags, "
                "colleges!college_id(name, city), "
                "is_paid, price"
            )
            .eq("status", "approved")
            .gte("end_at", now_iso)
            .execute()
        )
        events = events_res.data or []
        
        for e in events:
            title = e.get("title", "").lower()
            if search_lower not in title:
                continue
            
            # Apply filters
            if is_paid is not None and e.get("is_paid") != is_paid:
                continue
            if category and category not in (e.get("tags") or []):
                continue
            
            college = e.get("colleges") or {}
            if city and city not in str(college.get("city", "")).lower():
                continue
            
            results.append({
                "id": str(e["id"]),
                "title": e["title"],
                "type": "event",
                "cover_image_url": e.get("cover_image_url"),
                "subtitle": college.get("name"),
            })
        
        # Search colleges
        colleges_res = (
            self.sb.table("colleges")
            .select("id, name, logo_url, city")
            .execute()
        )
        colleges = colleges_res.data or []
        
        for c in colleges:
            name = c.get("name", "").lower()
            if search_lower not in name:
                continue
            if city and city not in str(c.get("city", "")).lower():
                continue
            
            results.append({
                "id": str(c["id"]),
                "title": c["name"],
                "type": "college",
                "cover_image_url": c.get("logo_url"),
                "subtitle": c.get("city"),
            })
        
        # Search clubs
        clubs_res = (
            self.sb.table("clubs")
            .select("id, name, avatar_url, college_id, colleges!college_id(name)")
            .execute()
        )
        clubs = clubs_res.data or []
        
        for club in clubs:
            name = club.get("name", "").lower()
            if search_lower not in name:
                continue
            
            college = club.get("colleges") or {}
            results.append({
                "id": str(club["id"]),
                "title": club["name"],
                "type": "club",
                "cover_image_url": club.get("avatar_url"),
                "subtitle": college.get("name"),
            })
        
        return {"success": True, "data": results}
