# 🚀 How to Run Naami - Complete Guide

Your project is now fully migrated and ready to run! Here's everything you need to know.

---

## ✅ What Just Happened

All your files have been migrated to the new organized structure:

```
✅ Backend:        server/app/ → backend/app/  (with .env already configured)
✅ Website:        apps/admin/ → frontend/web/  (Next.js) (with .env ready)
✅ Mobile:         apps/mobile/ → frontend/mobile/  (Expo) (with .env ready)
✅ Database:       supabase/ → database/  (migrations, seed, functions)
✅ Configuration:  .env files copied and updated for each service
```

---

## 🎯 Tech Stack Clarification

You mentioned "MER stack" - Here's your actual tech stack:

| Layer | Technology |
|-------|-----------|
| **Backend** | FastAPI (Python) - ✅ READY |
| **Website Frontend** | Next.js 14 + React 18 + TailwindCSS - ✅ READY FOR YOUR CODE |
| **Mobile Frontend** | React Native + Expo - ✅ READY FOR YOUR CODE |
| **Database** | Supabase (PostgreSQL) - ✅ CONFIGURED |
| **Cache** | Redis - ✅ READY |
| **Job Queue** | Celery + Redis - ✅ READY |

**Not using:** MongoDB, Express, traditional Node.js. Using FastAPI instead. ✅

---

## 🏃 Quick Start (3 Terminals)

Open 3 PowerShell terminals and run these commands:

### Terminal 1 - Backend API

```powershell
cd d:\naami\backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
make run
```

✅ Backend will start at: **http://localhost:8000**  
📖 API Docs at: **http://localhost:8000/docs**

### Terminal 2 - Website Frontend

```powershell
cd d:\naami\frontend\web
npm install
npm run dev
```

✅ Website will start at: **http://localhost:3000**

### Terminal 3 - Mobile App (Requires Node)

```powershell
cd d:\naami\frontend\mobile
npm install
npm start
```

✅ Mobile will show Expo QR code - scan with Expo Go app on your phone

---

## 🔧 First Time Setup (Only Do Once)

### Step 1: Install Python Packages for Backend

```powershell
cd d:\naami\backend
python -m venv venv                # Create virtual environment
venv\Scripts\Activate.ps1           # Activate it
pip install -r requirements.txt     # Install dependencies
```

### Step 2: Install Node Packages for Website & Mobile

```powershell
# Website
cd d:\naami\frontend\web
npm install

# Mobile
cd d:\naami\frontend\mobile
npm install
```

### Step 3: Install Redis (Optional but Recommended)

For background jobs, install Redis locally or use Docker:

```powershell
# Option A: Using Docker (recommended)
docker run -d -p 6379:6379 redis:7-alpine

# Option B: Download from https://github.com/microsoftarchive/redis/releases
```

---

## 📂 Frontend Setup Guide - Next.js Only

For your **Next.js website** (`frontend/web/`), here's the structure ready for your frontend code:

