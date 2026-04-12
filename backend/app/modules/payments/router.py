from fastapi import APIRouter, Depends, Request
from app.modules.payments.service import PaymentService
from app.modules.payments.webhook import handle_razorpay_webhook
from app.models.payment import CreatePaymentOrderRequest, VerifyPaymentRequest
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create-order")
async def create_payment_order(body: CreatePaymentOrderRequest, user_id: str = Depends(get_current_user_id)):
    return await PaymentService.create_order(user_id, body.registration_id)


@router.post("/dummy-qr-session")
async def create_dummy_qr_session(body: CreatePaymentOrderRequest, user_id: str = Depends(get_current_user_id)):
    """
    Create/return a short-lived dummy payment session for frontend QR screen.
    Frontend generates and displays QR with a 5-minute timer.
    """
    return await PaymentService.create_dummy_qr_session(user_id, body.registration_id)


@router.post("/verify")
async def verify_payment(body: VerifyPaymentRequest, user_id: str = Depends(get_current_user_id)):
    return await PaymentService.verify_payment(user_id, body)


@router.post("/webhook")
async def razorpay_webhook(request: Request):
    return await handle_razorpay_webhook(request)


@router.get("/my")
async def my_payments(user_id: str = Depends(get_current_user_id), page: int = 1, limit: int = 20):
    return await PaymentService.get_my_payments(user_id, page, limit)
