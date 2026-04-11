from fastapi import Request, HTTPException, status
from app.core.redis_client import get_redis


async def rate_limit(request: Request, limit: int = 100, window: int = 60):
    """
    Simple sliding window rate limiter using Redis.
    limit: max requests per window
    window: time window in seconds
    """
    redis = get_redis()
    if not redis:
        return  # Skip if Redis not available

    client_ip = request.client.host
    key = f"rate_limit:{client_ip}:{request.url.path}"

    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, window)

    if count > limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many requests. Please slow down."
        )
