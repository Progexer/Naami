import secrets

from app.core.config import settings
from app.core.supabase_client import supabase, get_anon_client
from app.core.exceptions import BadRequestError, UnauthorizedError, TooManyRequestsError
from app.core.logger import logger


class AuthService:

    PERSONAL_EMAIL_DOMAINS = {
        "gmail.com",
        "yahoo.com",
        "hotmail.com",
        "outlook.com",
        "live.com",
        "icloud.com",
        "proton.me",
        "protonmail.com",
    }

    RATE_LIMIT_ERROR_MARKERS = (
        "rate limit",
        "429",
    )

    SIGNUP_SCHEMA_ERROR_MESSAGE = "Database missing signup state columns. Run migration 011_signup_otp_columns.sql"

    @staticmethod
    def _validate_college_email(email: str) -> None:
        """Basic guard to encourage college/institutional emails at auth entrypoints."""
        domain = email.split("@")[-1].strip().lower()
        if domain in AuthService.PERSONAL_EMAIL_DOMAINS:
            raise BadRequestError("Please use your college email address")

    @staticmethod
    def _is_rate_limit_error(error: Exception) -> bool:
        message = str(error).strip().lower()
        return any(marker in message for marker in AuthService.RATE_LIMIT_ERROR_MARKERS)

    @staticmethod
    def _get_email_key(email: str) -> str:
        return email.strip().lower()

    @staticmethod
    def _is_missing_signup_columns_error(error: Exception) -> bool:
        message = str(error).strip().lower()
        return any(
            token in message
            for token in ("signup_temp_password", "signup_completed", "signup_otp", "signup_otp_expires_at")
        )

    @staticmethod
    def _assert_signup_schema_ready() -> None:
        try:
            supabase.table("users").select(
                "id,signup_temp_password,signup_completed"
            ).limit(1).execute()
        except Exception as e:
            if AuthService._is_missing_signup_columns_error(e):
                raise BadRequestError(AuthService.SIGNUP_SCHEMA_ERROR_MESSAGE)
            raise

    @staticmethod
    def _find_auth_user_by_email(email: str):
        email_key = AuthService._get_email_key(email)
        page = 1
        per_page = 200

        while True:
            users = supabase.auth.admin.list_users(page=page, per_page=per_page)
            if not users:
                return None

            for user in users:
                if AuthService._get_email_key(getattr(user, "email", "")) == email_key:
                    return user

            if len(users) < per_page:
                return None

            page += 1

    @staticmethod
    def _get_public_user_by_email(email: str):
        response = supabase.table("users").select(
            "id,email,name,username,is_verified,signup_temp_password,signup_completed"
        ).eq("email", AuthService._get_email_key(email)).limit(1).execute()
        return response.data[0] if response.data else None

    @staticmethod
    def _build_placeholder_username(email: str, user_id: str) -> str:
        local = email.split("@")[0].replace(".", "_")
        return f"{local}_{user_id[:6]}"

    @staticmethod
    def _signup_email_options() -> dict:
        options: dict = {}
        if settings.AUTH_EMAIL_REDIRECT_TO:
            options["email_redirect_to"] = settings.AUTH_EMAIL_REDIRECT_TO
        return options

    @staticmethod
    def _password_reset_options() -> dict:
        options: dict = {}
        if settings.PASSWORD_RESET_REDIRECT_TO:
            options["redirect_to"] = settings.PASSWORD_RESET_REDIRECT_TO
        return options

    @staticmethod
    def _send_signup_confirmation_link(email: str) -> None:
        auth_client = get_anon_client()
        payload = {
            "type": "signup",
            "email": email,
        }
        options = AuthService._signup_email_options()
        if options:
            payload["options"] = options
        try:
            auth_client.auth.resend(payload)
        except Exception as e:
            logger.error("signup_confirmation_link_failed", email=email, error=str(e))
            if AuthService._is_rate_limit_error(e):
                raise TooManyRequestsError()
            raise BadRequestError("Failed to send confirmation link email. Please try again")

    @staticmethod
    def _send_password_reset_link(email: str) -> None:
        auth_client = get_anon_client()
        options = AuthService._password_reset_options()
        try:
            auth_client.auth.reset_password_for_email(email, options=options)
        except Exception as e:
            logger.error("password_reset_link_failed", email=email, error=str(e))
            if AuthService._is_rate_limit_error(e):
                raise TooManyRequestsError()
            raise BadRequestError("Failed to send password reset link email. Please try again")

    @staticmethod
    def _create_auth_user(email: str, temp_password: str):
        response = supabase.auth.admin.create_user(
            {
                "email": email,
                "password": temp_password,
                "email_confirm": False,
            }
        )
        user = getattr(response, "user", None)
        return user if user else AuthService._find_auth_user_by_email(email)

    @staticmethod
    def _set_auth_password(user_id: str, password: str) -> None:
        supabase.auth.admin.update_user_by_id(user_id, {"password": password})

    @staticmethod
    def _confirm_auth_email(user_id: str) -> None:
        supabase.auth.admin.update_user_by_id(user_id, {"email_confirm": True})

    @staticmethod
    def _delete_auth_user(user_id: str) -> None:
        supabase.auth.admin.delete_user(user_id)

    @staticmethod
    def _is_signup_completed(user_id: str) -> bool:
        try:
            profile = supabase.table("users").select("id,signup_completed").eq("id", user_id).limit(1).execute()
            if not profile.data:
                return False
            return bool(profile.data[0].get("signup_completed"))
        except Exception:
            fallback = supabase.table("users").select("id").eq("id", user_id).limit(1).execute()
            return bool(fallback.data)

    @staticmethod
    async def signup(email: str) -> dict:
        """Create provisional account and send an email confirmation link."""
        AuthService._validate_college_email(email)
        AuthService._assert_signup_schema_ready()

        email_key = AuthService._get_email_key(email)
        existing_profile = AuthService._get_public_user_by_email(email_key)
        existing_auth_user = AuthService._find_auth_user_by_email(email_key)

        if existing_profile and bool(existing_profile.get("signup_completed")):
            raise BadRequestError("Email already verified. Please login")

        if existing_auth_user and getattr(existing_auth_user, "email_confirmed_at", None):
            logger.info("signup_email_already_confirmed", email=email_key, user_id=existing_auth_user.id)
            return {
                "success": True,
                "message": f"Email already confirmed for {email_key}. Continue signup in the app.",
                "user": {
                    "id": existing_auth_user.id,
                    "email": email_key,
                },
            }

        temp_password = (existing_profile or {}).get("signup_temp_password")
        if not temp_password:
            temp_password = secrets.token_urlsafe(18) + "Aa1!"

        try:
            auth_user = existing_auth_user
            if not auth_user:
                auth_user = AuthService._create_auth_user(email_key, temp_password)
            else:
                AuthService._set_auth_password(auth_user.id, temp_password)
        except Exception as e:
            logger.error("signup_auth_prepare_failed", email=email_key, error=str(e))
            raise BadRequestError("Failed to prepare signup account. Please try again")

        if not auth_user:
            raise BadRequestError("Failed to prepare signup account. Please try again")

        try:
            if existing_profile:
                supabase.table("users").update(
                    {
                        "signup_temp_password": temp_password,
                        "signup_completed": False,
                        "is_verified": False,
                    }
                ).eq("id", existing_profile["id"]).execute()
            else:
                placeholder_name = email_key.split("@")[0]
                placeholder_username = AuthService._build_placeholder_username(email_key, auth_user.id)
                fallback_college_id = None
                college_res = supabase.table("colleges").select("id").limit(1).execute()
                if college_res.data:
                    fallback_college_id = college_res.data[0].get("id")

                profile_data = {
                    "id": auth_user.id,
                    "email": email_key,
                    "name": placeholder_name,
                    "username": placeholder_username,
                    "is_verified": False,
                    "signup_temp_password": temp_password,
                    "signup_completed": False,
                }
                if fallback_college_id:
                    profile_data["college_id"] = fallback_college_id

                supabase.table("users").insert(profile_data).execute()
        except Exception as e:
            logger.error("signup_profile_prepare_failed", email=email_key, error=str(e))
            if AuthService._is_missing_signup_columns_error(e):
                raise BadRequestError(AuthService.SIGNUP_SCHEMA_ERROR_MESSAGE)
            raise BadRequestError("Failed to prepare signup profile. Please try again")

        AuthService._send_signup_confirmation_link(email_key)
        logger.info("signup_started", email=email_key, user_id=auth_user.id)
        return {
            "success": True,
            "message": f"Confirmation link sent to {email_key}",
            "user": {
                "id": auth_user.id,
                "email": email_key,
            },
        }

    @staticmethod
    async def resend_signup_otp(email: str) -> dict:
        """Resend signup email confirmation link."""
        AuthService._validate_college_email(email)
        AuthService._assert_signup_schema_ready()

        email_key = AuthService._get_email_key(email)
        profile = AuthService._get_public_user_by_email(email_key)
        if not profile:
            raise BadRequestError("No signup request found for this email. Please start signup first")
        if bool(profile.get("signup_completed")):
            raise BadRequestError("Email already verified. Please login")

        auth_user = AuthService._find_auth_user_by_email(email_key)
        if not auth_user:
            raise BadRequestError("No signup request found for this email. Please start signup first")

        if getattr(auth_user, "email_confirmed_at", None):
            return {
                "success": True,
                "message": f"Email already confirmed for {email_key}. Continue signup in the app.",
            }

        temp_password = profile.get("signup_temp_password") or secrets.token_urlsafe(18) + "Aa1!"
        AuthService._set_auth_password(auth_user.id, temp_password)

        supabase.table("users").update(
            {
                "signup_temp_password": temp_password,
                "signup_completed": False,
                "is_verified": False,
            }
        ).eq("id", profile["id"]).execute()

        AuthService._send_signup_confirmation_link(email_key)
        logger.info("signup_confirmation_link_resent", email=email_key, user_id=auth_user.id)
        return {
            "success": True,
            "message": f"A new confirmation link has been sent to {email_key}",
        }

    @staticmethod
    async def verify_signup_otp(email: str, token: str | None = None) -> dict:
        """Confirm signup email status and issue auth session after link click."""
        AuthService._assert_signup_schema_ready()

        email_key = AuthService._get_email_key(email)
        profile = AuthService._get_public_user_by_email(email_key)
        if not profile:
            raise UnauthorizedError("Signup request not found. Please sign up again")
        if bool(profile.get("signup_completed")):
            raise BadRequestError("Signup already completed. Please login")

        auth_user = AuthService._find_auth_user_by_email(email_key)
        if not auth_user:
            raise BadRequestError("Signup account not found. Please sign up again")
        if not getattr(auth_user, "email_confirmed_at", None):
            raise UnauthorizedError("Email not confirmed yet. Click the confirmation link sent to your email")

        temp_password = profile.get("signup_temp_password")
        if not temp_password:
            raise BadRequestError("Signup session expired. Please sign up again")

        auth_client = get_anon_client()
        response = auth_client.auth.sign_in_with_password(
            {
                "email": email_key,
                "password": temp_password,
            }
        )
        if not response.session or not response.user:
            raise UnauthorizedError("Email confirmed, but failed to start session. Please try again")

        supabase.table("users").update(
            {
                "is_verified": True,
            }
        ).eq("id", profile["id"]).execute()

        session = response.session
        user = response.user
        logger.info("signup_verified", user_id=user.id)
        return {
            "success": True,
            "access_token": session.access_token,
            "refresh_token": session.refresh_token,
            "user": {
                "id": user.id,
                "email": user.email,
            },
        }

    @staticmethod
    async def complete_signup(
        user_id: str,
        name: str,
        college_id: str,
        course: str,
        year: str,
        phone: str,
        secondary_email: str | None,
        password: str,
    ) -> dict:
        """Create/update profile details and set final password after email confirmation."""
        try:
            college = supabase.table("colleges").select("id").eq("id", college_id).single().execute()
            if not college.data:
                raise BadRequestError("Invalid college_id")

            auth_user_response = supabase.auth.admin.get_user_by_id(user_id)
            auth_user = getattr(auth_user_response, "user", None)
            auth_email = getattr(auth_user, "email", None)

            if not auth_user or not auth_email:
                raise BadRequestError("Unable to load account email for signup completion")

            # Ensure auth password is set to user-chosen value.
            supabase.auth.admin.update_user_by_id(user_id, {"password": password})

            existing_profile = supabase.table("users").select("id, username").eq("id", user_id).execute()
            existing_row = existing_profile.data[0] if existing_profile.data else None
            username = (
                existing_row.get("username")
                if existing_row and existing_row.get("username")
                else auth_email.split("@")[0].replace(".", "_") + "_" + user_id[:4]
            )

            profile_payload = {
                "id": user_id,
                "email": auth_email,
                "name": name,
                "username": username,
                "college_id": college_id,
                "course": course,
                "year": year,
                "phone": phone,
                "secondary_email": secondary_email,
                "is_verified": True,
                "signup_completed": True,
                "signup_temp_password": None,
            }

            if existing_row:
                profile = supabase.table("users").update(profile_payload).eq("id", user_id).execute()
            else:
                profile = supabase.table("users").insert(profile_payload).execute()

            if not profile.data:
                raise BadRequestError("Failed to complete signup profile")

            logger.info("signup_completed", user_id=user_id)
            return {
                "success": True,
                "message": "Signup completed",
                "user": {
                    "id": user_id,
                    "email": profile.data[0].get("email"),
                    "name": profile.data[0].get("name"),
                    "college_id": profile.data[0].get("college_id"),
                    "course": profile.data[0].get("course"),
                    "year": profile.data[0].get("year"),
                    "phone": profile.data[0].get("phone"),
                    "secondary_email": profile.data[0].get("secondary_email"),
                },
            }
        except BadRequestError:
            raise
        except Exception as e:
            logger.error("signup_complete_failed", user_id=user_id, error=str(e))
            if (
                "users.year" in str(e)
                or "users.secondary_email" in str(e)
                or AuthService._is_missing_signup_columns_error(e)
            ):
                raise BadRequestError("Missing signup/profile columns in database. Run migrations 010 and 011")
            raise BadRequestError(f"Failed to complete signup: {str(e)}")

    @staticmethod
    async def login(email: str, password: str) -> dict:
        """Password login after email confirmation and signup completion."""
        AuthService._validate_college_email(email)
        auth_client = get_anon_client()
        try:
            response = auth_client.auth.sign_in_with_password({
                "email": email,
                "password": password,
            })

            if not response.session or not response.user:
                raise UnauthorizedError("Invalid email or password")

            user = response.user
            if not getattr(user, "email_confirmed_at", None):
                raise UnauthorizedError("Email not verified. Confirm your email using the link we sent")
            if not AuthService._is_signup_completed(user.id):
                raise UnauthorizedError("Complete signup first")

            logger.info("password_login_success", user_id=user.id)
            return {
                "success": True,
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token,
                "user": {
                    "id": user.id,
                    "email": user.email,
                },
            }
        except UnauthorizedError:
            raise
        except Exception as e:
            logger.error("password_login_failed", email=email, error=str(e))
            raise UnauthorizedError(f"Login failed: {str(e)}")

    @staticmethod
    async def request_password_reset_otp(email: str) -> dict:
        """Send password reset link email."""
        AuthService._validate_college_email(email)
        auth_user = AuthService._find_auth_user_by_email(email)
        if not auth_user:
            raise BadRequestError("No account found for this email")

        if not getattr(auth_user, "email_confirmed_at", None):
            raise BadRequestError("Email is not verified yet. Confirm your email first")
        auth_user_id = getattr(auth_user, "id", None)
        if not auth_user_id or not AuthService._is_signup_completed(auth_user_id):
            raise BadRequestError("Complete signup first")

        try:
            AuthService._send_password_reset_link(email)
            logger.info("password_reset_requested", email=email)
            return {
                "success": True,
                "message": f"Password reset link sent to {email}",
            }
        except Exception as e:
            logger.error("password_reset_request_failed", email=email, error=str(e))
            if AuthService._is_rate_limit_error(e):
                raise TooManyRequestsError()
            raise BadRequestError(f"Failed to send password reset link: {str(e)}")

    @staticmethod
    async def resend_password_reset_otp(email: str) -> dict:
        """Resend password reset link email."""
        return await AuthService.request_password_reset_otp(email)

    @staticmethod
    async def reset_password_with_otp(email: str, token: str, new_password: str) -> dict:
        """Deprecated OTP reset path; kept to return actionable guidance."""
        raise BadRequestError("OTP reset flow has been removed. Use the password reset link sent to your email")

    @staticmethod
    async def cancel_signup(email: str) -> dict:
        """Delete provisional signup user when user exits the confirmation/signup flow."""
        AuthService._validate_college_email(email)
        AuthService._assert_signup_schema_ready()

        email_key = AuthService._get_email_key(email)
        profile = AuthService._get_public_user_by_email(email_key)
        if profile and bool(profile.get("signup_completed")):
            return {"success": True, "message": "Signup already completed"}

        if profile:
            supabase.table("users").delete().eq("id", profile["id"]).execute()

        auth_user = AuthService._find_auth_user_by_email(email_key)
        if auth_user and not getattr(auth_user, "email_confirmed_at", None):
            try:
                AuthService._delete_auth_user(auth_user.id)
            except Exception as e:
                logger.warning("cancel_signup_auth_delete_failed", email=email_key, error=str(e))

        logger.info("signup_cancelled", email=email_key)
        return {"success": True, "message": "Signup cancelled"}

    @staticmethod
    async def refresh_token(refresh_token: str) -> dict:
        auth_client = get_anon_client()
        try:
            response = auth_client.auth.refresh_session(refresh_token)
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
        auth_client = get_anon_client()
        try:
            auth_client.auth.sign_out()
            return {"success": True, "message": "Logged out successfully"}
        except Exception:
            return {"success": True, "message": "Logged out"}
