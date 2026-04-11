# API Reference

Complete list of all FastAPI endpoints for the Naami platform.

---

## 🔐 Authentication Endpoints

### 1. Request OTP
**Endpoint:** `POST /api/v1/auth/send-otp`

```json
Request:
{
  "email": "user@example.com"
}

Response (200):
{
  "message": "OTP sent to email",
  "email": "user@example.com"
}

Response (400):
{
  "detail": "Invalid email format"
}
```

### 2. Verify OTP & Login
**Endpoint:** `POST /api/v1/auth/verify-otp`

```json
Request:
{
  "email": "user@example.com",
  "otp": "123456"
}

Response (200):
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "r_token_...",
  "user": {
    "id": "uuid-...",
    "email": "user@example.com",
    "name": "John Doe",
    "college_id": "uuid-..."
  }
}

Response (401):
{
  "detail": "Invalid OTP"
}
```

### 3. Refresh Token
**Endpoint:** `POST /api/v1/auth/refresh`

```json
Request:
{
  "refresh_token": "r_token_..."
}

Response (200):
{
  "access_token": "new_token_...",
  "expires_in": 86400
}
```

### 4. Logout
**Endpoint:** `POST /api/v1/auth/logout`

**Auth Required:** Yes (Bearer token)

```json
Response (200):
{
  "message": "Logged out successfully"
}
```

---

## 👤 User Endpoints

### 1. Get Current User Profile
**Endpoint:** `GET /api/v1/users/me`

**Auth Required:** Yes

```json
Response (200):
{
  "id": "uuid-...",
  "email": "user@example.com",
  "name": "John Doe",
  "avatar_url": "https://...",
  "bio": "Software engineer | Tech enthusiast",
  "college": {
    "id": "uuid-...",
    "name": "IIT Delhi",
    "location": "New Delhi"
  },
  "skills": ["React", "Python", "UI/UX"],
  "points": 250,
  "followers_count": 45,
  "following_count": 120,
  "posts_count": 8,
  "created_at": "2024-01-15T10:30:00Z"
}
```

### 2. Get User Profile by ID
**Endpoint:** `GET /api/v1/users/{user_id}`

**Auth Required:** No

```json
Response (200):
{
  "id": "uuid-...",
  "name": "John Doe",
  "avatar_url": "https://...",
  "bio": "Software engineer...",
  "college": {...},
  "skills": [...],
  "points": 250,
  "followers_count": 45,
  "following_count": 120,
  "posts_count": 8,
  "is_following": false  // from current user's perspective
}
```

### 3. Update Profile
**Endpoint:** `PUT /api/v1/users/me`

**Auth Required:** Yes

```json
Request:
{
  "name": "John Doe Updated",
  "bio": "New bio text",
  "avatar_url": "https://new-avatar.jpg",
  "skills": ["React", "Python", "Node.js"]
}

Response (200):
{
  "id": "uuid-...",
  "name": "John Doe Updated",
  ...updated fields...
}
```

### 4. Get Suggested Users
**Endpoint:** `GET /api/v1/users/suggestions?limit=10`

**Auth Required:** Yes

```json
Response (200):
{
  "suggestions": [
    {
      "id": "uuid-...",
      "name": "Jane Smith",
      "avatar_url": "https://...",
      "bio": "Product designer",
      "mutual_connections": 3,
      "is_following": false
    },
    ...
  ]
}
```

### 5. Follow User
**Endpoint:** `POST /api/v1/users/{user_id}/follow`

**Auth Required:** Yes

```json
Request:
{}

Response (200):
{
  "message": "Successfully followed",
  "user_id": "uuid-...",
  "is_following": true
}
```

