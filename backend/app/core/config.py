from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Naami"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8081"]

    SUPABASE_URL: str
    SUPABASE_ANON_KEY: str
    SUPABASE_SERVICE_ROLE_KEY: str

    REDIS_URL: str = "redis://localhost:6379/0"

    SMTP_SERVER: str | None = None
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    AUTH_EMAIL_REDIRECT_TO: str | None = None
    PASSWORD_RESET_REDIRECT_TO: str | None = None

    RAZORPAY_KEY_ID: str
    RAZORPAY_KEY_SECRET: str
    RAZORPAY_WEBHOOK_SECRET: str

    FIREBASE_CREDENTIALS_PATH: str = "./firebase-credentials.json"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
