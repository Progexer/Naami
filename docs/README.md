# Documentation Index

Complete guide to all documentation files in the Naami project.

---

## 📖 Main Documentation

### [README.md](../README.md) ⭐ **START HERE**
**Purpose:** Project overview, quick start, tech stack  
**Content:**
- What is Naami?
- Project structure overview
- 5-minute setup for each service
- Tech stack details
- Common issues & solutions
- 50+ API endpoints overview
- Supported platforms

**Read if:** You're new to the project or getting started

---

### [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
**Purpose:** Commands, workflows, common tasks  
**Content:**
- Essential commands for all services
- API testing examples (curl, Python, Postman)
- Common workflows (new endpoint, new page, new screen)
- Database setup commands
- Docker commands
- Performance tips
- Deployment checklist

**Read if:** You need commands now or adding features

---

## 🔧 Setup & Installation

### [SETUP.md](SETUP.md) ⭐ **BEST FOR SETUP**
**Purpose:** Detailed step-by-step setup guide  
**Content:**
- Prerequisites (250+ lines)
- Backend setup with dependency management
- Database setup (local vs cloud)
- Redis setup for caching
- Website setup with environment variables
- Mobile app setup with IP configuration
- Docker Compose for full stack
- 10-point verification checklist
- Troubleshooting section

**Read if:** Setting up for the first time or debugging setup issues

---

### [MIGRATION.md](MIGRATION.md)
**Purpose:** Migrate from old project structure to new structure  
**Content:**
- Old vs new folder comparison
- File-by-file migration mapping
- Backend migration (server → backend)
- Website migration (apps/admin → frontend/web)
- Mobile migration (apps/mobile → frontend/mobile)
- Database migration (supabase → database)
- Infrastructure updates
- 10-step migration process
- Verification checklist

**Read if:** Migrating from old project structure or understanding the reorganization

---

## 🏗️ Architecture & Design

### [ARCHITECTURE.md](ARCHITECTURE.md) ⭐ **BEST FOR UNDERSTANDING SYSTEM**
**Purpose:** System design and how components interact  
**Content:**
- Complete system architecture diagram
- Data flow for 5 key features (auth, feed, notifications, etc)
- API layer request flow
- Service layer pattern examples
- Database schema with key tables
- Row-Level Security (RLS) policies
- Integration points between services
- Performance considerations
- Caching strategy
- Database indexing strategy
- Security measures
- Scalability options

**Read if:** Understanding how the system works or designing new features

---

## 📡 API Documentation

### [API_REFERENCE.md](API_REFERENCE.md) ⭐ **BEST FOR API DEVELOPMENT**
**Purpose:** Complete documentation of all API endpoints  
**Content:**
- 50+ endpoints organized by module
- Request/response examples for each
- Authentication requirements
- Query parameters and filters
- Error responses (400, 401, 403, 404, 429, 500)
- Pagination pattern
- Authorization header format
- Error handling examples

**Modules covered:**
- Authentication (4 endpoints)
- Users (8 endpoints)
- Feed & Posts (8 endpoints)
- Comments (5 endpoints)
- Highlights/Stories (5 endpoints)
- Events (6 endpoints)
- Payments (3 endpoints)
- Chat (4 endpoints)
- Gamification (3 endpoints)
- Media (2 endpoints)
- Notifications (3 endpoints)

**Read if:** Building frontend, writing API consumers, or integrating endpoints

---

## 📱 Service-Specific Documentation

### [backend/README.md](../backend/README.md)
**Purpose:** Backend-specific setup and development  
**Content:**
- Python version requirements
- Dependencies and why they're needed
- Project structure explanation
- Available endpoints summary
- Common make commands
- Database migrations
- Setting up external services (Razorpay, Firebase)
- Running tests
- Deploy instructions

**Read if:** Working on backend, debugging API issues, or deploying

---

### [frontend/web/README.md](../frontend/web/README.md)
**Purpose:** Website-specific setup and development  
**Content:**
- Next.js 14 App Router setup
- Dependencies (React 18, TailwindCSS, Zustand, Axios)
- Project structure explanation
- Key pages and components
- API integration example
- Environment variables
- Running development server
- Building for production
- Deployment to Vercel

**Read if:** Building website features, debugging Next.js issues

---

### [frontend/mobile/README.md](../frontend/mobile/README.md)
**Purpose:** Mobile app-specific setup and development  
**Content:**
- React Native + Expo setup
- Project structure (Expo Router navigation)
- Screen list and their purposes
- Custom hooks (useAuth, useFeed)
- API integration pattern
- State management with Zustand
- Environment variables
- Running in emulator
- Building for iOS/Android
- Deploying to App Stores

**Read if:** Building mobile features, debugging React Native issues, or deploying app

---

### [database/README.md](../database/README.md)
**Purpose:** Database setup and migrations  
**Content:**
- Supabase console setup (cloud vs local)
- Migration running commands
- Key tables overview
- Row-Level Security (RLS) explanation
- Stored procedures
- Backup and recovery
- Performance optimization

**Read if:** Working with database, managing data, or understanding schema

---

## 📊 Directory Structure Reference

```
docs/
├── README.md               # You are here (index)
├── QUICK_REFERENCE.md     # Commands & common tasks
├── SETUP.md               # Step-by-step setup (250+ lines)
├── MIGRATION.md           # Old → new structure
├── ARCHITECTURE.md        # System design & flows
└── API_REFERENCE.md       # All 50+ endpoints

../
├── README.md              # Project overview
├── docker-compose.yml     # Multi-service setup
├── RESTRUCTURE_PLAN.md    # Restructuring details
│
├── backend/               # FastAPI server
│   └── README.md          # Backend-specific docs
│
├── frontend/
│   ├── web/               # Next.js website
│   │   └── README.md      # Website-specific docs
│   └── mobile/            # React Native app
│       └── README.md      # Mobile-specific docs
│
└── database/              # Supabase PostgreSQL
    └── README.md          # Database-specific docs
```

