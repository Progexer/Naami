import firebase_admin
from firebase_admin import credentials, messaging
from app.core.config import settings
from app.core.logger import logger
import os

_initialized = False


def _init_firebase():
    global _initialized
    if not _initialized and os.path.exists(settings.FIREBASE_CREDENTIALS_PATH):
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
        _initialized = True


class FCMService:
    @staticmethod
    async def send(token: str, title: str, body: str, data: dict = None) -> None:
        _init_firebase()
        if not _initialized:
            logger.warning("firebase_not_initialized")
            return
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            data={k: str(v) for k, v in (data or {}).items()},
            token=token,
        )
        response = messaging.send(message)
        logger.info("fcm_sent", response=response)
