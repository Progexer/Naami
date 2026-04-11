import razorpay
import hashlib
import hmac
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
    async def get_my_payments(user_id: str, page: int, limit: int) -> dict:
        offset = (page - 1) * limit
        result = supabase.table("payments").select("*, events(title, start_date)").eq("user_id", user_id).order("created_at", desc=True).range(offset, offset + limit - 1).execute()
        return {"success": True, "data": result.data}