### 6. Unfollow User
**Endpoint:** `DELETE /api/v1/users/{user_id}/follow`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Successfully unfollowed",
  "is_following": false
}
```

### 7. Get User's Followers
**Endpoint:** `GET /api/v1/users/{user_id}/followers?limit=20&offset=0`

**Auth Required:** No

```json
Response (200):
{
  "followers": [
    {
      "id": "uuid-...",
      "name": "Follower Name",
      "avatar_url": "https://...",
      "is_following": true
    }
  ],
  "total": 100
}
```

### 8. Get User's Following
**Endpoint:** `GET /api/v1/users/{user_id}/following?limit=20&offset=0`

**Auth Required:** No

```json
Response (200):
{
  "following": [
    {
      "id": "uuid-...",
      "name": "Following User",
      "avatar_url": "https://...",
      "mutual_followers": 5
    }
  ],
  "total": 120
}
```

---

## 📰 Feed & Posts Endpoints

### 1. Get Feed
**Endpoint:** `GET /api/v1/feed/posts?limit=20&offset=0`

**Auth Required:** Yes

```json
Response (200):
{
  "posts": [
    {
      "id": "uuid-...",
      "content": "Just launched a new project!",
      "author": {
        "id": "uuid-...",
        "name": "John Doe",
        "avatar_url": "https://...",
        "college": "IIT Delhi"
      },
      "images": ["https://...", "https://..."],
      "likes_count": 42,
      "comments_count": 5,
      "saves_count": 3,
      "is_liked": false,
      "is_saved": false,
      "created_at": "2024-01-20T15:30:00Z"
    }
  ],
  "has_more": true
}
```

### 2. Create Post
**Endpoint:** `POST /api/v1/feed/posts`

**Auth Required:** Yes

```json
Request:
{
  "content": "Check out my new project! #coding #react",
  "images": ["https://...", "https://..."],
  "mentions": ["@john.doe", "@jane.smith"],
  "event_id": "uuid-..." // optional
}

Response (201):
{
  "id": "uuid-...",
  "content": "Check out my new project! #coding #react",
  "author": {...},
  "images": [...],
  "likes_count": 0,
  "comments_count": 0,
  "created_at": "2024-01-20T15:30:00Z"
}
```

### 3. Get Post Details
**Endpoint:** `GET /api/v1/feed/posts/{post_id}`

**Auth Required:** No

```json
Response (200):
{
  "id": "uuid-...",
  "content": "...",
  "author": {...},
  "images": [...],
  "likes_count": 42,
  "comments_count": 5,
  "saves_count": 3,
  "is_liked": false,
  "is_saved": false,
  "created_at": "2024-01-20T15:30:00Z"
}
```

### 4. Delete Post
**Endpoint:** `DELETE /api/v1/feed/posts/{post_id}`

**Auth Required:** Yes (must be post creator)

```json
Response (200):
{
  "message": "Post deleted successfully"
}
```

### 5. Like Post
**Endpoint:** `POST /api/v1/feed/posts/{post_id}/like`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Post liked",
  "likes_count": 43,
  "is_liked": true
}

Response (409):
{
  "detail": "Already liked"
}
```

### 6. Unlike Post
**Endpoint:** `DELETE /api/v1/feed/posts/{post_id}/like`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Post unliked",
  "likes_count": 42,
  "is_liked": false
}
```

### 7. Save Post
**Endpoint:** `POST /api/v1/feed/posts/{post_id}/save`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Post saved",
  "is_saved": true
}
```

### 8. Unsave Post
**Endpoint:** `DELETE /api/v1/feed/posts/{post_id}/save`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Post unsaved",
  "is_saved": false
}
```

---

## 💬 Comments Endpoints

### 1. Get Post Comments
**Endpoint:** `GET /api/v1/feed/posts/{post_id}/comments?limit=20&offset=0`

**Auth Required:** No

```json
Response (200):
{
  "comments": [
    {
      "id": "uuid-...",
      "text": "Great post!",
      "author": {
        "id": "uuid-...",
        "name": "Jane Smith",
        "avatar_url": "https://..."
      },
      "likes_count": 2,
      "is_liked": false,
      "created_at": "2024-01-20T16:00:00Z"
    }
  ],
  "total": 5
}
```

### 2. Add Comment
**Endpoint:** `POST /api/v1/feed/posts/{post_id}/comments`

**Auth Required:** Yes

```json
Request:
{
  "text": "Amazing work! 🎉",
  "mentions": ["@post.creator"] // optional
}

Response (201):
{
  "id": "uuid-...",
  "text": "Amazing work! 🎉",
  "author": {...},
  "likes_count": 0,
  "is_liked": false,
  "created_at": "2024-01-20T16:00:00Z"
}
```

### 3. Edit Comment
**Endpoint:** `PUT /api/v1/feed/comments/{comment_id}`

**Auth Required:** Yes (must be comment creator)

```json
Request:
{
  "text": "Updated comment text"
}

