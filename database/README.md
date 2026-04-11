# Database — Supabase (PostgreSQL)

Database schema, migrations, and seed data for Naami.

## Setup

```bash
# Install Supabase CLI
npm install -g supabase

# Login
supabase login

# Link to your project
supabase link --project-ref xxxxx

# Run migrations
supabase migration up

# Seed sample data
supabase db seed supabase/seed/seed.sql
```

## Project Structure

```
database/
├── migrations/    # PostgreSQL migration files
│   ├── 001_init_schema.sql
│   ├── 002_rls_policies.sql
│   ├── 003_functions_triggers.sql
│   ├── 004_recommendations.sql
│   └── 005_highlights_comments.sql
├── seed/         # Sample data
│   └── seed.sql
├── functions/    # PostgreSQL stored procedures
└── config.toml   # Supabase config
```

## Database Schema

**Main Tables:**
- `users` — User profiles
- `colleges` — College info
- `clubs` — Club info
- `events` — Event listings
- `feed_posts` — Social feed posts
- `post_comments` — Comments on posts
- `highlights` — Instagram-style stories
- `highlight_views` — Story view tracking
- `chat_messages` — Chat messages
- `registrations` — Event registrations
- `payments` — Payment records
- `notifications` — User notifications

## Row-Level Security (RLS)

All tables have RLS policies enabled for:
- User data isolation
- Content visibility rules
- Admin operations

## Stored Procedures

- `get_recommended_feed()` — Personalized feed recommendation
- `get_trending_events()` — Trending events query
- `auto_expire_highlights()` — Auto-expire stories after 24h

## Local Development

Run Supabase locally:

```bash
supabase start
```

Supabase Studio opens at http://localhost:54323

## Reset Database

```bash
supabase db reset
```

This runs all migrations and seeds fresh data.
