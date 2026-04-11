from app.workers.celery_app import celery_app


@celery_app.task(name="send_registration_confirmation_email")
def send_registration_confirmation_email(user_email: str, event_title: str, event_date: str):
    """Send confirmation email when registration is approved."""
    # TODO: Integrate with email provider (SendGrid / AWS SES)
    print(f"[EMAIL] Sending confirmation to {user_email} for {event_title} on {event_date}")
