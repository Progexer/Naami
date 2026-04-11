# Architecture Overview

System design and component interactions for Naami platform.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Frontend Layer                         │
├─────────────────────────────────────────────────────────┤
│  Website (Next.js)        │    Mobile App (React Native) │
│  http://localhost:3000    │    Expo / iOS / Android      │
│  - Pages                  │    - Screens                 │
│  - Components             │    - Components              │
│  - TailwindCSS            │    - NativeWind              │
└───────────────┬───────────┴──────────────┬───────────────┘
                │                          │
                └──────────┬───────────────┘
                           │ API Calls (JSON)
                           │ http://localhost:8000/api/v1
                           ▼
┌──────────────────────────────────────────────────────────┐
│              Backend Layer (FastAPI)                      │
├──────────────────────────────────────────────────────────┤
│  Routers → Controllers → Services ↔ Database             │
│                                                           │
│  • /auth        → Auth service                           │
│  • /users       → User service                           │
│  • /events      → Event service                          │
│  • /feed        → Feed & recommendations                 │
│  • /chat        → Chat service                           │
│  • /highlights  → Stories service                        │
│  • /payments    → Payment service                        │
│  • /notifications → Notification service                 │
│  • /gamification  → Leaderboard & points                 │
└────────┬──────────────────────────────┬─────────────────┘
         │                              │
    ┌────▼─────┐                  ┌─────▼────────┐
    │Supabase  │                  │ Redis        │
    │PostgreSQL│                  │ Cache/Queue  │
    └──────────┘                  └──────────────┘
         │                              │
         └────────────┬─────────────────┘
                      │
              ┌───────▼────────┐
              │ Background Jobs │
              │ (Celery)       │
              └────────────────┘
```

---

## 📱 Data Flow

### 1. User Authentication

```
User
 │
 ├─ enters email
 ├─ requests OTP
 └─→ POST /auth/send-otp
      │
      ├─→ FastAPI Backend
      ├─→ Sends email via Celery task
      ├─→ Stores OTP in Supabase
      └─→ Returns success
 │
 ├─ receives email with OTP
 ├─ enters OTP
 └─→ POST /auth/verify-otp
      │
      ├─→ FastAPI Backend
      ├─→ Verifies OTP
      ├─→ Generates JWT token
      ├─→ Returns token & user data
      └─→ Frontend stores token locally
 │
 └─ Now authenticated → Can use other endpoints
```

### 2. Feed Display

```
User loads home page
 │
 └─→ GET /feed/posts
      │
      ├─→ FastAPI Backend
      ├─→ Fetches from recommendation engine
      ├─→ Queries Supabase for posts from followed accounts
      ├─→ Gets cached results from Redis (if available)
      ├─→ Returns personalized feed JSON
      │
      └─→ Frontend/Mobile app renders posts
           │
           ├─ Show author info
           ├─ Show post images
           ├─ Enable like/comment/save buttons
           └─ Handle interactions
```

### 3. Like a Post

```
User taps like button
 │
 └─→ POST /feed/posts/{id}/like (with auth token)
      │
      ├─→ FastAPI Backend
      ├─→ Verifies user is authenticated
      ├─→ Creates like record in Supabase
      ├─→ Updates post like_count
      ├─→ Invalidates Redis cache
      ├─→ Returns success
      │
      └─→ Frontend updates UI
           │
           └─ Like button changes color/state
