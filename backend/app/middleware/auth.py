from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.core.security import verify_token

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
) -> dict:
    """Extract and verify the Bearer token from request headers."""
    token = credentials.credentials
    return await verify_token(token)


async def get_current_user_id(
    current_user: dict = Depends(get_current_user)
) -> str:
    return current_user["user_id"]