---

## 🎯 How to Use This Documentation

### I'm brand new to the project
1. Start with [README.md](../README.md) — 10 min read
2. Read [SETUP.md](SETUP.md) — follow step by step
3. Read [ARCHITECTURE.md](ARCHITECTURE.md) — understand the design
4. Keep [QUICK_REFERENCE.md](QUICK_REFERENCE.md) open for commands

### I'm setting up the project
1. Go to [SETUP.md](SETUP.md) — follow exact steps
2. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for docker commands
3. Check [backend/README.md](../backend/README.md) for backend-specific setup
4. Check service-specific READMEs (web, mobile)

### I'm building a new feature
1. Check [ARCHITECTURE.md](ARCHITECTURE.md) — understand data flow
2. Read [API_REFERENCE.md](API_REFERENCE.md) — see similar endpoints
3. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md) — find workflow section
4. Check service-specific README for that layer

### I'm fixing a bug
1. Use [QUICK_REFERENCE.md](QUICK_REFERENCE.md) — common issues section
2. Check [SETUP.md](SETUP.md) — troubleshooting section
3. Read [ARCHITECTURE.md](ARCHITECTURE.md) — understand data flow
4. Check service logs in [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

### I'm integrating API endpoints
1. Read [API_REFERENCE.md](API_REFERENCE.md) — all endpoint docs
2. Check [ARCHITECTURE.md](ARCHITECTURE.md) — API layer section
3. Look at examples in [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
4. Check service-specific README for implementation

### I'm deploying to production
1. Check [QUICK_REFERENCE.md](QUICK_REFERENCE.md) — deployment checklist
2. Read service-specific README for deployment instructions
3. Check [SETUP.md](SETUP.md) — environment variables
4. Review [ARCHITECTURE.md](ARCHITECTURE.md) — security section

---

## 📋 Content Quick Lookup

### Finding a specific command?
→ [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

### Need to set up backend?
→ [backend/README.md](../backend/README.md)

### Understand API response format?
→ [API_REFERENCE.md](API_REFERENCE.md)

### How does data flow in the system?
→ [ARCHITECTURE.md](ARCHITECTURE.md)

### Docker not working?
→ [SETUP.md](SETUP.md#troubleshooting)

### Need all endpoints list?
→ [API_REFERENCE.md](API_REFERENCE.md)

### Project structure confusion?
→ [MIGRATION.md](MIGRATION.md)

### Frontend integration help?
→ [frontend/web/README.md](../frontend/web/README.md) & [API_REFERENCE.md](API_REFERENCE.md)

### Mobile app development?
→ [frontend/mobile/README.md](../frontend/mobile/README.md) & [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 📈 Documentation Stats

| Document | Lines | Focus |
|----------|-------|-------|
| [README.md](../README.md) | 400+ | Overview, quick start |
| [SETUP.md](SETUP.md) | 250+ | Detailed setup instructions |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 350+ | System design |
| [API_REFERENCE.md](API_REFERENCE.md) | 600+ | Complete API docs |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | 250+ | Commands & workflows |
| [MIGRATION.md](MIGRATION.md) | 200+ | Structure migration |
| [backend/README.md](../backend/README.md) | 150+ | Backend-specific |
| [frontend/web/README.md](../frontend/web/README.md) | 150+ | Website-specific |
| [frontend/mobile/README.md](../frontend/mobile/README.md) | 150+ | Mobile-specific |
| [database/README.md](../database/README.md) | 150+ | Database-specific |

**Total:** 2700+ lines of comprehensive documentation

---

## ✅ Verification

To check all documentation is properly set up:

```bash
# Check all doc files exist
ls -la docs/

# Check main README
cat README.md | head -20

# Check SETUP guide exists
ls docs/SETUP.md

# Check API reference exists
ls docs/API_REFERENCE.md

# Count documentation lines
wc -l docs/*.md README.md
```

---

## 🔄 Documentation Updates

As the project evolves:

1. **After adding new endpoints:** Update [API_REFERENCE.md](API_REFERENCE.md)
2. **After changing architecture:** Update [ARCHITECTURE.md](ARCHITECTURE.md)
3. **After adding new services:** Create service-specific README
4. **After new setup requirement:** Update [SETUP.md](SETUP.md)
5. **After new common task:** Add to [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

---

## 📞 Questions About Documentation?

- **Missing something?** Create an issue
- **Unclear explanation?** Suggest clarification
- **Outdated info?** Report it immediately
- **Need more examples?** Request in issues

---

## 🎓 Learning Path

**Beginner (Getting Started)**
1. [README.md](../README.md) — 10 min
2. [SETUP.md](SETUP.md) — 30 min
3. [QUICK_REFERENCE.md](QUICK_REFERENCE.md) — 10 min

**Intermediate (Building Features)**
1. [ARCHITECTURE.md](ARCHITECTURE.md) — 20 min
2. [API_REFERENCE.md](API_REFERENCE.md) — 30 min
3. Service-specific README — 15 min

**Advanced (System Design)**
1. [ARCHITECTURE.md](ARCHITECTURE.md) — Deep dive — 60 min
2. Code review of existing modules — 60 min
3. Performance and security sections — 30 min

---

**Last Updated:** January 2024  
**Status:** Complete  
**Coverage:** 100% of project

---

**Remember:** When in doubt, check docs first! 📚
