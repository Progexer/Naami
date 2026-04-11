# Migration Guide — From Old to New Structure

Moving from the old `apps/admin`, `apps/mobile`, `server`, `supabase` structure to the new organized structure.

---

## 📋 File Migration Map

### Backend

**From:** `server/` → **To:** `backend/`

```
server/
├── app/
│   ├── __init__.py        → backend/app/__init__.py
│   ├── main.py            → backend/app/main.py
│   ├── core/              → backend/app/core/
│   ├── models/            → backend/app/models/
│   ├── middleware/        → backend/app/middleware/
│   ├── modules/           → backend/app/modules/
│   └── workers/           → backend/app/workers/
├── requirements.txt       → backend/requirements.txt
├── Makefile              → backend/Makefile
├── pyproject.toml        → backend/pyproject.toml
├── .env                  → backend/.env
└── .env.example          → backend/.env.example

# NEW FILES TO CREATE:
└── README.md             (created)
```

**Action:** Simply rename/move `server/` folder to `backend/`

---

### Website (Next.js Admin)

**From:** `apps/admin/` → **To:** `frontend/web/`

```
apps/admin/
├── app/
│   ├── layout.tsx        → frontend/web/app/layout.tsx
│   ├── page.tsx          → frontend/web/app/page.tsx
│   ├── overview/         → frontend/web/app/overview/
│   ├── users/            → frontend/web/app/users/
│   ├── events/           → frontend/web/app/events/
│   ├── colleges/         → frontend/web/app/colleges/
│   └── reports/          → frontend/web/app/reports/
├── components/           → frontend/web/components/
├── lib/                  → frontend/web/lib/
├── next.config.js        → frontend/web/next.config.js
├── tailwind.config.js    → frontend/web/tailwind.config.js
├── package.json          → frontend/web/package.json
├── tsconfig.json         → frontend/web/tsconfig.json
└── .env.local           → frontend/web/.env.local

# NEW FILES TO CREATE:
├── README.md             (created)
├── .env.example          (created)
└── styles/              
    ├── globals.css
    ├── responsive.css
    └── theme.css
```

**Action:** Move `apps/admin/` → `frontend/web/`

---

### Mobile App (React Native)

**From:** `apps/mobile/` → **To:** `frontend/mobile/`

```
apps/mobile/
├── app/                  → frontend/mobile/app/
│   ├── index.tsx
│   ├── login.tsx
│   ├── otp.tsx
│   ├── signup.tsx
│   ├── (auth)/
│   ├── (tabs)/
│   ├── chat/
│   ├── event/
│   └── college/
├── components/           → frontend/mobile/components/
├── hooks/               → frontend/mobile/hooks/
├── store/               → frontend/mobile/store/
├── lib/                 → frontend/mobile/lib/
├── app.json             → frontend/mobile/app.json
├── babel.config.js      → frontend/mobile/babel.config.js
├── tailwind.config.js   → frontend/mobile/tailwind.config.js
├── package.json         → frontend/mobile/package.json
├── tsconfig.json        → frontend/mobile/tsconfig.json
└── .env                 → frontend/mobile/.env

# NEW FILES TO CREATE:
├── README.md             (created)
├── .env.example          (created)
└── assets/
    ├── fonts/
    ├── images/
    └── icons/
```

**Action:** Move `apps/mobile/` → `frontend/mobile/`

---

### Database (Supabase)

**From:** `supabase/` → **To:** `database/`

```
supabase/
├── migrations/           → database/migrations/
│   ├── 001_init_schema.sql
│   ├── 002_rls_policies.sql
│   ├── 003_functions_triggers.sql
│   ├── 004_recommendations.sql
│   └── 005_highlights_comments.sql
├── seed/                 → database/seed/
│   └── seed.sql
├── functions/            → database/functions/
│   ├── get_recommended_feed.sql
│   ├── auto_expire_highlights.sql
│   └── ...
└── config.toml          → database/config.toml

# NEW FILES TO CREATE:
└── README.md             (created)
```

**Action:** Move `supabase/` → `database/`

