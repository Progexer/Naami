-- ============================================================
-- Naami — Full Schema Migration
-- Run this in Supabase SQL Editor or via: supabase db push
-- ============================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- for fast text search

-- ============================================================
-- COLLEGES
-- ============================================================
CREATE TABLE IF NOT EXISTS colleges (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name        TEXT NOT NULL,
    logo_url    TEXT,
    bio         TEXT,
    city        TEXT,
    state       TEXT,
    website     TEXT,
    followers_count INT DEFAULT 0,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    updated_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_colleges_name ON colleges USING GIN (name gin_trgm_ops);
CREATE INDEX idx_colleges_state ON colleges (state);

-- ============================================================
-- USERS (mirrors Supabase Auth users)
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email           TEXT NOT NULL UNIQUE,
    name            TEXT NOT NULL,
    username        TEXT NOT NULL UNIQUE,
    college_id      UUID REFERENCES colleges(id),
    course          TEXT,
    phone           TEXT,
    avatar_url      TEXT,
    bio             TEXT,
    is_verified     BOOLEAN DEFAULT TRUE,
    is_banned       BOOLEAN DEFAULT FALSE,
    fcm_token       TEXT,
    rating          DECIMAL(3,2) DEFAULT 0.0,
    events_hosted   INT DEFAULT 0,
    events_attended INT DEFAULT 0,
    points          INT DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- CLUBS
-- ============================================================
CREATE TABLE IF NOT EXISTS clubs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    college_id      UUID NOT NULL REFERENCES colleges(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    description     TEXT,
    avatar_url      TEXT,
    category        TEXT CHECK (category IN ('tech','cultural','sports','academic','other')),
    followers_count INT DEFAULT 0,
    events_count    INT DEFAULT 0,
    created_by      UUID NOT NULL REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_clubs_college ON clubs (college_id);

-- ============================================================
-- EVENTS
-- ============================================================
CREATE TABLE IF NOT EXISTS events (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title               TEXT NOT NULL,
    description         TEXT,
    college_id          UUID REFERENCES colleges(id),
    club_id             UUID REFERENCES clubs(id),
    created_by          UUID NOT NULL REFERENCES users(id),
    category            TEXT DEFAULT 'other' CHECK (category IN ('tech','cultural','sports','academic','other')),
    status              TEXT DEFAULT 'published' CHECK (status IN ('draft','published','cancelled','completed')),
    venue               TEXT,
    start_date          TIMESTAMPTZ NOT NULL,
    end_date            TIMESTAMPTZ,
    is_paid             BOOLEAN DEFAULT FALSE,
    price               DECIMAL(10,2) DEFAULT 0.00,
    max_seats           INT,
    requires_approval   BOOLEAN DEFAULT FALSE,
    poster_url          TEXT,
    registrations_count INT DEFAULT 0,
    followers_count     INT DEFAULT 0,
    removed_by_admin    BOOLEAN DEFAULT FALSE,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_events_college ON events (college_id);
CREATE INDEX idx_events_club ON events (club_id);
CREATE INDEX idx_events_status ON events (status);
CREATE INDEX idx_events_start_date ON events (start_date);
CREATE INDEX idx_events_title ON events USING GIN (title gin_trgm_ops);

-- ============================================================
-- REGISTRATIONS
-- ============================================================
CREATE TABLE IF NOT EXISTS registrations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_id        UUID NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status          TEXT DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected','cancelled')),
    payment_id      UUID,
    qr_ticket_id    UUID,
    attended        BOOLEAN DEFAULT FALSE,
    registered_at   TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(event_id, user_id)
);
CREATE INDEX idx_registrations_event ON registrations (event_id);
CREATE INDEX idx_registrations_user ON registrations (user_id);

-- ============================================================
-- PAYMENTS
-- ============================================================
CREATE TABLE IF NOT EXISTS payments (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    registration_id     UUID NOT NULL REFERENCES registrations(id),
    user_id             UUID NOT NULL REFERENCES users(id),
    event_id            UUID NOT NULL REFERENCES events(id),
    amount              DECIMAL(10,2) NOT NULL,
    currency            TEXT DEFAULT 'INR',
    razorpay_order_id   TEXT,
    razorpay_payment_id TEXT,
    status              TEXT DEFAULT 'created' CHECK (status IN ('created','pending','paid','failed','refunded')),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_payments_user ON payments (user_id);
CREATE INDEX idx_payments_event ON payments (event_id);

-- ============================================================
-- QR TICKETS
-- ============================================================
CREATE TABLE IF NOT EXISTS qr_tickets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    registration_id UUID NOT NULL REFERENCES registrations(id),
    user_id         UUID NOT NULL REFERENCES users(id),
    event_id        UUID NOT NULL REFERENCES events(id),
    token           UUID NOT NULL UNIQUE DEFAULT uuid_generate_v4(),
    qr_url          TEXT,
    is_used         BOOLEAN DEFAULT FALSE,
    scanned_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_qr_tickets_token ON qr_tickets (token);
CREATE INDEX idx_qr_tickets_event ON qr_tickets (event_id);

-- ============================================================
-- FOLLOWS (polymorphic: college | club | event)
-- ============================================================
CREATE TABLE IF NOT EXISTS follows (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    follower_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    entity_id   UUID NOT NULL,
    entity_type TEXT NOT NULL CHECK (entity_type IN ('college','club','event')),
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(follower_id, entity_id, entity_type)
);
CREATE INDEX idx_follows_follower ON follows (follower_id);
CREATE INDEX idx_follows_entity ON follows (entity_id, entity_type);

-- ============================================================
-- FEED POSTS
-- ============================================================
CREATE TABLE IF NOT EXISTS feed_posts (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    author_id   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    event_id    UUID REFERENCES events(id) ON DELETE SET NULL,
    club_id     UUID REFERENCES clubs(id) ON DELETE SET NULL,
    college_id  UUID REFERENCES colleges(id) ON DELETE SET NULL,
    content     TEXT NOT NULL,
    media_urls  TEXT[] DEFAULT '{}',
    likes_count INT DEFAULT 0,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_feed_posts_author ON feed_posts (author_id);
CREATE INDEX idx_feed_posts_event ON feed_posts (event_id);

-- ============================================================
-- POST LIKES
-- ============================================================
CREATE TABLE IF NOT EXISTS post_likes (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    post_id     UUID NOT NULL REFERENCES feed_posts(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, post_id)
);

-- ============================================================
-- SAVED POSTS
-- ============================================================
CREATE TABLE IF NOT EXISTS saved_posts (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    post_id     UUID NOT NULL REFERENCES feed_posts(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, post_id)
);

-- ============================================================
-- MESSAGES (chat)
-- ============================================================
CREATE TABLE IF NOT EXISTS messages (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sender_id   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    receiver_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    content     TEXT NOT NULL,
    is_read     BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_messages_sender ON messages (sender_id);
CREATE INDEX idx_messages_receiver ON messages (receiver_id);
CREATE INDEX idx_messages_convo ON messages (sender_id, receiver_id, created_at DESC);

-- ============================================================
-- NOTIFICATIONS
-- ============================================================
CREATE TABLE IF NOT EXISTS notifications (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title       TEXT NOT NULL,
    body        TEXT NOT NULL,
    type        TEXT NOT NULL,
    data        JSONB DEFAULT '{}',
    is_read     BOOLEAN DEFAULT FALSE,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_notifications_user ON notifications (user_id, is_read);

-- ============================================================
-- RATINGS
-- ============================================================
CREATE TABLE IF NOT EXISTS ratings (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rater_id    UUID NOT NULL REFERENCES users(id),
    ratee_id    UUID NOT NULL REFERENCES users(id),
    event_id    UUID NOT NULL REFERENCES events(id),
    rating      DECIMAL(2,1) NOT NULL CHECK (rating >= 1 AND rating <= 5),
    created_at  TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(rater_id, event_id)
);

-- ============================================================
-- POINTS LOG
-- ============================================================
CREATE TABLE IF NOT EXISTS points_log (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    action      TEXT NOT NULL,
    points      INT NOT NULL,
    created_at  TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_points_log_user ON points_log (user_id);

-- ============================================================
-- REPORTS
-- ============================================================
CREATE TABLE IF NOT EXISTS reports (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    reporter_id     UUID NOT NULL REFERENCES users(id),
    entity_id       UUID NOT NULL,
    entity_type     TEXT NOT NULL CHECK (entity_type IN ('event','user','post')),
    reason          TEXT NOT NULL,
    description     TEXT,
    status          TEXT DEFAULT 'pending' CHECK (status IN ('pending','resolved','dismissed')),
    action_taken    TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- Updated_at trigger function
-- ============================================================
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_colleges_updated BEFORE UPDATE ON colleges FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_clubs_updated BEFORE UPDATE ON clubs FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_events_updated BEFORE UPDATE ON events FOR EACH ROW EXECUTE FUNCTION update_updated_at();
CREATE TRIGGER trg_registrations_updated BEFORE UPDATE ON registrations FOR EACH ROW EXECUTE FUNCTION update_updated_at();
