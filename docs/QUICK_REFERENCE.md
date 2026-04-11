# Quick Reference Guide

Essential commands and workflows for the Naami platform.

---

## ⚡ Start Here Commands

```bash
# 1. Backend (in terminal 1)
cd backend
make run

# 2. Website (in terminal 2)
cd frontend/web
npm run dev

# 3. Mobile (in terminal 3)
cd frontend/mobile
npm start
```

All three services now running locally:
- **Backend API:** http://localhost:8000/docs
- **Website:** http://localhost:3000
- **Mobile:** Scan QR code with Expo Go

---

## 🔧 Backend Commands

```bash
cd backend

# Development
make run              # Start uvicorn server on :8000
make worker           # Start Celery worker (another terminal)
make beat             # Start Celery scheduler (another terminal)

# Testing
make test             # Run pytest
make lint             # Check code with flake8/black
make format           # Auto-format code

# Database
make migrate          # Run pending migrations
make seed             # Load seed data

# Clean
make clean            # Remove cache files
```

---

## 🌐 Website Commands

```bash
cd frontend/web

# Development
npm run dev           # Start Next.js dev server on :3000
npm run build         # Production build
npm run start         # Start production server

# Tools
npm run lint          # ESLint check
npm run format        # Prettier format
npm run type-check    # TypeScript check
```

---

## 📱 Mobile Commands

```bash
cd frontend/mobile

# Development
npm start             # Start Expo dev server
npm run ios           # Run in iOS simulator
npm run android       # Run in Android emulator

# Build
eas build             # Build for deployment
eas submit            # Submit to app stores

# Tools
npm run lint          # ESLint check
npm run type-check    # TypeScript check
```

---

## 🗄️ Database Commands

```bash
cd database

# Migrations
supabase db pull      # Pull latest schema from cloud
supabase db push      # Push migrations to cloud

# Local testing
docker run -p 5432:5432 \
  -e POSTGRES_PASSWORD=postgres \
  postgres:15

# Connect to local DB
psql -h localhost -U postgres -d postgres
```

---

## �+++ Docker Setup

```bash
# All services at once
docker-compose up -d

# With build
docker-compose up -d --build

# Logs
docker-compose logs -f api      # Backend logs
docker-compose logs -f redis    # Redis logs
docker-compose logs -f worker   # Celery worker logs

# Stop everything
docker-compose down

# Cleanup
docker-compose down -v          # Remove volumes too
```

Services started:
- **api** → http://localhost:8000
- **redis** → localhost:6379
- **worker** → Background jobs
- **beat** → Scheduled tasks
- **flower** → http://localhost:5555

---

## 🔍 API Testing

### Using curl

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Get API docs
curl http://localhost:8000/docs

# Send OTP
curl -X POST http://localhost:8000/api/v1/auth/send-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com"}'

# Login with OTP
curl -X POST http://localhost:8000/api/v1/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","otp":"123456"}'

# Get user profile (with token)
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Using Postman

1. Import OpenAPI spec: `http://localhost:8000/openapi.json`
2. Set `{{base_url}}` variable to `http://localhost:8000/api/v1`
3. Set `{{token}}` variable after login

### Using Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Send OTP
resp = requests.post(f"{BASE_URL}/auth/send-otp", 
    json={"email": "test@example.com"})
print(resp.json())

# Login
resp = requests.post(f"{BASE_URL}/auth/verify-otp",
    json={"email": "test@example.com", "otp": "123456"})
token = resp.json()["access_token"]

# Get profile
resp = requests.get(f"{BASE_URL}/users/me",
    headers={"Authorization": f"Bearer {token}"})
print(resp.json())
```

---

## 🔑 Configuration

### Verify Environment Files Exist

```bash
# Backend
cat backend/.env
# Must have: SUPABASE_URL, SUPABASE_KEY, REDIS_URL, JWT_SECRET

# Website
cat frontend/web/.env.local
# Must have: NEXT_PUBLIC_API_URL

# Mobile
cat frontend/mobile/.env
# Must have: EXPO_PUBLIC_API_URL
```

### Update Environment Variables

```bash
# Backend
cd backend
nano .env           # Edit with nano
# or use your favorite editor

# Website
cd frontend/web
nano .env.local

# Mobile
cd frontend/mobile
nano .env

# Restart services after changes
```

---

## 📖 Documentation Quick Links

| Document | Purpose | Location |
|----------|---------|----------|
| Complete Setup | Step-by-step for all services | [docs/SETUP.md](../docs/SETUP.md) |
| API Reference | All 50+ endpoints | [docs/API_REFERENCE.md](../docs/API_REFERENCE.md) |
| Architecture | System design & flows | [docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md) |
| Migration Guide | File relocation mapping | [docs/MIGRATION.md](../docs/MIGRATION.md) |
| Backend Docs | Python/FastAPI specific | [backend/README.md](../backend/README.md) |
| Website Docs | Next.js specific | [frontend/web/README.md](../frontend/web/README.md) |
| Mobile Docs | React Native specific | [frontend/mobile/README.md](../frontend/mobile/README.md) |
| DB Docs | Migrations & schema | [database/README.md](../database/README.md) |

---

## 🎯 Common Workflows

### Adding a New API Endpoint

1. **Create model** → `backend/app/models/feature.py`

```python
from pydantic import BaseModel

