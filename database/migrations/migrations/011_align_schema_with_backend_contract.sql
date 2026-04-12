-- Migration 011: Align legacy schema with current backend contract
-- Purpose:
-- 1) Add missing columns used by backend services
-- 2) Backfill from legacy columns where possible
-- 3) Keep old columns for backward compatibility

-- ============================================================
-- EVENTS ALIGNMENT
-- ============================================================

ALTER TABLE events
    ADD COLUMN IF NOT EXISTS creator_id UUID REFERENCES users(id),
    ADD COLUMN IF NOT EXISTS start_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS end_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS cover_image_url TEXT,
    ADD COLUMN IF NOT EXISTS registration_deadline TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS tags TEXT[] DEFAULT '{}',
    ADD COLUMN IF NOT EXISTS is_sponsored BOOLEAN DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS promotion_priority INT DEFAULT 0,
    ADD COLUMN IF NOT EXISTS currency TEXT DEFAULT 'INR',
    ADD COLUMN IF NOT EXISTS eligibility TEXT DEFAULT 'all',
    ADD COLUMN IF NOT EXISTS eligible_college_id UUID REFERENCES colleges(id) ON DELETE SET NULL;

UPDATE events
SET
    creator_id = COALESCE(creator_id, created_by),
    start_at = COALESCE(start_at, start_date),
    end_at = COALESCE(end_at, end_date),
    cover_image_url = COALESCE(cover_image_url, poster_url),
    registration_deadline = COALESCE(registration_deadline, COALESCE(start_at, start_date) - INTERVAL '1 day')
WHERE
    creator_id IS NULL
    OR start_at IS NULL
    OR end_at IS NULL
    OR cover_image_url IS NULL
    OR registration_deadline IS NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.table_constraints
        WHERE table_schema = 'public'
          AND table_name = 'events'
          AND constraint_name = 'events_eligibility_check'
    ) THEN
        ALTER TABLE events
            ADD CONSTRAINT events_eligibility_check
            CHECK (eligibility IN ('all', 'college_only'));
    END IF;
END $$;

DO $$
DECLARE
    status_check_name TEXT;
BEGIN
    SELECT tc.constraint_name
    INTO status_check_name
    FROM information_schema.table_constraints tc
    JOIN information_schema.check_constraints cc
      ON cc.constraint_name = tc.constraint_name
    WHERE tc.table_schema = 'public'
      AND tc.table_name = 'events'
      AND tc.constraint_type = 'CHECK'
      AND cc.check_clause ILIKE '%status%'
    LIMIT 1;

    IF status_check_name IS NOT NULL THEN
        EXECUTE format('ALTER TABLE events DROP CONSTRAINT %I', status_check_name);
    END IF;

    ALTER TABLE events
        ADD CONSTRAINT events_status_check
        CHECK (status IN ('pending', 'approved', 'draft', 'published', 'cancelled', 'completed'));
END $$;

UPDATE events SET status = 'approved' WHERE status = 'published';
UPDATE events SET status = 'pending' WHERE status = 'draft';
ALTER TABLE events ALTER COLUMN status SET DEFAULT 'approved';

CREATE INDEX IF NOT EXISTS idx_events_start_at ON events (start_at);
CREATE INDEX IF NOT EXISTS idx_events_end_at ON events (end_at);
CREATE INDEX IF NOT EXISTS idx_events_registration_deadline ON events (registration_deadline);
CREATE INDEX IF NOT EXISTS idx_events_creator_id ON events (creator_id);
CREATE INDEX IF NOT EXISTS idx_events_cover_image_url ON events (cover_image_url);

-- ============================================================
-- FEED POSTS ALIGNMENT
-- ============================================================

