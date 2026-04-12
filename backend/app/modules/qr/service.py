import qrcode
import io
import uuid
from datetime import datetime, timezone
from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, ForbiddenError, BadRequestError
from app.core.logger import logger


class QRService:

    @staticmethod
    def _parse_timestamp(raw: str | None) -> datetime | None:
        if not raw:
            return None
        try:
            parsed = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
        except ValueError:
            return None
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone.utc)
        return parsed

    @staticmethod
    async def generate(user_id: str, event_id: str, registration_id: str) -> dict:
        # Idempotent behavior: if ticket already exists for this registration,
        # return it instead of creating duplicates.
        existing_for_registration = (
            supabase.table("qr_tickets")
            .select("*")
            .eq("registration_id", registration_id)
            .limit(1)
            .execute()
        )
        if existing_for_registration.data:
            ticket = existing_for_registration.data[0]
            supabase.table("registrations").update({"qr_ticket_id": ticket["id"]}).eq("id", registration_id).execute()
            return {
                "success": True,
                "data": {
                    "qr_url": ticket.get("qr_url"),
                    "token": str(ticket.get("token")),
                    "entry_state": ticket.get("entry_state", "out"),
                },
            }

        # Enforce one QR per user per event at service layer.
        existing_for_user_event = (
            supabase.table("qr_tickets")
            .select("*")
            .eq("user_id", user_id)
            .eq("event_id", event_id)
            .limit(1)
            .execute()
        )
        if existing_for_user_event.data:
            ticket = existing_for_user_event.data[0]
            supabase.table("qr_tickets").update({"registration_id": registration_id}).eq("id", ticket["id"]).execute()
            supabase.table("registrations").update({"qr_ticket_id": ticket["id"]}).eq("id", registration_id).execute()
            return {
                "success": True,
                "data": {
                    "qr_url": ticket.get("qr_url"),
                    "token": str(ticket.get("token")),
                    "entry_state": ticket.get("entry_state", "out"),
                },
            }

        token = str(uuid.uuid4())

        # Generate QR image
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(f"naami://scan/{token}")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        qr_bytes = buffer.getvalue()

        # Save to Supabase Storage
        path = f"qr-tickets/{event_id}/{user_id}/{token}.png"
        supabase.storage.from_("qr-tickets").upload(path, qr_bytes, {"content-type": "image/png"})
        qr_url = supabase.storage.from_("qr-tickets").get_public_url(path)

        # Save ticket record
        ticket = supabase.table("qr_tickets").insert({
            "registration_id": registration_id,
            "user_id": user_id,
            "event_id": event_id,
            "token": token,
            "qr_url": qr_url,
            "is_used": False,
            "entry_state": "out",
        }).execute()

        if not ticket.data:
            raise BadRequestError("Failed to generate QR ticket")

        # Link ticket to registration
        supabase.table("registrations").update({"qr_ticket_id": ticket.data[0]["id"]}).eq("id", registration_id).execute()

        logger.info("qr_generated", user_id=user_id, event_id=event_id)
        return {"success": True, "data": {"qr_url": qr_url, "token": token, "entry_state": "out"}}

    @staticmethod
    async def get_ticket(user_id: str, registration_id: str) -> dict:
        result = supabase.table("qr_tickets").select("*").eq("registration_id", registration_id).single().execute()
        if not result.data:
            raise NotFoundError("QR ticket not found")
        reg = supabase.table("registrations").select("user_id, status").eq("id", registration_id).single().execute()
        if reg.data["user_id"] != user_id:
            raise ForbiddenError("Access denied")

        data = result.data
        data["registration_status"] = reg.data.get("status")
        data["entry_state"] = data.get("entry_state", "out")
        return {"success": True, "data": data}

    @staticmethod
    async def scan(scanner_user_id: str, token: str, event_id: str) -> dict:
        ticket = supabase.table("qr_tickets").select("*").eq("token", token).eq("event_id", event_id).single().execute()
        if not ticket.data:
            raise NotFoundError("Invalid QR code")

        # Verify scanner is event organizer and QR validity window.
        event = supabase.table("events").select("created_by, end_date, start_date").eq("id", event_id).single().execute()
        if not event.data:
            raise NotFoundError("Event not found")
        if event.data["created_by"] != scanner_user_id:
            raise ForbiddenError("Only the event organizer can scan tickets")

        now = datetime.now(timezone.utc)
        event_end = QRService._parse_timestamp(event.data.get("end_date")) or QRService._parse_timestamp(event.data.get("start_date"))
        if event_end and now > event_end:
            raise BadRequestError("QR expired. Event has ended")

        registration = (
            supabase.table("registrations")
            .select("id, user_id, status, attended")
            .eq("id", ticket.data["registration_id"])
            .single()
            .execute()
        )
        if not registration.data:
            raise NotFoundError("Registration not found")

        status = registration.data.get("status")
        if status != "approved":
            raise BadRequestError(f"Entry denied. Registration is {status}")

        participant = (
            supabase.table("users")
            .select("id, name, username, email, college_id")
            .eq("id", registration.data["user_id"])
            .single()
            .execute()
        )

        now_iso = now.isoformat()
        current_state = ticket.data.get("entry_state") or "out"
        next_state = "in" if current_state == "out" else "out"

        qr_updates = {
            "entry_state": next_state,
            "is_used": True,
            "scanned_at": now_iso,
            "last_scanned_at": now_iso,
            "check_in_at": now_iso if next_state == "in" else ticket.data.get("check_in_at"),
            "check_out_at": now_iso if next_state == "out" else ticket.data.get("check_out_at"),
        }
        supabase.table("qr_tickets").update(qr_updates).eq("id", ticket.data["id"]).execute()

        if next_state == "in":
            supabase.table("registrations").update({"attended": True}).eq("id", registration.data["id"]).execute()

            # Award attendance points on first check-in only.
            if not registration.data.get("attended"):
                supabase.table("points_log").insert({
                    "user_id": ticket.data["user_id"],
                    "action": "event_attended",
                    "points": 20,
                }).execute()

        message = "Participant checked in" if next_state == "in" else "Participant checked out"

        logger.info("qr_scanned", token=token, event_id=event_id, entry_state=next_state)
        return {
            "success": True,
            "message": message,
            "data": {
                "user_id": ticket.data["user_id"],
                "event_id": event_id,
                "registration_status": status,
                "entry_state": next_state,
                "valid_until": event_end.isoformat() if event_end else None,
                "participant": participant.data or {"id": ticket.data["user_id"]},
            },
        }