Response (200):
{
  "id": "uuid-...",
  "text": "Updated comment text",
  "updated_at": "2024-01-20T16:05:00Z"
}
```

### 4. Delete Comment
**Endpoint:** `DELETE /api/v1/feed/comments/{comment_id}`

**Auth Required:** Yes (must be comment creator)

```json
Response (200):
{
  "message": "Comment deleted"
}
```

### 5. Like Comment
**Endpoint:** `POST /api/v1/feed/comments/{comment_id}/like`

**Auth Required:** Yes

```json
Response (200):
{
  "is_liked": true,
  "likes_count": 3
}
```

---

## 🎆 Highlights (Stories) Endpoints

### 1. Get Highlights Feed
**Endpoint:** `GET /api/v1/feed/highlights?limit=20`

**Auth Required:** Yes

```json
Response (200):
{
  "highlights": [
    {
      "user": {
        "id": "uuid-...",
        "name": "John Doe",
        "avatar_url": "https://..."
      },
      "stories": [
        {
          "id": "uuid-...",
          "image_url": "https://...",
          "is_seen": false,
          "created_at": "2024-01-20T10:00:00Z",
          "expires_at": "2024-01-21T10:00:00Z"
        }
      ],
      "unseen_count": 2
    }
  ]
}
```

### 2. Get User's Highlights
**Endpoint:** `GET /api/v1/feed/highlights/{user_id}`

**Auth Required:** No

```json
Response (200):
{
  "user": {...},
  "highlights": [
    {
      "id": "uuid-...",
      "image_url": "https://...",
      "is_seen": true,
      "created_at": "2024-01-20T10:00:00Z"
    }
  ]
}
```

### 3. Create Highlight (Story)
**Endpoint:** `POST /api/v1/feed/highlights`

**Auth Required:** Yes

```json
Request:
{
  "image_url": "https://...",
  "duration": 3600  // expires in 1 hour (optional, default 86400 = 24h)
}

Response (201):
{
  "id": "uuid-...",
  "user_id": "uuid-...",
  "image_url": "https://...",
  "created_at": "2024-01-20T10:00:00Z",
  "expires_at": "2024-01-21T10:00:00Z"
}
```

### 4. Mark Highlight as Seen
**Endpoint:** `PATCH /api/v1/feed/highlights/{highlight_id}/seen`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Marked as seen",
  "is_seen": true
}
```

### 5. Delete Highlight
**Endpoint:** `DELETE /api/v1/feed/highlights/{highlight_id}`

**Auth Required:** Yes (must be highlight creator)

```json
Response (200):
{
  "message": "Highlight deleted"
}
```

---

## 🎉 Events Endpoints

### 1. List Events
**Endpoint:** `GET /api/v1/events?category=tech&college_id=uuid&limit=20&offset=0`

**Auth Required:** No

**Query Parameters:**
- `category`: Filter by category (tech, sports, cultural, etc.)
- `college_id`: Filter by college
- `upcoming`: boolean (true for upcoming, false for past)

```json
Response (200):
{
  "events": [
    {
      "id": "uuid-...",
      "title": "Web Development Workshop",
      "description": "Learn React and Next.js",
      "college": {
        "id": "uuid-...",
        "name": "IIT Delhi"
      },
      "category": "tech",
      "start_date": "2024-02-15T10:00:00Z",
      "end_date": "2024-02-15T17:00:00Z",
      "location": "Conference Hall A",
      "max_seats": 100,
      "registered_count": 45,
      "image_url": "https://...",
      "is_registered": false
    }
  ],
  "total": 150
}
```

### 2. Get Event Details
**Endpoint:** `GET /api/v1/events/{event_id}`

**Auth Required:** No

```json
Response (200):
{
  "id": "uuid-...",
  "title": "Web Development Workshop",
  "description": "Detailed description...",
  "organizer": {
    "id": "uuid-...",
    "name": "Tech Club",
    "avatar_url": "https://..."
  },
  "college": {...},
  "category": "tech",
  "start_date": "2024-02-15T10:00:00Z",
  "end_date": "2024-02-15T17:00:00Z",
  "location": "Conference Hall A",
  "max_seats": 100,
  "registered_count": 45,
  "registration_deadline": "2024-02-14T23:59:59Z",
  "image_url": "https://...",
  "agenda": [...],
  "speakers": [...],
  "is_registered": false,
  "registration_status": null
}
```

### 3. Create Event
**Endpoint:** `POST /api/v1/events`

