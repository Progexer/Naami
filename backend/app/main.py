import warnings

# Suppress pkg_resources deprecation warning from razorpay
warnings.filterwarnings("ignore", category=UserWarning, message=".*pkg_resources.*")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.redis_client import init_redis, close_redis
from app.middleware.error_handler import http_exception_handler, validation_exception_handler, generic_exception_handler

from app.modules.auth.router import router as auth_router
from app.modules.users.router import router as users_router
from app.modules.colleges.router import router as colleges_router
from app.modules.clubs.router import router as clubs_router
from app.modules.events.router import router as events_router
from app.modules.registrations.router import router as registrations_router
from app.modules.payments.router import router as payments_router
from app.modules.qr.router import router as qr_router
from app.modules.feed.router import router as feed_router
from app.modules.chat.router import router as chat_router
from app.modules.notifications.router import router as notifications_router
from app.modules.media.router import router as media_router
from app.modules.gamification.router import router as gamification_router
from app.modules.moderation.router import router as moderation_router
from app.modules.reels.router import router as reels_router
# ── New modules for home screen ───────────────────────────────────────────────
from app.modules.highlights.router import router as highlights_router
from app.modules.categories.router import router as categories_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_redis()
    yield
    await close_redis()


app = FastAPI(
    title="Naami API",
    description="Backend API for the Naami college event platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

API_PREFIX = "/api/v1"

app.include_router(auth_router,           prefix=API_PREFIX)
app.include_router(users_router,          prefix=API_PREFIX)
app.include_router(colleges_router,       prefix=API_PREFIX)
app.include_router(clubs_router,          prefix=API_PREFIX)
app.include_router(events_router,         prefix=API_PREFIX)
app.include_router(registrations_router,  prefix=API_PREFIX)
app.include_router(payments_router,       prefix=API_PREFIX)
app.include_router(qr_router,             prefix=API_PREFIX)
app.include_router(feed_router,           prefix=API_PREFIX)
app.include_router(chat_router,           prefix=API_PREFIX)
app.include_router(notifications_router,  prefix=API_PREFIX)
app.include_router(media_router,          prefix=API_PREFIX)
app.include_router(gamification_router,   prefix=API_PREFIX)
app.include_router(moderation_router,     prefix=API_PREFIX)
app.include_router(reels_router,          prefix=API_PREFIX)
app.include_router(highlights_router,     prefix=API_PREFIX)
app.include_router(categories_router,     prefix=API_PREFIX)


@app.get("/")
async def root():
    return {"message": "Naami API", "version": "1.0.0", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok", "env": settings.APP_ENV}