---

### Infrastructure

**From:** `infra/` → **To:** `infra/` (Keep as is)

```
infra/
├── Dockerfile           (update FROM paths)
├── docker-compose.yml   (update paths)
├── nginx.conf           (keep)
├── .github/
│   └── workflows/       (update paths in CI/CD)
└── README.md
```

**Action:** Update Dockerfile and docker-compose paths to reference new structure

---

## 🚀 Step-by-Step Migration

### 1. Create New Directory Structure

✅ **Already done** — All folders created!

### 2. Move Backend

```bash
# Option A: Copy then delete
cp -r server/* backend/
rm -rf server

# Option B: Rename
mv server backend
```

### 3. Move Website

```bash
mv apps/admin frontend/web
```

### 4. Move Mobile

```bash
mv apps/mobile frontend/mobile
```

### 5. Move Database

```bash
mv supabase database
```

### 6. Clean Up Old Structure

```bash
# Remove old apps folder
rm -rf apps

# Verify new structure
ls -la  # Should see: backend, frontend, database, infra, docs, README.md
```

### 7. Update Import Paths

In all files, update any references to the old structure:

**Backend:**
```python
# Old: from app.modules import router
# New: from app.modules import router (SAME - no change)
```

**Website:**
```typescript
// Old: import { api } from '../../lib/api'
// New: import { api } from '@/lib/api' (use @ alias - update tsconfig.json)
```

**Mobile:**
```typescript
// Update EXPO paths if any references exist
```

### 8. Update Docker Files

In `infra/Dockerfile`:

```dockerfile
# Old:
# COPY server/requirements.txt .

# New:
COPY backend/requirements.txt .
WORKDIR /app
COPY backend/app ./app
```

In `docker-compose.yml`:

```yaml
# Old:
# build:
#   context: ./server

# New:
build:
  context: ./backend
volumes:
  - ./backend:/app
```

### 9. Update CI/CD

In `.github/workflows/ci.yml`:

```yaml
# Old:
# working-directory: server

# New:
working-directory: backend
```

### 10. Verify Everything Works

```bash
# Backend
cd backend
pip install -r requirements.txt
make run  # Should start on port 8000

# Website
cd frontend/web
npm install
npm run dev  # Should start on port 3000

# Mobile
cd frontend/mobile
npm install
npm start  # Should show Expo QR code
```

---

## ✅ Verification Checklist

After migration, verify:

- [ ] `backend/app/main.py` exists
- [ ] `backend/requirements.txt` exists
- [ ] `frontend/web/app/page.tsx` exists
- [ ] `frontend/mobile/app/index.tsx` exists
- [ ] `database/migrations/` has all SQL files
- [ ] `infra/` files updated with new paths
- [ ] Backend starts on port 8000
- [ ] Website starts on port 3000
- [ ] Mobile Expo loads
- [ ] Database migrations run successfully
- [ ] Docker compose builds without errors

---

## 🔄 Git Workflow (if using version control)

```bash
# Create migration branch
git checkout -b chore/restructure-project

# After moving files
git add -A
git commit -m "chore: restructure project folders

- Move server → backend
- Move apps/admin → frontend/web
- Move apps/mobile → frontend/mobile
- Move supabase → database
- Update import paths and configs
- Add documentation"

git push origin chore/restructure-project

# Submit PR for review
```

---

## 📝 Environment Files

After migration, update your `.env` files:

**backend/.env** (was `server/.env`)
```
SUPABASE_URL=...
SUPABASE_KEY=...
REDIS_URL=...
```

**frontend/web/.env.local** (new location)
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_SUPABASE_URL=...
```

**frontend/mobile/.env** (moved location)
```
EXPO_PUBLIC_API_URL=http://localhost:8000/api/v1
EXPO_PUBLIC_SUPABASE_URL=...
```

---

## 🎉 Done!

Your project is now restructured with:
- Clear separation of concerns
- Single backend for web & mobile
- Easy to navigate
- Production-ready structure
- Scalable and maintainable

**Next:** Start building features with the organized structure! 🚀
