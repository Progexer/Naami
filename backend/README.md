# Backend — FastAPI + Supabase + Redis

Backend API for Naami college event platform.

## Setup

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your Supabase keys
make run
```

API runs on `http://localhost:8000`
Docs available at `http://localhost:8000/docs`

## Tech Stack
- **Framework**: FastAPI
- **Database**: Supabase (PostgreSQL)
- **Cache**: Redis
- **Background Jobs**: Celery
- **Auth**: Supabase Auth (OTP)

## Project Structure

```
backend/
├── app/
│   ├── core/              # Config, security, database
│   ├── models/            # Pydantic request/response schemas
│   ├── middleware/        # Auth, CORS, error handling
│   ├── modules/           # Feature modules (auth, events, feed, etc)
│   ├── workers/           # Celery background tasks
│   └── main.py            # FastAPI app
├── requirements.txt
├── Makefile
├── .env
└── .env.example
```

## Available Endpoints

**Base URL**: `/api/v1`

- `POST /auth/send-otp` — Send OTP
- `POST /auth/verify-otp` — Verify OTP & get token
- `GET /users/me` — Get profile
- `GET /events` — List events
- `GET /events/trending` — Trending events
- `GET /events/closing-soon` — Events closing soon
- `GET /feed/posts` — Get feed
- `POST /feed/posts` — Create post
- `GET /highlights/feed` — Get highlights
- `POST /highlights` — Create highlight
- `GET /notifications` — Get notifications

Full endpoint list in API docs.

## Running Locally with Docker

```bash
docker-compose up
```

Starts:
- FastAPI on http://localhost:8000
- Redis on localhost:6379
- Supabase on http://localhost:54321
