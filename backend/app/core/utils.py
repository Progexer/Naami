import uuid
from datetime import datetime, timezone


def generate_uuid() -> str:
    return str(uuid.uuid4())


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def paginate(query_result: list, page: int = 1, limit: int = 20) -> dict:
    start = (page - 1) * limit
    end = start + limit
    items = query_result[start:end]
    return {
        "items": items,
        "total": len(query_result),
        "page": page,
        "limit": limit,
        "has_next": end < len(query_result)
    }


def success_response(data=None, message: str = "Success") -> dict:
    return {"success": True, "message": message, "data": data}