```
frontend/web/
├── app/                           # Next.js 14 App Router
│   ├── layout.tsx                 # Root layout (header, layout)
│   ├── page.tsx                   # Home page
│   ├── (auth)/                    # Auth routes
│   │   ├── login/page.tsx         # Login page
│   │   └── signup/page.tsx        # Signup page (if needed)
│   ├── home/
│   │   └── page.tsx               # Home/feed page
│   ├── events/
│   │   ├── page.tsx               # Events list page
│   │   └── [id]/page.tsx          # Event detail page
│   ├── profile/
│   │   ├── page.tsx               # User profile page
│   │   └── [id]/page.tsx          # Other user profile
│   ├── messaging/
│   │   ├── page.tsx               # Chat list page
│   │   └── [userId]/page.tsx      # Chat with specific user
│   └── admin/                     # Admin pages (if needed)
│       ├── page.tsx               # Admin dashboard
│       └── users/page.tsx         # User management
│
├── components/
│   ├── common/                    # Reusable components
│   │   ├── Header.tsx             # Navigation header
│   │   ├── Sidebar.tsx            # Left sidebar
│   │   ├── Button.tsx             # Button component
│   │   ├── Card.tsx               # Card component
│   │   ├── Modal.tsx              # Modal component
│   │   └── Navbar.tsx             # Top navigation
│   │
│   ├── home/                      # Home page specific
│   │   ├── PostFeed.tsx           # Posts feed component
│   │   ├── PostCard.tsx           # Single post card
│   │   ├── CreatePost.tsx         # Create post form
│   │   ├── HighlightsFeed.tsx     # Stories/highlights
│   │   ├── SuggestedUsers.tsx     # Suggested accounts
│   │   ├── TrendingEvents.tsx     # Trending events
│   │   └── Comments.tsx           # Comments section
│   │
│   ├── events/                    # Events page specific
│   │   ├── EventCard.tsx          # Event card
│   │   ├── EventList.tsx          # Events list
│   │   ├── EventDetail.tsx        # Event detail page
│   │   ├── EventRegistration.tsx  # Registration form
│   │   ├── EventFilter.tsx        # Filter sidebar
│   │   └── EventMap.tsx           # Location map
│   │
│   ├── profile/                   # Profile page specific
│   │   ├── ProfileCard.tsx        # Profile header
│   │   ├── ProfileTabs.tsx        # Posts/About tabs
│   │   ├── FollowButton.tsx       # Follow/Unfollow
│   │   └── EditProfile.tsx        # Edit profile form
│   │
│   └── messaging/                 # Chat page specific
│       ├── ChatList.tsx           # Conversations list
│       ├── ChatWindow.tsx         # Chat window
│       ├── MessageInput.tsx       # Message input form
│       └── MessageBubble.tsx      # Message display
│
├── lib/
│   ├── api.ts                     # API client wrapper (Axios)
│   ├── supabase.ts                # Supabase client
│   ├── utils.ts                   # Utility functions
│   ├── constants.ts               # Constants
│   ├── hooks.ts                   # Custom React hooks
│   └── types.ts                   # TypeScript types
│
├── store/                         # State Management (Zustand)
│   ├── authStore.ts               # Authentication state
│   ├── feedStore.ts               # Feed/posts state
│   ├── userStore.ts               # User data state
│   ├── uiStore.ts                 # UI state (modals, etc)
│   └── index.ts                   # Export all stores
│
├── styles/
│   ├── globals.css                # Global styles
│   └── variables.css              # CSS variables/theme
│
├── public/                        # Static files
│   ├── images/
│   ├── icons/
│   └── fonts/
│
├── package.json
├── tsconfig.json
├── next.config.js
├── tailwind.config.ts
├── .env.local                     # ✅ CONFIGURED with API URL
└── README.md
```

### When Your Next.js Frontend is Ready:

1. **Place your React components** in `frontend/web/components/`
2. **Create your pages** in `frontend/web/app/`
3. **Update your store** in `frontend/web/store/` as needed
4. **API calls use `lib/api.ts`** - already configured to hit `http://localhost:8000/api/v1`
5. **Supabase client in `lib/supabase.ts`** - uses credentials from `.env.local`

---

## 📱 Mobile Setup - React Native with Expo

For your **React Native mobile app** (`frontend/mobile/`):

```
frontend/mobile/
├── app/
│   ├── index.tsx                  # Home/entry point
│   ├── (auth)/
│   │   ├── login.tsx              # Login screen
│   │   ├── signup.tsx             # Signup screen
│   │   └── otp.tsx                # OTP verification
│   ├── (tabs)/
│   │   ├── feed.tsx               # Feed/home tab
│   │   ├── events.tsx             # Events tab
│   │   ├── create.tsx             # Create post tab
│   │   ├── messaging.tsx          # Chat tab
│   │   └── profile.tsx            # Profile tab
│   ├── event/[id].tsx             # Event detail
│   └── profile/[id].tsx           # User profile
│
├── components/
│   ├── common/                    # Reusable
│   │   ├── Button.tsx
│   │   ├── Card.tsx
│   │   ├── Avatar.tsx
│   │   └── Badge.tsx
│   │
│   └── home/
│       ├── PostCard.tsx
│       ├── HighlightRow.tsx
│       └── StoryBar.tsx
│
├── hooks/
│   ├── useAuth.ts                 # Auth state hook
│   ├── useFeed.ts                 # Feed hook
│   ├── useRealtime.ts             # WebSocket hook
│   └── useFetch.ts                # Data fetching hook
│
├── lib/
│   ├── api.ts                     # API client (same as web)
│   ├── supabase.ts                # Supabase client
│   └── utils.ts                   # Utilities
│
├── store/
│   ├── authStore.ts
│   ├── feedStore.ts
│   └── index.ts
│
├── assets/
│   ├── images/
│   ├── icons/
│   └── fonts/
│
├── app.json                       # Expo config
├── babel.config.js
├── tailwind.config.js
├── package.json
├── tsconfig.json
├── .env                           # ✅ CONFIGURED
└── README.md
```

