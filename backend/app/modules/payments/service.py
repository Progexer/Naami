import razorpay
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from app.core.supabase_client import supabase
from app.core.config import settings
from app.core.exceptions import NotFoundError, ForbiddenError, PaymentError, BadRequestError
from app.models.payment import VerifyPaymentRequest
from app.core.logger import logger

rz_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


class PaymentService:

    @staticmethod
    async def create_order(user_id: str, registration_id: str) -> dict:
        reg = supabase.table("registrations").select("*, events(price, title, is_paid)").eq("id", registration_id).single().execute()
        if not reg.data:
            raise NotFoundError("Registration not found")
        if reg.data["user_id"] != user_id:
            raise ForbiddenError("Access denied")
        if not reg.data["events"]["is_paid"]:
            raise BadRequestError("This event is free")

        amount_paise = int(reg.data["events"]["price"] * 100)
        order = rz_client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "receipt": registration_id,
            "notes": {"event_title": reg.data["events"]["title"], "user_id": user_id}
        })

        # Save payment record
        payment = supabase.table("payments").insert({
            "registration_id": registration_id,
            "user_id": user_id,
            "event_id": reg.data["event_id"],
            "amount": reg.data["events"]["price"],
            "razorpay_order_id": order["id"],
            "status": "created"
        }).execute()

        logger.info("payment_order_created", order_id=order["id"], user_id=user_id)
        return {
            "success": True,
            "data": {
                "order_id": order["id"],
                "amount": amount_paise,
                "currency": "INR",
                "key": settings.RAZORPAY_KEY_ID,
                "payment_id": payment.data[0]["id"]
            }
        }

    @staticmethod
    async def verify_payment(user_id: str, body: VerifyPaymentRequest) -> dict:
        # Verify Razorpay signature
        payload = f"{body.razorpay_order_id}|{body.razorpay_payment_id}"
        expected = hmac.new(
            settings.RAZORPAY_KEY_SECRET.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()

        if expected != body.razorpay_signature:
            raise PaymentError("Invalid payment signature")

        # Update payment record
        payment = supabase.table("payments").update({
            "razorpay_payment_id": body.razorpay_payment_id,
            "status": "paid"
        }).eq("razorpay_order_id", body.razorpay_order_id).execute()

        if not payment.data:
            raise NotFoundError("Payment record not found")

        pay = payment.data[0]

        # Approve registration
        supabase.table("registrations").update({"status": "approved", "payment_id": pay["id"]}).eq("id", pay["registration_id"]).execute()

        # Generate QR ticket
        from app.modules.qr.service import QRService
        await QRService.generate(user_id, pay["event_id"], pay["registration_id"])

        logger.info("payment_verified", payment_id=pay["id"], user_id=user_id)
        return {"success": True, "message": "Payment verified. QR ticket generated."}

    @staticmethod
    async def create_dummy_qr_session(user_id: str, registration_id: str):
        """
        Return a short-lived (5 minutes) dummy payment session payload for frontend QR screen.
        This does not generate a QR image; frontend can render QR from returned payload.
        """
        try:
            registration_result = (
                supabase.table("registrations")
                .select("id, event_id, user_id, status, events(title, is_paid, price)")
                .eq("id", registration_id)
                .eq("user_id", user_id)
                .single()
                .execute()
            )

            if not registration_result.data:
                raise NotFoundError("Registration not found")

            registration = registration_result.data
            event = registration.get("events") or {}

            if not event.get("is_paid"):
                raise BadRequestError("Dummy payment session is only for paid events")

            if registration.get("status") in ["cancelled", "rejected"]:
                raise BadRequestError("Registration is not valid for payment")

            amount = event.get("price")
            if amount is None:
                raise BadRequestError("Paid event price is missing")

            payment_insert = (
                supabase.table("payments")
                .insert(
                    {
                        "registration_id": registration_id,
                        "user_id": user_id,
                        "event_id": registration.get("event_id"),
                        "amount": amount,
                        "status": "pending",
                    }
                )
                .execute()
            )

            if not payment_insert.data:
                raise BadRequestError("Failed to create dummy payment session")

            payment = payment_insert.data[0]

            created_at_str = payment.get("created_at")
            if created_at_str:
                created_at = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
            else:
                created_at = datetime.now(timezone.utc)
            expires_at = created_at + timedelta(minutes=5)

            return {
                "success": True,
                "message": "Dummy payment session created",
                "data": {
                    "payment_id": payment.get("id"),
                    "registration_id": registration_id,
                    "event_id": registration.get("event_id"),
                    "event_title": event.get("title"),
                    "amount": float(amount),
                    "currency": "INR",
                    "status": payment.get("status"),
                    "expires_at": expires_at.isoformat(),
                    "dummy_qr_payload": f"naami://payment/{payment.get('id')}?registration={registration_id}",
                },
            }

        except (NotFoundError, BadRequestError):
            raise
        except Exception as e:
            logger.error(f"Create dummy QR session error: {str(e)}")
            raise BadRequestError("Failed to create dummy payment session")

    @staticmethod
    async def get_my_payments(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("payments").select("*, events(title, start_date)").eq("user_id", user_id).order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}
