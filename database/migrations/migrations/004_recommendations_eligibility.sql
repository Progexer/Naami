-- ============================================================
-- Migration 004: Recommendations, Eligibility & My College Feed
-- ============================================================

-- ─────────────────────────────────────────────
-- 1. EVENT ELIGIBILITY & PRICING COLUMNS
-- ─────────────────────────────────────────────

ALTER TABLE events
  ADD COLUMN IF NOT EXISTS is_paid         BOOLEAN NOT NULL DEFAULT false,
  ADD COLUMN IF NOT EXISTS price           NUMERIC(10, 2),                     -- NULL = free
  ADD COLUMN IF NOT EXISTS currency        TEXT NOT NULL DEFAULT 'INR',
  ADD COLUMN IF NOT EXISTS eligibility     TEXT NOT NULL DEFAULT 'all'
    CHECK (eligibility IN ('all', 'college_only')),
  ADD COLUMN IF NOT EXISTS eligible_college_id UUID REFERENCES colleges(id) ON DELETE SET NULL;
  -- eligible_college_id is set when eligibility = 'college_only'
  -- If eligibility = 'all', anyone can register regardless of college

COMMENT ON COLUMN events.eligibility IS
  'all = any student can register; college_only = only students of eligible_college_id';

-- ─────────────────────────────────────────────
-- 2. REELS TABLE
-- ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS reels (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  creator_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  college_id      UUID REFERENCES colleges(id) ON DELETE SET NULL,
  club_id         UUID REFERENCES clubs(id) ON DELETE SET NULL,
  event_id        UUID REFERENCES events(id) ON DELETE SET NULL,   -- optional: reel promoting an event
  video_url       TEXT NOT NULL,
  thumbnail_url   TEXT,
  caption         TEXT,
  tags            TEXT[] DEFAULT '{}',
  duration_secs   INTEGER,
  views_count     INTEGER NOT NULL DEFAULT 0,
  likes_count     INTEGER NOT NULL DEFAULT 0,
  shares_count    INTEGER NOT NULL DEFAULT 0,
  is_active       BOOLEAN NOT NULL DEFAULT true,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_reels_creator   ON reels(creator_id);
CREATE INDEX IF NOT EXISTS idx_reels_college   ON reels(college_id);
CREATE INDEX IF NOT EXISTS idx_reels_created   ON reels(created_at DESC);

-- Reel likes (separate table for efficient querying)
CREATE TABLE IF NOT EXISTS reel_likes (
  reel_id     UUID NOT NULL REFERENCES reels(id) ON DELETE CASCADE,
  user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (reel_id, user_id)
);

-- Reel views tracking (for recommendation signals)
CREATE TABLE IF NOT EXISTS reel_views (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  reel_id         UUID NOT NULL REFERENCES reels(id) ON DELETE CASCADE,
  user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  watch_duration  INTEGER,  -- seconds watched
  watched_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_reel_views_user ON reel_views(user_id, watched_at DESC);

-- ─────────────────────────────────────────────
-- 3. RECOMMENDATION SIGNALS TABLE
-- Stores user interaction events used by the
-- recommendation engine.
-- ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS recommendation_signals (
  id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id      UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  entity_type  TEXT NOT NULL CHECK (entity_type IN ('post', 'reel', 'event', 'club', 'college', 'user')),
  entity_id    UUID NOT NULL,
  signal_type  TEXT NOT NULL CHECK (signal_type IN (
    'view', 'like', 'share', 'comment', 'save',
    'follow', 'register', 'click', 'watch_complete'
  )),
  weight       NUMERIC(5,2) NOT NULL DEFAULT 1.0,  -- configurable signal strength
  metadata     JSONB,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rec_signals_user    ON recommendation_signals(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_rec_signals_entity  ON recommendation_signals(entity_type, entity_id);

-- ─────────────────────────────────────────────
-- 4. USER INTERESTS TABLE
-- Derived/explicit interests used for cold-start
-- ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS user_interests (
  user_id   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  tag       TEXT NOT NULL,
  score     NUMERIC(6,2) NOT NULL DEFAULT 1.0,  -- higher = stronger interest
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, tag)
);

-- ─────────────────────────────────────────────
-- 5. HELPER FUNCTION: check event eligibility
-- Called from application layer, also usable in RLS
-- ─────────────────────────────────────────────

CREATE OR REPLACE FUNCTION is_eligible_for_event(
  p_user_id  UUID,
  p_event_id UUID
) RETURNS BOOLEAN
LANGUAGE plpgsql STABLE AS $$
DECLARE
  v_eligibility         TEXT;
  v_eligible_college_id UUID;
  v_user_college_id     UUID;
BEGIN
  SELECT eligibility, eligible_college_id
    INTO v_eligibility, v_eligible_college_id
    FROM events
   WHERE id = p_event_id;

  IF v_eligibility = 'all' THEN
    RETURN true;
  END IF;

  -- college_only: check if user belongs to the eligible college
  SELECT college_id INTO v_user_college_id
    FROM users
   WHERE id = p_user_id;

  RETURN (v_user_college_id IS NOT NULL AND v_user_college_id = v_eligible_college_id);
END;
$$;

-- ─────────────────────────────────────────────
-- 6. FUNCTION: increment reel views atomically
-- ─────────────────────────────────────────────

CREATE OR REPLACE FUNCTION increment_reel_views(p_reel_id UUID)
RETURNS VOID LANGUAGE sql AS $$
  UPDATE reels SET views_count = views_count + 1 WHERE id = p_reel_id;
$$;
