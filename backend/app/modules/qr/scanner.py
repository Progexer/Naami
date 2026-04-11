import hmac
import hashlib
import base64
from app.core.config import settings
from app.core.logger import logger


class QRScanner:

    @staticmethod
    def verify_qr_token(token: str) -> dict | None:
        try:
            decoded = base64.urlsafe_b64decode(token + "==").decode()
            parts = decoded.split(":")
            if len(parts) < 3:
                return None
            registration_id, timestamp, signature = parts[0], parts[1], parts[2]
            expected = hmac.new(
                settings.SECRET_KEY.encode(),
                f"{registration_id}:{timestamp}".encode(),
                hashlib.sha256
            ).hexdigest()[:16]
            if not hmac.compare_digest(signature, expected):
                logger.warning(f"Invalid QR signature for {registration_id}")
                return None
            return {"registration_id": registration_id, "timestamp": timestamp}
        except Exception as e:
            logger.error(f"QR verification error: {e}")
            return None