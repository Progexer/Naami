from jose import JWTError, jwt
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.supabase_client import supabase


async def verify_token(token: str) -> dict:
    """Verify Supabase JWT and return user payload."""
    try:
        user = supabase.auth.get_user(token)
        if not user or not user.user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return {"id": user.user.id, "user_id": user.user.id, "email": user.user.email}
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")


def get_current_user_id(token: str) -> str:
    """Extract user_id from verified token."""
    try:
        user = supabase.auth.get_user(token)
        return user.user.id
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
