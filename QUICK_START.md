# ✅ QUICK START CHECKLIST

**Status:** All files migrated and ready to run! ✅

---

## 🚀 Start Backend (FIRST - In Terminal 1)

```powershell
cd d:\naami\backend

# Create Python virtual environment
python -m venv venv

# Activate it
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run the backend
make run
```

**✅ Backend will start at:** http://localhost:8000  
**✅ API Docs at:** http://localhost:8000/docs

Check that you see:
```
Uvicorn running on http://0.0.0.0:8000
```

---

## 🌐 Start Website (SECOND - In Terminal 2)

```powershell
cd d:\naami\frontend\web

# Install dependencies
npm install

# Start development server
npm run dev
```

**✅ Website will start at:** http://localhost:3000

Check that you see:
```
ready - started server on http://localhost:3000
```

---

## 📱 Start Mobile (THIRD - In Terminal 3)

```powershell
cd d:\naami\frontend\mobile

# Install dependencies
npm install

# Start Expo
npm start
```

**✅ Expo will show a QR code**

**To test:**
- iOS: Press `i` for iOS Simulator
- Android: Press `a` for Android Emulator
- Physical Device: Scan QR code with Expo Go app

---

## 🎯 What You Should See

### Backend Terminal
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Website Terminal
```
ready - started server on http://localhost:3000
event - compiled client and server successfully
```

### Mobile Terminal
```
❤️  Metro waiting on exp://... (QR code shows)
```

---

## ✨ Next Steps

### 1. Test Backend
- Open browser: http://localhost:8000/docs
- You should see Swagger API documentation
- Try: POST `/api/v1/auth/send-otp` with email

### 2. Build Website
- Your pages go in: `frontend/web/app/`
- Your components go in: `frontend/web/components/`
- API client already configured in: `frontend/web/lib/api.ts`
- API calls will automatically hit: `http://localhost:8000/api/v1`

### 3. Build Mobile App
- Your screens go in: `frontend/mobile/app/`
- Your components go in: `frontend/mobile/components/`
- API client already configured in: `frontend/mobile/lib/api.ts`
- API calls will automatically hit: `http://localhost:8000/api/v1`

---

## 📂 Your Frontend Code Structure

### Next.js Website (`frontend/web/`)
```
frontend/web/
├── app/                    # Create your pages here
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Home page
│   ├── (auth)/            # Auth pages
│   ├── home/              # Feed page
│   ├── events/            # Events pages
│   └── profile/           # Profile pages
│
├── components/            # Create React components here
│   ├── common/            # Shared components
│   ├── home/              # Home-specific
│   ├── events/            # Events-specific
│   └── profile/           # Profile-specific
│
├── lib/
│   ├── api.ts             # Already configured ✅
│   └── supabase.ts        # Already configured ✅
│
└── store/                 # State management
    ├── authStore.ts
    ├── feedStore.ts
    └── userStore.ts
```

### React Native App (`frontend/mobile/`)
```
frontend/mobile/
├── app/                   # Create your screens here
│   ├── (auth)/            # Auth screens
│   ├── (tabs)/            # Tab navigation
│   ├── event/             # Event screens
│   └── profile/           # Profile screens
│
├── components/           # Create components here
│   ├── common/            # Shared components
│   ├── home/              # Home-specific
│   └── ...
│
├── lib/
│   ├── api.ts            # Already configured ✅
│   └── supabase.ts       # Already configured ✅
│
└── store/                # State management
    ├── authStore.ts
    ├── feedStore.ts
    └── userStore.ts
```

---

## 🔌 API Client Usage

Both web and mobile have the same API client pre-configured!

```typescript
// frontend/web/lib/api.ts or frontend/mobile/lib/api.ts
import api from '@/lib/api'

// Example: Send OTP
const response = await api.post('/auth/send-otp', {
  email: 'user@example.com'
})

// Example: Get feed
const posts = await api.get('/feed/posts')

// Example: Create post
const newPost = await api.post('/feed/posts', {
  content: 'Hello world!'
})

// Example: Like a post
const like = await api.post('/feed/posts/1/like')
```