**Auth Required:** Yes (club admin)

```json
Request:
{
  "title": "Web Development Workshop",
  "description": "Learn React...",
  "category": "tech",
  "start_date": "2024-02-15T10:00:00Z",
  "end_date": "2024-02-15T17:00:00Z",
  "location": "Conference Hall",
  "max_seats": 100,
  "registration_deadline": "2024-02-14T23:59:59Z",
  "image_url": "https://...",
  "college_id": "uuid-..."
}

Response (201):
{
  "id": "uuid-...",
  ...created event...
}
```

### 4. Register for Event
**Endpoint:** `POST /api/v1/events/{event_id}/register`

**Auth Required:** Yes

```json
Request:
{}

Response (201):
{
  "message": "Successfully registered",
  "registration_id": "uuid-...",
  "status": "approved"
}

Response (400):
{
  "detail": "Event is full"
}
```

### 5. Cancel Registration
**Endpoint:** `DELETE /api/v1/events/{event_id}/register`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Registration cancelled"
}
```

### 6. Get Event Registrations
**Endpoint:** `GET /api/v1/events/{event_id}/registrations`

**Auth Required:** Yes (event organizer)

```json
Response (200):
{
  "registrations": [
    {
      "id": "uuid-...",
      "user": {
        "id": "uuid-...",
        "name": "John Doe",
        "email": "john@example.com"
      },
      "status": "approved",
      "registered_at": "2024-02-01T10:00:00Z"
    }
  ],
  "total": 45
}
```

---

## 💰 Payments Endpoints

### 1. Create Payment Order
**Endpoint:** `POST /api/v1/payments/order`

**Auth Required:** Yes

```json
Request:
{
  "amount": 5000,  // in paise (₹50)
  "description": "Event registration",
  "event_id": "uuid-..." // optional
}

Response (201):
{
  "order_id": "order_1234567890",
  "amount": 5000,
  "currency": "INR",
  "razorpay_key": "rzp_live_xxxxx"
}
```

### 2. Verify Payment
**Endpoint:** `POST /api/v1/payments/verify`

**Auth Required:** Yes

```json
Request:
{
  "order_id": "order_1234567890",
  "razorpay_payment_id": "pay_1234567890",
  "razorpay_signature": "signature_hash"
}

Response (200):
{
  "message": "Payment verified",
  "status": "success"
}

Response (400):
{
  "detail": "Payment verification failed"
}
```

### 3. Get Payment History
**Endpoint:** `GET /api/v1/payments/history?limit=20`

**Auth Required:** Yes

```json
Response (200):
{
  "payments": [
    {
      "id": "uuid-...",
      "amount": 5000,
      "description": "Event registration",
      "status": "success",
      "created_at": "2024-01-20T10:00:00Z"
    }
  ],
  "total": 5
}
```

---

## 💬 Chat Endpoints

### 1. Get Conversations
**Endpoint:** `GET /api/v1/chat/conversations?limit=20`

**Auth Required:** Yes

```json
Response (200):
{
  "conversations": [
    {
      "id": "uuid-...",
      "participant": {
        "id": "uuid-...",
        "name": "Jane Smith",
        "avatar_url": "https://..."
      },
      "last_message": "See you tomorrow!",
      "last_message_at": "2024-01-20T15:30:00Z",
      "unread_count": 2
    }
  ]
}
```

### 2. Get Messages
**Endpoint:** `GET /api/v1/chat/conversations/{user_id}/messages?limit=50&offset=0`

**Auth Required:** Yes

```json
Response (200):
{
  "messages": [
    {
      "id": "uuid-...",
      "sender_id": "uuid-...",
      "text": "Hey! How are you?",
      "created_at": "2024-01-20T15:00:00Z",
      "is_read": true
    }
  ]
}
```

### 3. Send Message
**Endpoint:** `POST /api/v1/chat/conversations/{user_id}/messages`

**Auth Required:** Yes

```json
Request:
{
  "text": "Hey! How are you?",
  "attachments": [] // optional
}

Response (201):
{
  "id": "uuid-...",
  "text": "Hey! How are you?",
  "created_at": "2024-01-20T15:00:00Z"
}
```

### 4. Mark as Read
**Endpoint:** `PATCH /api/v1/chat/conversations/{user_id}/read`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "Marked as read"
}
```

---

## 🏆 Gamification Endpoints

