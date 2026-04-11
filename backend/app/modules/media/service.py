from app.core.supabase_client import supabase
from app.core.exceptions import ForbiddenError, BadRequestError
from fastapi import UploadFile

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_SIZE_MB = 10


class MediaService:

    @staticmethod
    def _validate_file(file: UploadFile):
        if file.content_type not in ALLOWED_TYPES:
            raise BadRequestError(f"File type {file.content_type} not allowed. Use JPEG, PNG, WebP or GIF.")

    @staticmethod
    async def upload_event_poster(user_id: str, event_id: str, file: UploadFile) -> dict:
        MediaService._validate_file(file)
        event = supabase.table("events").select("creator_id").eq("id", event_id).single().execute()
        if not event.data or event.data["creator_id"] != user_id:
            raise ForbiddenError("Only the event creator can upload a poster")

        content = await file.read()
        path = f"event-posters/{event_id}/{file.filename}"
        supabase.storage.from_("event-posters").upload(path, content, {"content-type": file.content_type, "upsert": "true"})
        url = supabase.storage.from_("event-posters").get_public_url(path)
        supabase.table("events").update({"cover_image_url": url}).eq("id", event_id).execute()
        return {"success": True, "data": {"url": url}}

    @staticmethod
    async def upload_club_avatar(user_id: str, club_id: str, file: UploadFile) -> dict:
        MediaService._validate_file(file)
        club = supabase.table("clubs").select("created_by").eq("id", club_id).single().execute()
        if not club.data or club.data["created_by"] != user_id:
            raise ForbiddenError("Only the club creator can upload an avatar")

        content = await file.read()
        path = f"club-avatars/{club_id}/{file.filename}"
        supabase.storage.from_("club-avatars").upload(path, content, {"content-type": file.content_type, "upsert": "true"})
        url = supabase.storage.from_("club-avatars").get_public_url(path)
        supabase.table("clubs").update({"avatar_url": url}).eq("id", club_id).execute()
        return {"success": True, "data": {"url": url}}

    @staticmethod
    async def upload_post_media(user_id: str, file: UploadFile) -> dict:
        MediaService._validate_file(file)
        content = await file.read()
        path = f"post-media/{user_id}/{file.filename}"
        supabase.storage.from_("post-media").upload(path, content, {"content-type": file.content_type})
        url = supabase.storage.from_("post-media").get_public_url(path)
        return {"success": True, "data": {"url": url}}

    @staticmethod
    async def upload_highlight_image(user_id: str, file: UploadFile) -> dict:
        """Upload a highlight/story image. Returns the public URL."""
        MediaService._validate_file(file)
        content = await file.read()
        import uuid
        filename = f"{uuid.uuid4()}{file.filename[-10:]}"  # preserve extension
        path = f"highlights/{user_id}/{filename}"
        supabase.storage.from_("highlights").upload(path, content, {"content-type": file.content_type})
        url = supabase.storage.from_("highlights").get_public_url(path)
        return {"success": True, "data": {"url": url}}

    @staticmethod
    async def upload_avatar_image(user_id: str, file: UploadFile) -> dict:
        """Upload a profile avatar."""
        MediaService._validate_file(file)
        content = await file.read()
        import uuid
        filename = f"{uuid.uuid4()}{file.filename[-10:]}"
        path = f"avatars/{user_id}/{filename}"
        supabase.storage.from_("avatars").upload(path, content, {"content-type": file.content_type, "upsert": "true"})
        url = supabase.storage.from_("avatars").get_public_url(path)
        supabase.table("users").update({"avatar_url": url}).eq("id", user_id).execute()
        return {"success": True, "data": {"url": url}}