**The API URL is automatically set to:** `http://localhost:8000/api/v1`

---

## 📚 Documentation

All your documentation is in:

- **HOW_TO_RUN.md** - This file
- **MIGRATION_SUMMARY.md** - What was migrated
- **PROJECT_STRUCTURE.md** - Complete folder tree
- **README.md** - Project overview
- **docs/SETUP.md** - Detailed setup
- **docs/API_REFERENCE.md** - All 50+ endpoints
- **docs/ARCHITECTURE.md** - System design
- **docs/QUICK_REFERENCE.md** - Commands

---

## 🆘 Troubleshooting

### Backend won't start?
```powershell
pip install -r requirements.txt --force-reinstall
pip install setuptools wheel
```

### npm install timeout?
```powershell
npm install --legacy-peer-deps
# or
npm install --force
```

### Port already in use?
```powershell
# Kill process on port 8000 (backend)
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or just use different port
make run  # tries next available port
```

### API giving 500 errors?
- Check backend terminal for error messages
- Verify `.env` has correct Supabase credentials
- Check network request in browser dev tools

---

## ⚡ Quick Commands

```powershell
# Backend
cd backend && make run          # Start API
cd backend && make test         # Run tests
cd backend && make lint         # Check code

# Website
cd frontend/web && npm run dev  # Start dev
cd frontend/web && npm run build  # Production build
cd frontend/web && npm run lint  # Check code

# Mobile
cd frontend/mobile && npm start # Start Expo
cd frontend/mobile && npm run ios # iOS
cd frontend/mobile && npm run android # Android

# Database (optional)
docker run -d -p 6379:6379 redis:7-alpine  # Redis for jobs
```

---

## ✅ Verification Checklist

Before you start building, verify:

- [ ] Backend starts: `cd backend && make run` ✅
- [ ] See "Application startup complete" message ✅
- [ ] Can open http://localhost:8000/docs ✅
- [ ] Website installs: `cd frontend/web && npm install` ✅
- [ ] Can start website: `npm run dev` ✅
- [ ] Website shows on http://localhost:3000 ✅
- [ ] Mobile installs: `cd frontend/mobile && npm install` ✅
- [ ] Can start mobile: `npm start` ✅
- [ ] Expo shows QR code ✅

---

## 📞 Need Help?

1. Check documentation files first (see above)
2. Look at backend logs for error messages
3. Check browser console (F12) for frontend errors
4. Verify all three services are running
5. Make sure ports 8000, 3000 are available

---

## 🎓 What to Build Next

### Website (Next.js)
1. Create login page (`app/(auth)/login/page.tsx`)
2. Create home/feed page (`app/home/page.tsx`)
3. Create components (Header, Sidebar, PostCard, etc)
4. Integrate with API using `lib/api.ts`

### Mobile (React Native)
1. Create login screen (`app/(auth)/login.tsx`)
2. Create home/feed screen (`app/(tabs)/feed.tsx`)
3. Create components (PostCard, Header, etc)
4. Integrate with API using `lib/api.ts`

**The API client is already configured!** You just need to build the UI.

---

## 🚀 You're Ready!

```
✅ Backend:   BUILT & READY TO RUN
✅ Website:   STRUCTURE READY FOR YOUR CODE
✅ Mobile:    STRUCTURE READY FOR YOUR CODE
✅ Database:  CONFIGURED & READY
✅ API Client: PRE-CONFIGURED & READY
✅ Docs:      COMPLETE & READY
```

**Open 3 terminals and run:**

Terminal 1:
```powershell
cd d:\naami\backend && make run
```

Terminal 2:
```powershell
cd d:\naami\frontend\web && npm install && npm run dev
```

Terminal 3:
```powershell
cd d:\naami\frontend\mobile && npm install && npm start
```

**Then start building your UI! 🎉**

---

**Questions?** Check the docs or run:
```powershell
cd d:\naami && cat HOW_TO_RUN.md
```

---

**Happy coding! 🚀**
