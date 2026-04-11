from app.core.supabase_client import supabase
from app.core.exceptions import BadRequestError, UnauthorizedError
from app.core.logger import logger


class AuthService:

    @staticmethod
    async def send_otp(email: str) -> dict:
        """Trigger Supabase magic link / OTP to email."""
        try:
            response = supabase.auth.sign_in_with_otp({
                "email": email,
                "options": {
                    "should_create_user": True,
                    "email_redirect_to": None,
                    "data": {}
                }
            })
            logger.info("otp_sent", email=email)
            return {"success": True, "message": f"OTP sent to {email}"}
        except Exception as e:
            logger.error("otp_send_failed", email=email, error=str(e))
            raise BadRequestError(f"Failed to send OTP: {str(e)}")

    @staticmethod
    async def verify_otp(email: str, token: str) -> dict:
        """Verify the OTP token and return session tokens."""
        try:
            response = supabase.auth.verify_otp({
                "email": email,
                "token": token,
                "type": "email"
            })
            if not response.session:
                raise UnauthorizedError("Invalid or expired OTP")

            session = response.session
            user = response.user

            # Create profile row if first login
            await AuthService._ensure_profile(user)

            logger.info("otp_verified", user_id=user.id)
            return {
                "success": True,
                "access_token": session.access_token,
                "refresh_token": session.refresh_token,
                "user": {
                    "id": user.id,
                    "email": user.email,
                }
            }
        except UnauthorizedError:
            raise
        except Exception as e:
            logger.error("otp_verify_failed", email=email, error=str(e))
            raise BadRequestError(f"OTP verification failed: {str(e)}")

    @staticmethod
    async def refresh_token(refresh_token: str) -> dict:
        try:
            response = supabase.auth.refresh_session(refresh_token)
            session = response.session
            return {
                "success": True,
                "access_token": session.access_token,
                "refresh_token": session.refresh_token
            }
        except Exception as e:
            raise UnauthorizedError("Invalid refresh token")

    @staticmethod
    async def logout(refresh_token: str) -> dict:
        try:
            supabase.auth.sign_out()
            return {"success": True, "message": "Logged out successfully"}
        except Exception:
            return {"success": True, "message": "Logged out"}

    @staticmethod
    async def _ensure_profile(user) -> None:
        """Create a profile row in public.users if it doesn't exist yet."""
        existing = supabase.table("users").select("id").eq("id", user.id).execute()
        if not existing.data:
            supabase.table("users").insert({
                "id": user.id,
                "email": user.email,
                "name": user.email.split("@")[0],
                "username": user.email.split("@")[0].replace(".", "_") + "_" + user.id[:4],
                "is_verified": True
            }).execute()
            logger.info("profile_created", user_id=user.id)