class MyRequest(BaseModel):
    field1: str
    field2: int

class MyResponse(BaseModel):
    id: str
    field1: str
```

2. **Create service** → `backend/app/modules/feature/service.py`

```python
class FeatureService:
    @staticmethod
    async def do_something(data: MyRequest, user_id: str):
        # Query database
        # Process data
        # Return response
        pass
```

3. **Create route** → `backend/app/modules/feature/router.py`

```python
from fastapi import APIRouter, Depends
from core.security import get_current_user

router = APIRouter(prefix="/feature", tags=["feature"])

@router.post("/endpoint")
async def my_endpoint(
    request: MyRequest,
    current_user=Depends(get_current_user)
):
    result = await FeatureService.do_something(request, current_user.id)
    return result
```

4. Add route to main app → `backend/app/main.py`

```python
from modules.feature.router import router as feature_router
app.include_router(feature_router, prefix="/api/v1")
```

5. Test → Hit endpoint in Postman or curl

### Frontend Page with API Integration

1. **Create page** → `frontend/web/app/feature/page.tsx`

```typescript
'use client'
import { useEffect, useState } from 'react'
import { api } from '@/lib/api'

export default function FeaturePage() {
  const [data, setData] = useState(null)
  
  useEffect(() => {
    api.get('/feature/endpoint').then(res => 
      setData(res.data)
    )
  }, [])
  
  return <div>{/* render data */}</div>
}
```

2. **Add navigation** → Update app layout or navbar
3. **Test** → Navigate to page, check console for API calls

### Mobile Screen with API Integration

1. **Create screen** → `frontend/mobile/app/(tabs)/feature.tsx`

```typescript
import { useEffect, useState } from 'react'
import { View, Text } from 'react-native'
import { api } from '@/lib/api'

export default function FeatureScreen() {
  const [data, setData] = useState(null)
  
  useEffect(() => {
    api.get('/feature/endpoint').then(res => 
      setData(res.data)
    ).catch(err => console.error(err))
  }, [])
  
  return (
    <View>
      <Text>{data ? 'Loaded' : 'Loading...'}</Text>
    </View>
  )
}
```

---

## 🐛 Common Issues

### Backend: ModuleNotFoundError

```bash
# Solution
pip install -r requirements.txt --force-reinstall
make run
```

### Website: API 404 errors

```bash
# Check NEXT_PUBLIC_API_URL
echo $NEXT_PUBLIC_API_URL

# Restart development server
npm run dev
```

### Mobile: Can't connect to backend

```bash
# Use actual IP, not localhost
ipconfig                # Windows
ifconfig | grep inet    # Mac

# Update EXPO_PUBLIC_API_URL in .env
EXPO_PUBLIC_API_URL=http://192.168.1.X:8000/api/v1
```

### Supabase connection error

```bash
# Check credentials
cat backend/.env | grep SUPABASE

# Test manually
python -c "
from core.supabase_client import supabase
print(supabase.table('users').select().execute())
"
```

---

## 📊 Performance Tips

### Database
- Use indexes on frequently queried columns
- Batch queries when possible
- Implement Redis caching for heavy operations

### Backend
- Use `async/await` for I/O operations
- Cache cold responses in Redis
- Use connection pooling for DB

### Frontend
- Code split large bundles
- Lazy load components
- Cache API responses with React Query or SWR

### Mobile
- Use React Native optimization tools
- Test on real devices before features
- Monitor app size and performance

---

## 🚀 Deployment Checklist

Before deploying to production:

- [ ] All env variables set correctly
- [ ] Database migrations run successfully
- [ ] Backend tests pass (`make test`)
- [ ] Frontend builds without errors (`npm run build`)
- [ ] Mobile builds generated (`eas build`)
- [ ] API endpoints tested in production
- [ ] CORS configured for production domains
- [ ] Rate limiting enabled
- [ ] Error monitoring set up (Sentry, etc)
- [ ] Database backups configured
- [ ] SSL certificate installed
- [ ] CDN configured for static assets
- [ ] Logs aggregation set up

---

## 📞 Support

Need help?

1. **Check docs:** Start with [docs/SETUP.md](../docs/SETUP.md)
2. **Search issues:** Look for similar problems
3. **Create issue:** Document your problem clearly
4. **Ask in chat:** Describe your setup and error message

---

## 🎓 Learning Resources

- **FastAPI:** https://fastapi.tiangolo.com
- **Next.js:** https://nextjs.org/docs
- **React Native:** https://reactnative.dev
- **Supabase:** https://supabase.com/docs
- **Pydantic:** https://docs.pydantic.dev

---

**Last Updated:** January 2024  
**For latest updates, see README.md**
