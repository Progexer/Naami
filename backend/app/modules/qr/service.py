import qrcode
import base64
import io
import uuid
from app.core.supabase_client import supabase
from app.core.exceptions import NotFoundError, ForbiddenError, BadRequestError
from app.core.logger import logger


class QRService:

    @staticmethod
    async def generate(user_id: str, event_id: str, registration_id: str) -> dict:
        token = str(uuid.uuid4())

        # Generate QR image
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(f"naami://scan/{token}")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        qr_b64 = base64.b64encode(buffer.getvalue()).decode()

        # Save to Supabase Storage
        path = f"qr-tickets/{event_id}/{user_id}/{token}.png"
        supabase.storage.from_("qr-tickets").upload(path, buffer.getvalue(), {"content-type": "image/png"})
        qr_url = supabase.storage.from_("qr-tickets").get_public_url(path)

        # Save ticket record
        ticket = supabase.table("qr_tickets").insert({
            "registration_id": registration_id,
            "user_id": user_id,
            "event_id": event_id,
            "token": token,
            "qr_url": qr_url,
            "is_used": False
        }).execute()

        # Link ticket to registration
        supabase.table("registrations").update({"qr_ticket_id": ticket.data[0]["id"]}).eq("id", registration_id).execute()

        logger.info("qr_generated", user_id=user_id, event_id=event_id)
        return {"success": True, "data": {"qr_url": qr_url, "token": token}}

    @staticmethod
    async def get_ticket(user_id: str, registration_id: str) -> dict:
        result = supabase.table("qr_tickets").select("*").eq("registration_id", registration_id).single().execute()
        if not result.data:
            raise NotFoundError("QR ticket not found")
        reg = supabase.table("registrations").select("user_id").eq("id", registration_id).single().execute()
        if reg.data["user_id"] != user_id:
            raise ForbiddenError("Access denied")
        return {"success": True, "data": result.data}

    @staticmethod
    async def scan(scanner_user_id: str, token: str, event_id: str) -> dict:
        ticket = supabase.table("qr_tickets").select("*").eq("token", token).eq("event_id", event_id).single().execute()
        if not ticket.data:
            raise NotFoundError("Invalid QR code")
        if ticket.data["is_used"]:
            raise BadRequestError("This ticket has already been used")

        # Verify scanner is event organizer
        event = supabase.table("events").select("created_by").eq("id", event_id).single().execute()
        if event.data["created_by"] != scanner_user_id:
            raise ForbiddenError("Only the event organizer can scan tickets")

        from datetime import datetime, timezone
        supabase.table("qr_tickets").update({"is_used": True, "scanned_at": datetime.now(timezone.utc).isoformat()}).eq("id", ticket.data["id"]).execute()
        supabase.table("registrations").update({"attended": True}).eq("id", ticket.data["registration_id"]).execute()

        # Award attendance points
        supabase.table("points_log").insert({"user_id": ticket.data["user_id"], "action": "event_attended", "points": 20}).execute()

        logger.info("qr_scanned", token=token, event_id=event_id)
        return {"success": True, "message": "Entry granted", "data": {"user_id": ticket.data["user_id"]}}