### 1. Get User Points & Leaderboard Position
**Endpoint:** `GET /api/v1/gamification/points`

**Auth Required:** Yes

```json
Response (200):
{
  "total_points": 1250,
  "level": 5,
  "rank": 42,
  "next_level_points": 500,
  "points_breakdown": {
    "posts": 200,
    "comments": 150,
    "likes": 400,
    "follows": 300,
    "events": 200
  }
}
```

### 2. Get Global Leaderboard
**Endpoint:** `GET /api/v1/gamification/leaderboard?limit=20&period=monthly`

**Auth Required:** No

**Query Parameters:**
- `period`: weekly, monthly, quarterly, yearly

```json
Response (200):
{
  "leaderboard": [
    {
      "rank": 1,
      "user": {
        "id": "uuid-...",
        "name": "Top User",
        "avatar_url": "https://..."
      },
      "points": 5000,
      "level": 10
    }
  ],
  "current_user_rank": 42
}
```

### 3. Get College Leaderboard
**Endpoint:** `GET /api/v1/gamification/leaderboard/college/{college_id}?limit=20`

**Auth Required:** No

```json
Response (200):
{
  "college": "IIT Delhi",
  "leaderboard": [...]
}
```

---

## 📱 Media Endpoints

### 1. Upload Image
**Endpoint:** `POST /api/v1/media/upload`

**Auth Required:** Yes

**Content-Type:** multipart/form-data

```javascript
const formData = new FormData();
formData.append('file', imageFile);

fetch('/api/v1/media/upload', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer token...'
  },
  body: formData
});
```

```json
Response (201):
{
  "url": "https://supabase.../storage/v1/.../image.jpg",
  "filename": "image.jpg",
  "size": 102400
}
```

### 2. Delete Image
**Endpoint:** `DELETE /api/v1/media/{file_path}`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "File deleted"
}
```

---

## 🔔 Notifications Endpoints

### 1. Get Notifications
**Endpoint:** `GET /api/v1/notifications?limit=20&unread_only=false`

**Auth Required:** Yes

```json
Response (200):
{
  "notifications": [
    {
      "id": "uuid-...",
      "type": "like",  // like, comment, follow, event_update
      "actor": {
        "id": "uuid-...",
        "name": "Jane Smith"
      },
      "message": "Jane liked your post",
      "related_id": "post-uuid",
      "is_read": false,
      "created_at": "2024-01-20T15:30:00Z"
    }
  ],
  "unread_count": 5
}
```

### 2. Mark Notification as Read
**Endpoint:** `PATCH /api/v1/notifications/{notification_id}/read`

**Auth Required:** Yes

```json
Response (200):
{
  "is_read": true
}
```

### 3. Mark All as Read
**Endpoint:** `PATCH /api/v1/notifications/read-all`

**Auth Required:** Yes

```json
Response (200):
{
  "message": "All notifications marked as read"
}
```

---

## ⚠️ Error Responses

All endpoints may return these errors:

```json
// 400 Bad Request
{
  "detail": "Invalid request data"
}

// 401 Unauthorized
{
  "detail": "Unauthorized - invalid or expired token"
}

// 403 Forbidden
{
  "detail": "Forbidden - no permission"
}

// 404 Not Found
{
  "detail": "Resource not found"
}

// 409 Conflict
{
  "detail": "Conflict - resource already exists"
}

// 422 Unprocessable Entity
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address"
    }
  ]
}

// 429 Too Many Requests
{
  "detail": "Rate limit exceeded"
}

// 500 Internal Server Error
{
  "detail": "Internal server error"
}
```

---

## 🔑 Authentication Header

All requests requiring authentication must include:

```
Authorization: Bearer <access_token>
```

Example:
```javascript
fetch('/api/v1/users/me', {
  headers: {
    'Authorization': 'Bearer eyJhbGciOiJIUzI1NiI...'
  }
});
```

---

## 📊 Pagination

Endpoints supporting pagination use `limit` and `offset` query parameters:

```
GET /api/v1/events?limit=20&offset=0

limit: Number of items to return (default: 20, max: 100)
offset: Number of items to skip (default: 0)

Response includes:
{
  "data": [...],
  "total": 150,
  "limit": 20,
  "offset": 0,
  "has_more": true
}
```

---

**API Version:** v1  
**Last Updated:** January 2024  
**Status:** Active & Under Development
