-- Migration 008: Add user-to-user follow support
-- Created: 2026-04-11
-- Purpose: Enable users to follow other users (organizers, creators, etc.)

-- Option A: Create dedicated user_follows table (RECOMMENDED - Cleaner approach)
CREATE TABLE IF NOT EXISTS user_follows (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    follower_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    followee_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now(),
    UNIQUE(follower_id, followee_id),
    CHECK (follower_id != followee_id)
);

-- Create indexes for efficient queries
CREATE INDEX IF NOT EXISTS idx_user_follows_follower ON user_follows(follower_id);
CREATE INDEX IF NOT EXISTS idx_user_follows_followee ON user_follows(followee_id);
CREATE INDEX IF NOT EXISTS idx_user_follows_created ON user_follows(created_at DESC);

-- Enable Row Level Security
ALTER TABLE user_follows ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Users can view who follows each user
CREATE POLICY "Allow public read user follows"
    ON user_follows FOR SELECT
    USING (true);

-- RLS Policy: Users can follow other users
CREATE POLICY "Users can follow others"
    ON user_follows FOR INSERT
    WITH CHECK (auth.uid() = follower_id);

-- RLS Policy: Users can unfollow
CREATE POLICY "Users can unfollow"
    ON user_follows FOR DELETE
    USING (auth.uid() = follower_id);

-- Helper function to get follower count for a user
CREATE OR REPLACE FUNCTION get_user_follower_count(p_user_id UUID)
RETURNS INT AS $$
BEGIN
    RETURN (SELECT COUNT(*) FROM user_follows WHERE followee_id = p_user_id);
END;
$$ LANGUAGE plpgsql STABLE;

-- Helper function to get following count for a user
CREATE OR REPLACE FUNCTION get_user_following_count(p_user_id UUID)
RETURNS INT AS $$
BEGIN
    RETURN (SELECT COUNT(*) FROM user_follows WHERE follower_id = p_user_id);
END;
$$ LANGUAGE plpgsql STABLE;

-- Helper function to check if user1 follows user2
CREATE OR REPLACE FUNCTION is_user_followed_by(p_user_id UUID, p_follower_id UUID)
RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (SELECT 1 FROM user_follows WHERE follower_id = p_follower_id AND followee_id = p_user_id);
END;
$$ LANGUAGE plpgsql STABLE;
