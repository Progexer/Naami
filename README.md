# Naami - College Event & Social Platform

A modern, multi-platform college event discovery and social networking platform built with FastAPI, Next.js, React Native, and Supabase.

---

## 🌟 Overview

Naami is a comprehensive platform designed for college students to discover events, connect with peers, build professional profiles, and grow their skills.

**Platform includes:**
- Event Discovery & Registration
- Social Feed (posts, comments, likes, saves)
- Stories/Highlights (24h auto-expiring content)
- Direct Messaging
- Professional Profiles & Skills
- Gamification (points, leaderboards, achievements)
- Payment Integration (Razorpay)
- Real-time Notifications

---

## 🏗️ Project Structure

```
naami/
├── backend/                    # FastAPI Python backend ✅ BUILT
│   ├── app/
│   │   ├── main.py            # Entry point
│   │   ├── models/            # Pydantic schemas (14+ models)
│   │   ├── modules/           # 14 feature modules
│   │   ├── core/              # Config, DB, security, Redis
│   │   ├── middleware/        # Auth, CORS, rate limiting
│   │   └── workers/           # Celery background jobs
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── Makefile
│   ├── .env.example
│   └── README.md
│
├── frontend/
│   ├── web/                   # Next.js website ✅ READY
│   │   ├── app/               # Next.js 14 App Router
│   │   ├── components/        # React components
│   │   ├── lib/               # API client, DB client
│   │   ├── store/             # Zustand state
│   │   ├── styles/            # Global CSS
│   │   ├── package.json
│   │   ├── .env.example
│   │   └── README.md
│   │
│   └── mobile/                # React Native + Expo ✅ READY
│       ├── app/               # Expo Router screens
│       ├── components/        # React Native components
│       ├── hooks/             # Custom hooks
│       ├── lib/               # API client, DB client
│       ├── store/             # Zustand stores
│       ├── package.json
│       ├── .env.example
│       └── README.md
│
├── database/                  # Supabase ✅ READY
│   ├── migrations/            # SQL migrations
│   ├── seed/                  # Sample data (1000+ colleges)
│   ├── functions/             # PostgreSQL functions
│   ├── config.toml
│   └── README.md
│
├── infra/                     # Docker & Config
│   ├── Dockerfile.api
│   ├── nginx.conf
│   └── docker-compose.yml
│
├── docs/                      # Complete Documentation ✅ READY
│   ├── SETUP.md               # Setup guide (250+ lines)
│   ├── MIGRATION.md           # Migration guide
│   ├── ARCHITECTURE.md        # System design
│   ├── API_REFERENCE.md       # All endpoints
│   └── README.md              # Doc index
│
└── README.md                  # You are here
```

---

## 💻 Tech Stack

| Layer | Technologies |
|-------|--------------|
| **Backend** | FastAPI (Python 3.11) + Pydantic + SQLAlchemy |
| **Database** | Supabase (PostgreSQL 15) + PostGIS + pgvector |
| **Cache & Queue** | Redis 7+ + Celery |
| **Authentication** | JWT tokens + OTP via Supabase |
| **File Storage** | Supabase Storage |
| **Payments** | Razorpay |
| **Push Notifications** | Firebase FCM |
| **Website** | Next.js 14 + React 18 + TypeScript + TailwindCSS + Zustand |
| **Mobile App** | React Native + Expo + Expo Router + NativeWind + Zustand |
| **DevOps** | Docker + Docker Compose + Nginx |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional)
- Git

### 1. Backend Setup (5 mins)

```bash
cd backend

# Copy environment template
cp .env.example .env

# Edit .env with Supabase credentials:
# SUPABASE_URL=your-project-url.supabase.co
# SUPABASE_KEY=your-anon-key
# REDIS_URL=redis://localhost:6379

# Install dependencies
pip install -r requirements.txt

# Start server
make run
# API ready at http://localhost:8000/docs
```

### 2. Database Setup (5 mins)

```bash
cd database

# Option A: Cloud Supabase (recommended)
# 1. Create project at https://supabase.com
# 2. Copy Project URL and API Key to backend/.env
# 3. Run migrations via Supabase SQL Editor
# 4. Run seed for college data

# Option B: Local Supabase (Docker)
docker run --rm -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 postgres:15
```

### 3. Website Setup (5 mins)

```bash
cd frontend/web

cp .env.example .env
# Edit: NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1

npm install
npm run dev
# Website ready at http://localhost:3000
```

### 4. Mobile App Setup (5 mins)

```bash
cd frontend/mobile

cp .env.example .env
# Edit: EXPO_PUBLIC_API_URL=http://YOUR_LOCAL_IP:8000/api/v1
# (Use actual IP for device testing, not localhost)

npm install
npm start
# Scan QR code with Expo Go app
```

### 5. Full Stack (Optional)

```bash
# From project root
docker-compose up -d

# Services:
# - Backend: http://localhost:8000
# - Redis: localhost:6379
# - Celery Worker & Beat: Running in containers
# - Flower (task monitor): http://localhost:5555
```

---

## 📚 Documentation

**Start here:**
- [docs/SETUP.md](docs/SETUP.md) — Detailed setup for each service
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — System design & data flows