ALTER TABLE feed_posts
    ADD COLUMN IF NOT EXISTS creator_id UUID REFERENCES users(id),
    ADD COLUMN IF NOT EXISTS is_active BOOLEAN DEFAULT TRUE,
    ADD COLUMN IF NOT EXISTS hashtags TEXT[] DEFAULT '{}',
    ADD COLUMN IF NOT EXISTS tags TEXT[] DEFAULT '{}',
    ADD COLUMN IF NOT EXISTS comments_count INT DEFAULT 0,
    ADD COLUMN IF NOT EXISTS club_id UUID REFERENCES clubs(id) ON DELETE SET NULL,
    ADD COLUMN IF NOT EXISTS college_id UUID REFERENCES colleges(id) ON DELETE SET NULL;

UPDATE feed_posts
SET creator_id = COALESCE(creator_id, author_id)
WHERE creator_id IS NULL;

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'public'
          AND table_name = 'post_comments'
    ) THEN
        UPDATE feed_posts fp
        SET comments_count = c.cnt
        FROM (
            SELECT post_id, COUNT(*)::INT AS cnt
            FROM post_comments
            GROUP BY post_id
        ) c
        WHERE fp.id = c.post_id;
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_feed_posts_creator_id ON feed_posts (creator_id);
CREATE INDEX IF NOT EXISTS idx_feed_posts_is_active ON feed_posts (is_active);
CREATE INDEX IF NOT EXISTS idx_feed_posts_college_id ON feed_posts (college_id);
CREATE INDEX IF NOT EXISTS idx_feed_posts_club_id ON feed_posts (club_id);

-- ============================================================
-- FOLLOWS ALIGNMENT
-- ============================================================

ALTER TABLE follows
    ADD COLUMN IF NOT EXISTS followee_id UUID,
    ADD COLUMN IF NOT EXISTS followee_type TEXT;

UPDATE follows
SET
    followee_id = COALESCE(followee_id, entity_id),
    followee_type = COALESCE(followee_type, entity_type)
WHERE
    followee_id IS NULL
    OR followee_type IS NULL;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.table_constraints
        WHERE table_schema = 'public'
          AND table_name = 'follows'
          AND constraint_name = 'follows_followee_type_check'
    ) THEN
        ALTER TABLE follows
            ADD CONSTRAINT follows_followee_type_check
            CHECK (followee_type IN ('user', 'college', 'club', 'event'));
    END IF;
END $$;

CREATE INDEX IF NOT EXISTS idx_follows_followee ON follows (followee_id, followee_type);
CREATE UNIQUE INDEX IF NOT EXISTS uq_follows_follower_followee_type
    ON follows (follower_id, followee_id, followee_type);

-- ============================================================
-- COMMENTS / AUXILIARY TABLES USED BY SERVICES
-- ============================================================

ALTER TABLE post_comments
    ADD COLUMN IF NOT EXISTS mentions TEXT[] DEFAULT '{}',
    ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ DEFAULT NOW();

CREATE TABLE IF NOT EXISTS comment_likes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    comment_id UUID NOT NULL REFERENCES post_comments(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (user_id, comment_id)
);

CREATE INDEX IF NOT EXISTS idx_comment_likes_comment_id ON comment_likes (comment_id);

CREATE TABLE IF NOT EXISTS user_points (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    total_points INT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO user_points (user_id, total_points)
SELECT id, COALESCE(points, 0)
FROM users
ON CONFLICT (user_id)
DO NOTHING;

CREATE TABLE IF NOT EXISTS user_skills (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_user_skills_user_id ON user_skills (user_id);

-- ============================================================
-- FINAL NORMALISATION
-- ============================================================

UPDATE events
SET registration_deadline = COALESCE(registration_deadline, start_at - INTERVAL '1 day')
WHERE registration_deadline IS NULL AND start_at IS NOT NULL;

UPDATE feed_posts SET is_active = TRUE WHERE is_active IS NULL;
UPDATE feed_posts SET hashtags = '{}' WHERE hashtags IS NULL;
UPDATE feed_posts SET tags = '{}' WHERE tags IS NULL;
UPDATE feed_posts SET comments_count = 0 WHERE comments_count IS NULL;
