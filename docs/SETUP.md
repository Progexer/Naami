# Setup Instructions

Complete setup guide for all services.

## Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **npm or yarn**
- **Docker & Docker Compose** (optional)
- **Supabase account** (https://supabase.com)

---

## 1️⃣ Backend Setup (FastAPI)

```bash
cd backend
```

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Configure Environment
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_key
REDIS_URL=redis://localhost:6379
JWT_SECRET=your_super_secret_key
```

### Start Backend
```bash
# Development with auto-reload
make run

# Or manually:
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

✅ API runs on `http://localhost:8000`
📖 Docs at `http://localhost:8000/docs`

---

## 2️⃣ Database Setup (Supabase)

### Option A: Cloud Supabase

1. Go to https://supabase.com and create project
2. Copy project URL and API key
3. In Supabase SQL Editor, run migrations in order:
   ```
   database/migrations/001_init_schema.sql
   database/migrations/002_rls_policies.sql
   database/migrations/003_functions_triggers.sql
   database/migrations/004_recommendations.sql
   database/migrations/005_highlights_comments.sql
   database/seed/seed.sql
   ```

### Option B: Local Supabase

```bash
# Install Supabase CLI
npm install -g supabase

# Start local instance
supabase start

# Run migrations
supabase migration up

# Seed data
supabase db seed supabase/seed/seed.sql
```

✅ Supabase Studio at `http://localhost:54323`

---

## 3️⃣ Redis Setup

### Option A: Docker
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

### Option B: Local Installation
- **Windows:** https://github.com/microsoftarchive/redis/releases
- **Mac:** `brew install redis`
- **Linux:** `sudo apt-get install redis-server`

```bash
redis-server
```

✅ Redis runs on `localhost:6379`

---

## 4️⃣ Website Setup (Next.js)

```bash
cd frontend/web
```

### Install Dependencies
```bash
npm install
```

### Configure Environment
```bash
cp .env.example .env.local
```

Edit `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_key
```

### Start Development
```bash
npm run dev
```

✅ Website runs on `http://localhost:3000`

### Build for Production
```bash
npm run build
npm start
```

---

## 5️⃣ Mobile App Setup (React Native/Expo)

```bash
cd frontend/mobile
```

### Install Dependencies
```bash
npm install
```

### Configure Environment
```bash
cp .env.example .env
```

Edit `.env`:
```
EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1
EXPO_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
EXPO_PUBLIC_SUPABASE_ANON_KEY=your_supabase_key
```

### Start Dev Server
```bash
npm start
```

### Run on Device
- **iOS:** `npm run ios`
- **Android:** `npm run android`
- **Web (browser):** `npm run web`

✅ Scan QR code with Expo app on phone

---

## 🐳 Docker Setup (All Services)

Run everything with Docker:

```bash
docker-compose up
```

This starts:
- **Backend** (FastAPI): http://localhost:8000
- **Website** (Next.js): http://localhost:3000
- **Redis**: localhost:6379
- **Supabase**: http://localhost:54321

---

## ✅ Verification Checklist

After setup, verify everything works:

### Backend
- [ ] `curl http://localhost:8000/docs` returns Swagger UI
- [ ] `curl http://localhost:8000/api/v1/events` returns events

### Website
- [ ] Load `http://localhost:3000` in browser
- [ ] Can see home page
- [ ] API calls work (check browser console)

### Mobile
- [ ] QR code scans successfully
- [ ] App loads on phone
- [ ] Can navigate between screens

### Database
- [ ] Supabase tables exist
- [ ] RLS policies are enabled
- [ ] Sample data loaded

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check port 8000 is free
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Reinstall dependencies
rm -rf venv
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Redis connection error
```bash
# Verify Redis is running
redis-cli ping  # Should return PONG

# Check Redis port
netstat -ano | findstr :6379
```

### Website won't load
```bash
# Clear Next.js cache
rm -rf .next
npm run dev
```

### Supabase sync issues
```bash
# Reset local Supabase
supabase db reset

# Or: Re-run migrations manually
supabase migration up --skip-seed
```

---

## 📝 Common Commands

| Command | Description |
|---------|------------|
| `make run` | Start backend |
| `npm run dev` | Start website |
| `npm start` | Start mobile |
| `docker-compose up` | Start all services |
| `supabase migration up` | Run DB migrations |
| `supabase db reset` | Reset database |
| `pytest` | Run backend tests |
| `npm test` | Run frontend tests |

---

## 🚀 Next Steps

1. ✅ Backend running? Start building features
2. ✅ Website running? Build UI components
3. ✅ Mobile running? Test on phone
4. ✅ DB running? Query data

---

## 📚 Additional Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Next.js Docs](https://nextjs.org/docs)
- [React Native Docs](https://reactnative.dev/)
- [Supabase Docs](https://supabase.com/docs)
- [Expo Docs](https://docs.expo.dev/)

---

**Need help?** Check backend/README.md, frontend/web/README.md, or frontend/mobile/README.md for specific setup issues.
