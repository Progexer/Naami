from fastapi import APIRouter, Depends
from app.modules.auth.service import AuthService
from pydantic import BaseModel, EmailStr, Field
from app.middleware.auth import get_current_user_id

router = APIRouter(prefix="/auth", tags=["Authentication"])


class SignupRequest(BaseModel):
    email: EmailStr


class SignupVerifyRequest(BaseModel):
    email: EmailStr


class SignupCancelRequest(BaseModel):
    email: EmailStr


class SignupCompleteRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    college_id: str
    course: str = Field(min_length=2, max_length=120)
    year: str = Field(min_length=1, max_length=20)
    phone: str = Field(min_length=8, max_length=20)
    secondary_email: EmailStr | None = None
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class ResetPasswordRequest(BaseModel):
    email: EmailStr


class RefreshTokenRequest(BaseModel):
    refresh_token: str


@router.post("/signup")
async def signup(body: SignupRequest):
    """Start signup with college email and send confirmation link mail."""
    return await AuthService.signup(body.email)


@router.post("/signup/resend")
async def resend_signup_otp(body: SignupRequest):
    """Resend signup confirmation link for an email that started signup."""
    return await AuthService.resend_signup_otp(body.email)


@router.post("/signup/verify")
async def verify_signup_otp(body: SignupVerifyRequest):
    """Check if signup email confirmation link was clicked and return auth tokens."""
    return await AuthService.verify_signup_otp(body.email)


@router.post("/signup/cancel")
async def cancel_signup(body: SignupCancelRequest):
    """Cancel in-progress signup and delete provisional user."""
    return await AuthService.cancel_signup(body.email)


@router.post("/signup/complete")
async def complete_signup(
    body: SignupCompleteRequest,
    user_id: str = Depends(get_current_user_id),
):
    """Complete profile and create password after signup email confirmation."""
    return await AuthService.complete_signup(
        user_id=user_id,
        name=body.name,
        college_id=body.college_id,
        course=body.course,
        year=body.year,
        phone=body.phone,
        secondary_email=body.secondary_email,
        password=body.password,
    )


@router.post("/login")
async def login(body: LoginRequest):
    """Login with college email + password (no OTP required)."""
    return await AuthService.login(body.email, body.password)


@router.post("/password/reset/request")
async def request_password_reset(body: ResetPasswordRequest):
    """Send reset-password link email to a verified account."""
    return await AuthService.request_password_reset_otp(body.email)


@router.post("/password/reset/resend")
async def resend_password_reset(body: ResetPasswordRequest):
    """Resend reset-password link email."""
    return await AuthService.resend_password_reset_otp(body.email)


@router.post("/refresh")
async def refresh_token(body: RefreshTokenRequest):
    """Refresh access token using refresh token."""
    return await AuthService.refresh_token(body.refresh_token)


@router.post("/logout")
async def logout(body: RefreshTokenRequest):
    """Invalidate session."""
    return await AuthService.logout(body.refresh_token)