```

### 4. Create Post with Images

```
User creates post with images
 │
 ├─ Uploads images
 └─→ POST /media/upload → Supabase Storage
      │
      ├─→ Returns image URLs
      │
      └─ Creates post
         └─→ POST /feed/posts
              │
              ├─→ FastAPI Backend
              ├─→ Parses mentions (@user) and hashtags (#tag)
              ├─→ Creates post in Supabase
              ├─→ Stores image URLs
              ├─→ Sends notifications to mentioned users (Celery)
              ├─→ Updates Redis cache
              └─→ Returns created post
              
              └─→ Frontend shows "Post created!"
```

### 5. Real-time Notifications

```
User receives notification
 │
 ├─→ Event triggers (e.g., someone likes post)
      │
      ├─→ Supabase data change
      ├─→ Triggers PostgreSQL function/webhook
      ├─→ Calls FastAPI endpoint
      ├─→ Creates notification in DB
      ├─→ Sends push via Firebase FCM (Celery task)
      │
      └─→ Phone receives push notification
           │
           ├─ User taps notification
           └─ App navigates to related content
```

---

## 🔌 API Layer (FastAPI)

### Request Flow

```
Request
  │
  ├─→ CORS Middleware (Allow/Deny origin)
  ├─→ Auth Middleware (Verify JWT token)
  ├─→ Rate Limit Middleware (Check quota)
  └─→ Router → Handler Function
       │
       ├─→ Validate request body (Pydantic)
       ├─→ Call Service layer
       │   └─→ Query Supabase
       │   └─→ Check Redis cache
       │   └─→ Execute business logic
       ├─→ Handle errors
       └─→ Return response (JSON)
            │
            └─→ Error Middleware
                └─→ Format error response
```

### Service Layer Pattern

```python
# router.py
@router.get("/posts")
async def get_posts(user_id):
    posts = await FeedService.get_posts(user_id)
    return posts

# service.py
class FeedService:
    @staticmethod
    async def get_posts(user_id):
        # Query database
        posts = supabase.table("feed_posts").select(...).execute()
        
        # Process data
        enriched_posts = [
            {**post, "is_liked": check_like(post.id, user_id)}
            for post in posts
        ]
        
        # Cache result
        redis.set(f"feed:{user_id}", enriched_posts, ex=3600)
        
        return enriched_posts
```

---

## 💾 Database Schema (Supabase/PostgreSQL)

### Core Tables

```sql
-- Users
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email TEXT UNIQUE,
  name TEXT,
  college_id UUID,
  skills TEXT[], -- ["React", "Python", "UI/UX"]
  points INTEGER,
  ...
);

-- Posts
CREATE TABLE feed_posts (
  id UUID PRIMARY KEY,
  creator_id UUID REFERENCES users,
  content TEXT,
  images TEXT[], -- URLs
  likes_count INTEGER,
  comments_count INTEGER,
  created_at TIMESTAMP
);

-- Likes
CREATE TABLE post_likes (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users,
  post_id UUID REFERENCES feed_posts,
  UNIQUE(user_id, post_id) -- One like per user per post
);

-- Comments
CREATE TABLE post_comments (
  id UUID PRIMARY KEY,
  post_id UUID REFERENCES feed_posts,
  user_id UUID REFERENCES users,
  text TEXT,
  created_at TIMESTAMP
);

-- Highlights (Stories)
CREATE TABLE highlights (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users,
  image_url TEXT,
  expires_at TIMESTAMP, -- Auto-expired after 24h
  created_at TIMESTAMP
);

-- Events
CREATE TABLE events (
  id UUID PRIMARY KEY,
  title TEXT,
  college_id UUID,
  category TEXT,
  start_date TIMESTAMP,
  registration_deadline TIMESTAMP,
  max_seats INTEGER,
  registered_count INTEGER,
  ...
);

-- Registrations
CREATE TABLE registrations (
  id UUID PRIMARY KEY,
  user_id UUID,
  event_id UUID,
  status TEXT, -- pending, approved, rejected
  UNIQUE(user_id, event_id)
);
```

### Row-Level Security (RLS)

All tables have policies:

```sql
-- Users can only see own email/phone
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own data"
  ON users FOR SELECT
  USING (id = auth.uid());

-- Posts are visible to everyone
CREATE POLICY "Posts are public"
  ON feed_posts FOR SELECT
  USING (true);

-- Users can only like if not already liked
CREATE POLICY "Can only like own posts"
  ON post_likes FOR INSERT
  WITH CHECK (user_id = auth.uid());
