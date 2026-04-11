import hmac
import hashlib
from fastapi import Request, HTTPException
from app.core.config import settings
from app.core.supabase_client import supabase
from app.core.logger import logger


async def handle_razorpay_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")

    expected = hmac.new(
        settings.RAZORPAY_WEBHOOK_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=400, detail="Invalid webhook signature")

    import json
    payload = json.loads(body)
    event_type = payload.get("event")

    if event_type == "payment.captured":
        payment_data = payload["payload"]["payment"]["entity"]
        order_id = payment_data.get("order_id")
        payment_id = payment_data.get("id")

        supabase.table("payments").update({
            "razorpay_payment_id": payment_id,
            "status": "paid"
        }).eq("razorpay_order_id", order_id).execute()

        logger.info("webhook_payment_captured", order_id=order_id, payment_id=payment_id)

    elif event_type == "payment.failed":
        order_id = payload["payload"]["payment"]["entity"].get("order_id")
        supabase.table("payments").update({"status": "failed"}).eq("razorpay_order_id", order_id).execute()
        logger.warning("webhook_payment_failed", order_id=order_id)

    return {"status": "ok"}
