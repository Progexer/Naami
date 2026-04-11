from app.workers.celery_app import celery_app


@celery_app.task(name="send_otp_email")
def send_otp_email(email: str, otp: str):
    """Backup OTP email sender (Supabase handles this by default)."""
    print(f"[EMAIL] OTP {otp} to {email}")


@celery_app.task(name="send_payment_receipt")
def send_payment_receipt(email: str, event_title: str, amount: float, payment_id: str):
    """Send payment receipt email."""
    print(f"[EMAIL] Receipt to {email} — {event_title} — ₹{amount} — {payment_id}")