```

---

## 🔗 Integration Points

### 1. Frontend → Backend
- **Protocol:** HTTPS REST API
- **Auth:** JWT Bearer token
- **Base URL:** `/api/v1`
- **Client:** Axios wrapper in `lib/api.ts`

### 2. Backend → Supabase
- **Protocol:** HTTP REST API
- **Auth:** API Key (via env variable)
- **Client:** Official Supabase Python SDK

### 3. Backend → Redis
- **Protocol:** Redis protocol
- **Auth:** Password (if set)
- **Client:** Redis-py library
- **Use:** Caching, rate limiting, job queue

### 4. Backend → External APIs
- **Razorpay:** Payment processing
- **Firebase:** Push notifications
- **Email:** SMTP server

### 5. Background Jobs (Celery)
- **Broker:** Redis queue
- **Tasks:**
  - Send emails (OTP, confirmations)
  - Send push notifications
  - Process payments
  - Generate reports
  - Auto-expire highlights

---

## 📊 Performance Considerations

### Caching Strategy

```
Request for /feed/posts
  │
  ├─ Check Redis cache: feed:user_id
  │   └─ if FOUND: return cached data
  │   └─ if NOT FOUND: continue
  │
  ├─ Query Supabase
  ├─ Process data in memory
  ├─ Cache in Redis (60 seconds)
  └─ Return to client
```

### Database Indexing

```sql
-- Speed up common queries
CREATE INDEX idx_feed_posts_creator ON feed_posts(creator_id);
CREATE INDEX idx_feed_posts_created_at ON feed_posts(created_at DESC);
CREATE INDEX idx_highlights_user_expires ON highlights(user_id, expires_at);
CREATE INDEX idx_events_start_date ON events(start_date);
CREATE INDEX idx_registrations_user ON registrations(user_id);
```

### Rate Limiting

```python
# Prevent abuse
@router.get("/posts")
async def get_posts(
    current_user=Depends(RateLimit(calls=100, period=60))  # 100 calls/min
):
    ...
```

---

## 🔒 Security

### Authentication
- OTP sent via email
- JWT tokens (short-lived: 24h)
- Refresh tokens stored in HttpOnly cookies

### Authorization
- Row-Level Security (RLS) at database level
- Check user ownership before modify/delete
- Admin checks for admin endpoints

### Data Protection
- HTTPS TLS encryption
- Password hashing (bcrypt)
- Input validation (Pydantic)
- SQL injection prevention (parameterized queries)
- CORS policy enforcement

### API Security
- Rate limiting per user
- Request validation
- Error messages don't leak sensitive data
- Logging for audit trail

---

## 📈 Scalability

### Horizontal Scaling

```
Load Balancer
     │
     ├─→ FastAPI Instance 1
     ├─→ FastAPI Instance 2
     └─→ FastAPI Instance 3
     
All instances share:
├─ Supabase (managed by Supabase)
├─ Redis (managed separately)
└─ File storage (Supabase)
```

### Microservices Ready

```
# Future: Can split into separate services
├─ auth-service
├─ events-service
├─ feed-service
├─ chat-service
├─ payments-service
└─ notifications-service
```

---

## 🚀 Deployment

### Container Architecture

```
Docker Container (Dockerfile)
  ├─ Base Image: python:3.11
  ├─ Copy code
  ├─ Install dependencies
  ├─ Expose port 8000
  └─ CMD: uvicorn app.main:app --host 0.0.0.0

Docker Compose
  ├─ api (FastAPI)
  ├─ redis
  ├─ worker (Celery)
  ├─ beat (Celery Beat scheduler)
  └─ supabase (optional local)
```

---

## 🔄 Environment-Specific Configuration

### Development
```
- Auto-reload enabled
- Debug mode on
- Local Redis/Supabase
- Verbose logging
- CORS allows localhost:3000, localhost:8081
```

### Production
```
- Auto-reload disabled
- Debug mode off
- Cloud Supabase
- Structured logging
- CORS allows only production domain
- Rate limiting stricter
```

---

**Now you understand the complete system architecture!** 🎉