**Reference:**
- [docs/API_REFERENCE.md](docs/API_REFERENCE.md) — All 50+ API endpoints
- [docs/MIGRATION.md](docs/MIGRATION.md) — File migration from old structure
- [backend/README.md](backend/README.md) — Backend-specific documentation
- [frontend/web/README.md](frontend/web/README.md) — Website-specific docs
- [frontend/mobile/README.md](frontend/mobile/README.md) — Mobile-specific docs
- [database/README.md](database/README.md) — Database & migrations

---

## 🎯 API Modules

Base URL: `http://localhost:8000/api/v1`

| Module | Status | Key Endpoints |
|--------|--------|---------------|
| **Auth** | ✅ Ready | send-otp, verify-otp, refresh, logout |
| **Users** | ✅ Ready | me, profile, update, follow, followers |
| **Feed** | ✅ Ready | posts, comments, likes, saves, highlights |
| **Events** | ✅ Ready | list, create, register, registrations |
| **Chat** | ✅ Ready | conversations, messages, send |
| **Payments** | ✅ Ready | create-order, verify |
| **Notifications** | ✅ Ready | list, read, subscribe |
| **Gamification** | ✅ Ready | leaderboard, points |
| **Media** | ✅ Ready | upload, delete |

**See [API_REFERENCE.md](docs/API_REFERENCE.md) for complete endpoint documentation.**

---

## 🔧 Development Commands

```bash
# Backend
cd backend
make run          # Start API server
make worker       # Start Celery worker
make beat         # Start Celery scheduler
make lint         # Check code style
make test         # Run tests

# Website
cd frontend/web
npm run dev       # Development server
npm run build     # Production build
npm run lint      # Check style

# Mobile
cd frontend/mobile
npm start         # Start Expo development server
npm run ios       # Run on iOS simulator
npm run android   # Run on Android emulator
```

---

## 🌍 Environment Variables

### Backend (`backend/.env`)
```env
# Database
SUPABASE_URL=your-project.supabase.co
SUPABASE_KEY=your-anon-key

# Redis
REDIS_URL=redis://localhost:6379

# Security
JWT_SECRET=your-secret-key-min-32-chars
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Payment
RAZORPAY_KEY=your-key
RAZORPAY_SECRET=your-secret

# Firebase
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_PRIVATE_KEY=your-key

# Environment
DEBUG=False
ENVIRONMENT=development
```

### Website (`frontend/web/.env.local`)
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_SUPABASE_URL=your-url
NEXT_PUBLIC_SUPABASE_KEY=your-key
```

### Mobile (`frontend/mobile/.env`)
```env
EXPO_PUBLIC_API_URL=http://192.168.1.X:8000/api/v1
EXPO_PUBLIC_SUPABASE_URL=your-url
EXPO_PUBLIC_SUPABASE_KEY=your-key
```

---

## 🐛 Troubleshooting

**Backend won't start?**
```bash
pip cache purge
pip install -r requirements.txt --force-reinstall
make run
```

**Supabase connection error?**
```bash
# Check if .env has correct credentials
cat backend/.env

# Test connection
python -c "from core.supabase_client import supabase; print('OK')"
```

**Frontend can't connect to API?**
```bash
# Verify backend is running
curl http://localhost:8000/docs

# Check CORS headers
curl -H "Origin: http://localhost:3000" http://localhost:8000/api/v1/health
```

**Mobile app connection issues?**
```bash
# Use actual IP, not localhost
ifconfig | grep inet   # Mac/Linux
ipconfig               # Windows

# Update EXPO_PUBLIC_API_URL with your IP
```

For more issues, see [docs/SETUP.md](docs/SETUP.md#troubleshooting).

---

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/amazing-feature`
2. Write code and test locally
3. Commit: `git commit -m 'Add amazing feature'`
4. Push: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📊 Project Status

### Phase 1: Foundation ✅ COMPLETE
- ✅ Backend API with 50+ endpoints
- ✅ Folder structure (backend, frontend/web, frontend/mobile, database)
- ✅ Database schema with RLS policies
- ✅ Authentication (OTP-based)
- ✅ Complete documentation

### Phase 2: Frontend
- 🔄 Website (Next.js scaffolding ready)
- 🔄 Mobile app (React Native scaffolding ready)

### Phase 3: Integration
- 🔄 Connect frontend to backend API
- 🔄 Real-time features (WebSocket)
- 🔄 Testing & QA

### Phase 4: Launch
- 🔄 Production deployment
- 🔄 Monitoring & scaling
- 🔄 User feedback & iterations

---

## 📱 Supported Platforms

| Platform | Status | Level |
|----------|--------|-------|
| Website (Chrome, Firefox, Safari) | ✅ | Desktop & Mobile responsive |
| iOS (via Expo) | ✅ | iOS 13+ |
| Android (via Expo) | ✅ | Android 7+ |

---

## 📞 Support & Resources

- 📖 **Docs:** [docs/](docs/)
- 🐛 **Issues:** Report via GitHub Issues
- 💬 **Chat:** Discord community (link coming soon)
- 📧 **Email:** dev@naami.local

---

## 📄 License

MIT License - Open source project

---

## 🙏 Credits

Built with ❤️ by the Naami community  
Powered by Supabase, FastAPI, Next.js, React Native, and Expo

---

**Ready to get started? Follow [docs/SETUP.md](docs/SETUP.md)** 🚀

---

**Version:** 1.0.0 (Beta)  
**Last Updated:** January 2024  
**Status:** Active Development