---

## 🔌 API Connection

**Good news:** Your API client is already configured!

### For Website (Next.js):

File: `frontend/web/lib/api.ts`

```typescript
import axios from 'axios'

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

export default api
```

**Usage in your React components:**

```typescript
import api from '@/lib/api'

// Login
const response = await api.post('/auth/send-otp', { email })

// Get feed
const posts = await api.get('/feed/posts')

// Create post
const newPost = await api.post('/feed/posts', { content })
```

### For Mobile (React Native):

Same API client at `frontend/mobile/lib/api.ts` - works identically!

---

## 📊 Testing the Setup

### Test Backend API

```powershell
# In any terminal:
curl http://localhost:8000/docs

# You should see Swagger API documentation
```

### Test Website

```powershell
# Visit in browser:
http://localhost:3000
```

### Test Mobile

```powershell
# Terminal shows QR code
# Scan with Expo Go app (iOS or Android)
```

---

## 🚨 Troubleshooting

### Backend won't start?

```powershell
cd d:\naami\backend

# Clear cache
Remove-Item -Path app/__pycache__ -Recurse -Force
Remove-Item -Path *.pyc -Force

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Try again
make run
```

### Website/Mobile npm install timeout?

```powershell
npm install --legacy-peer-deps
# or
npm install --force
```

### API returns 500 error?

```powershell
# Check backend logs in terminal
# Look for error messages
# Verify .env has correct SUPABASE_URL and SUPABASE_ANON_KEY
```

### Can't connect from mobile to backend?

Mobile uses `localhost` by default. For **physical device testing**, update `.env`:

```powershell
cd d:\naami\frontend\mobile

# Get your machine's IP:
ipconfig | findstr IPv4

# Update EXPO_PUBLIC_API_URL
# EXPO_PUBLIC_API_URL=http://192.168.1.X:8000/api/v1  <- use your IP
```

---

## 📋 Full Stack Commands Reference

```powershell
# BACKEND

cd d:\naami\backend

# Start server
make run

# Run tests
make test

# Format code
make format

# Redis (optional, for background jobs)
docker run -d -p 6379:6379 redis:7-alpine

# Celery worker (for background jobs)
make worker        # In separate terminal

# Celery beat (for scheduled tasks)
make beat          # In separate terminal


# WEBSITE (Next.js)

cd d:\naami\frontend\web

# Development
npm run dev

# Production build
npm run build

# Production start
npm start

# Linting
npm run lint


# MOBILE (React Native)

cd d:\naami\frontend\mobile

# Development
npm start

# iOS simulator
npm run ios

# Android emulator
npm run android

# Build for EAS
eas build
```

---

## 📚 Where Documentation Lives

- **Setup & Installation:** [docs/SETUP.md](docs/SETUP.md)
- **All API Endpoints:** [docs/API_REFERENCE.md](docs/API_REFERENCE.md)
- **System Architecture:** [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **Quick Commands:** [docs/QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)
- **File Migration Guide:** [docs/MIGRATION.md](docs/MIGRATION.md)

---

## ✨ You're All Set!

Your project is now:

✅ Fully migrated to organized structure  
✅ Ready to run backend  
✅ Ready for your Next.js website code  
✅ Ready for your React Native mobile code  
✅ Documentation complete  
✅ Environment variables configured  

**Next Steps:**

1. **Terminal 1:** Run backend with `make run`
2. **Terminal 2:** Run website with `npm run dev`
3. **Terminal 3:** Run mobile with `npm start`
4. **Start building** your frontend components!

---

**Questions?** Check the documentation files or review `docs/` folder.

**Let's build! 🚀**
