from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, ForbiddenError, BadRequestError, ConflictError
from app.models.registration import UpdateRegistrationRequest, RegistrationStatus
from app.core.logger import logger


class RegistrationService:

    @staticmethod
    async def register(user_id: str, event_id: str) -> dict:
        # Check event exists and is published
        event = supabase.table("events").select("*").eq("id", event_id).single().execute()
        if not event.data:
            raise NotFoundError("Event not found")
        ev = event.data
        if ev["status"] != "published":
            raise BadRequestError("Event is not open for registration")

        # Check seat limit
        if ev.get("max_seats"):
            count_res = supabase.table("registrations").select("id", count="exact").eq("event_id", event_id).neq("status", "cancelled").execute()
            if count_res.count >= ev["max_seats"]:
                raise BadRequestError("Event is fully booked")

        # Check duplicate
        existing = supabase.table("registrations").select("id, status").eq("event_id", event_id).eq("user_id", user_id).execute()
        if existing.data and existing.data[0]["status"] != "cancelled":
            raise ConflictError("You are already registered for this event")

        # Create registration
        status = "pending" if ev.get("requires_approval") else "approved"
        result = supabase.table("registrations").insert({
            "event_id": event_id,
            "user_id": user_id,
            "status": status
        }).execute()

        # Update registrations count
        supabase.table("events").update({"registrations_count": ev["registrations_count"] + 1}).eq("id", event_id).execute()

        # If free + auto-approved, generate QR immediately
        if status == "approved" and not ev.get("is_paid"):
            from app.modules.qr.service import QRService
            await QRService.generate(user_id, event_id, result.data[0]["id"])

        # Points for registering
        supabase.table("points_log").insert({"user_id": user_id, "action": "event_registered", "points": 10}).execute()

        logger.info("registered", user_id=user_id, event_id=event_id, status=status)
        return {"success": True, "data": result.data[0], "message": f"Registration {status}"}

    @staticmethod
    async def get_my_registrations(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("registrations").select("*, events(title, start_date, venue, poster_url, is_paid, price)").eq("user_id", user_id).order("registered_at", desc=True).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}

    @staticmethod
    async def get_registration(user_id: str, registration_id: str) -> dict:
        result = supabase.table("registrations").select("*, events(*), qr_tickets(*)").eq("id", registration_id).single().execute()
        if not result.data:
            raise NotFoundError("Registration not found")
        if result.data["user_id"] != user_id:
            raise ForbiddenError("Access denied")
        return {"success": True, "data": result.data}

    @staticmethod
    async def update_status(user_id: str, registration_id: str, body: UpdateRegistrationRequest) -> dict:
        reg = supabase.table("registrations").select("*, events(created_by, is_paid)").eq("id", registration_id).single().execute()
        if not reg.data:
            raise NotFoundError("Registration not found")
        if reg.data["events"]["created_by"] != user_id:
            raise ForbiddenError("Only event organizer can update registration status")

        supabase.table("registrations").update({"status": body.status.value}).eq("id", registration_id).execute()

        # If approved + free, generate QR
        if body.status == RegistrationStatus.APPROVED and not reg.data["events"]["is_paid"]:
            from app.modules.qr.service import QRService
            await QRService.generate(reg.data["user_id"], reg.data["event_id"], registration_id)

        # Send notification
        from app.modules.notifications.service import NotificationService
        await NotificationService.send_registration_update(reg.data["user_id"], body.status.value)

        return {"success": True, "message": f"Registration {body.status.value}"}

    @staticmethod
    async def cancel(user_id: str, registration_id: str) -> dict:
        reg = supabase.table("registrations").select("user_id, event_id, status").eq("id", registration_id).single().execute()
        if not reg.data:
            raise NotFoundError("Registration not found")
        if reg.data["user_id"] != user_id:
            raise ForbiddenError("Cannot cancel someone else's registration")
        if reg.data["status"] == "cancelled":
            raise BadRequestError("Already cancelled")
        supabase.table("registrations").update({"status": "cancelled"}).eq("id", registration_id).execute()
        return {"success": True, "message": "Registration cancelled"}

    @staticmethod
    async def get_status(user_id: str, event_id: str) -> str | None:
        """
        Check if user is registered for an event and return their registration status.
        Returns: None if not registered, or status string (pending, approved, cancelled)
        """
        result = (
            supabase.table("registrations")
            .select("status")
            .eq("user_id", user_id)
            .eq("event_id", event_id)
            .execute()
        )
        
        if not result.data:
            return None
        
        # Return the first non-cancelled registration status, or the latest one
        for reg in result.data:
            if reg["status"] != "cancelled":
                return reg["status"]
        
        return result.data[0]["status"] if result.data else None
