# Explore Page API Endpoints

All endpoints are ready for the Explore screen website feature. Here's the complete breakdown:

## 🎠 Featured Carousel

**GET /events/explore/featured**
```
Query Parameters:
- limit: int (default: 10, max: 50)

Response:
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "title": "string",
      "cover_image_url": "url",
      "category": "string",
      "college_name": "string",
      "city": "string",
      "start_at": "datetime",
      "prize_pool": number,
      "is_sponsored": boolean,
      "promotion_priority": number
    }
  ]
}
```

## 🔍 Search

**GET /events/explore/search**
```
Query Parameters:
- q: string (required, min_length: 1, debounce: 300ms on frontend)
- category: string (optional)
- city: string (optional)
- date_from: string (optional, ISO format)
- date_to: string (optional, ISO format)
- is_paid: boolean (optional)
- is_online: boolean (optional)

Response:
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "title": "string",
      "type": "event|college|club",
      "cover_image_url": "url",
      "subtitle": "string" (college/club name)
    }
  ]
}
```

## 🏷 Category Filter Tabs

**GET /events/explore/categories**
```
No query parameters

Response:
{
  "success": true,
  "data": [
    {
      "id": "string",
      "name": "string",
      "icon": "url or null",
      "event_count": number
    }
  ]
}
```

**Alternative (existing endpoint):**
**GET /categories**
```
Same response format as above
```

## 📋 Event Cards Grid

**GET /events/explore/grid**
```
Query Parameters:
- page: int (default: 1)
- limit: int (default: 6, max: 50)
- category: string (optional, filter by category)
- search: string (optional, search in title/description)

Response:
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "title": "string",
      "cover_image_url": "url",
      "category": "string",
      "college_name": "string",
      "city": "string",
      "start_at": "datetime",
      "price": number or null,
      "is_paid": boolean,
      "registrations_count": number
    }
  ],
  "pagination": {
    "page": number,
    "limit": number,
    "total": number,
    "pages": number
  }
}
```

## 🏫 Colleges Near You

**GET /colleges/{college_id}/nearby**
```
Path Parameters:
- college_id: string (uuid)

Query Parameters:
- limit: int (default: 6, max: 20)

Response:
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "name": "string",
      "logo_url": "url",
      "city": "string",
      "state": "string",
      "upcoming_events_count": number
    }
  ],
  "location": {
    "city": "string",
    "state": "string"
  }
}
```

## 📡 Registration Endpoints

**POST /events/{event_id}/register**
```
Path Parameters:
- event_id: string (uuid)

Authentication: Required (JWT)

Response:
{
  "success": true,
  "data": {
    "id": "uuid",
    "event_id": "uuid",
    "user_id": "uuid",
    "status": "pending|approved",
    "registered_at": "datetime"
  },
  "message": "Registration pending|approved"
}
```

**GET /events/{event_id}/registration-status**
```
Path Parameters:
- event_id: string (uuid)

Authentication: Required (JWT)

Response:
{
  "event_id": "uuid",
  "user_id": "uuid",
  "is_registered": boolean,
  "status": "pending|approved|cancelled|null"
}
```

## 📊 Data Models

### EventCardResponse
```json
{
  "id": "uuid",
  "title": "string",
  "cover_image_url": "url or null",
  "category": "string",
  "college_name": "string or null",
  "city": "string or null",
  "start_at": "datetime",
  "price": "number or null",
  "is_paid": "boolean",
  "registrations_count": "number"
}
```

### FeaturedEventResponse
```json
{
  "id": "uuid",
  "title": "string",
  "cover_image_url": "url or null",
  "category": "string",
  "college_name": "string or null",
  "city": "string or null",
  "start_at": "datetime",
  "prize_pool": "number or null",
  "is_sponsored": "boolean",
  "promotion_priority": "number"
}
```

### CategoryWithCountResponse
```json
{
  "id": "string",
  "name": "string",
  "icon": "url or null",
  "event_count": "number"
}
```

### SearchResult
```json
{
  "id": "uuid",
  "title": "string",
  "type": "event|college|club",
  "cover_image_url": "url or null",
  "subtitle": "string or null"
}
```

## 🔧 Implementation Notes

1. **Search Debouncing**: Frontend should debounce search input by 300ms before calling the API
2. **Pagination**: Use page/limit for paginated endpoints
3. **Filtering**: All filter parameters are optional and work together
4. **Authentication**: Most endpoints don't require auth (great for discovery)
5. **Real-time Updates**: Event counts update automatically as new registrations happen
6. **Category Filtering**: Both by tag field and dedicated category filter
7. **Location-based**: Colleges returned are based on user's college location

## ✅ Status

All endpoints are implemented and ready to use!
