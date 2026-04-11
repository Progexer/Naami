from fastapi import APIRouter, Depends
from app.modules.auth.service import AuthService
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["Authentication"])


class SendOTPRequest(BaseModel):
    email: EmailStr


class VerifyOTPRequest(BaseModel):
    email: EmailStr
    token: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str


@router.post("/send-otp")
async def send_otp(body: SendOTPRequest):
    """Send OTP to college email for signup/login."""
    return await AuthService.send_otp(body.email)


@router.post("/verify-otp")
async def verify_otp(body: VerifyOTPRequest):
    """Verify OTP and return access + refresh tokens."""
    return await AuthService.verify_otp(body.email, body.token)


@router.post("/refresh")
async def refresh_token(body: RefreshTokenRequest):
    """Refresh access token using refresh token."""
    return await AuthService.refresh_token(body.refresh_token)


@router.post("/logout")
async def logout(body: RefreshTokenRequest):
    """Invalidate session."""
    return await AuthService.logout(body.refresh_token)
