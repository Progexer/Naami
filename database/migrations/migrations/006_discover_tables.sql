-- Migration 006: Add missing tables for Discover page (Reel comments, saves, etc.)
-- Created: 2026-04-11
-- Purpose: Support comment and save functionality for reels

-- Create reel_comments table
CREATE TABLE IF NOT EXISTS reel_comments (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    reel_id         UUID NOT NULL REFERENCES reels(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    text            TEXT NOT NULL,
    likes_count     INT DEFAULT 0,
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now()
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_reel_comments_reel ON reel_comments(reel_id);
CREATE INDEX IF NOT EXISTS idx_reel_comments_user ON reel_comments(user_id);
CREATE INDEX IF NOT EXISTS idx_reel_comments_created ON reel_comments(created_at DESC);

-- Create reel_comment_likes table (track who liked which comment)
CREATE TABLE IF NOT EXISTS reel_comment_likes (
    comment_id  UUID NOT NULL REFERENCES reel_comments(id) ON DELETE CASCADE,
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (comment_id, user_id)
);

-- Create index for finding likes on a comment
CREATE INDEX IF NOT EXISTS idx_reel_comment_likes_comment ON reel_comment_likes(comment_id);

-- Create reel_saves table (track who saved which reel)
CREATE TABLE IF NOT EXISTS reel_saves (
    reel_id     UUID NOT NULL REFERENCES reels(id) ON DELETE CASCADE,
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (reel_id, user_id)
);

-- Create index for finding saves by user
CREATE INDEX IF NOT EXISTS idx_reel_saves_user ON reel_saves(user_id);
CREATE INDEX IF NOT EXISTS idx_reel_saves_created ON reel_saves(created_at DESC);

-- Enable Row Level Security for new tables
ALTER TABLE reel_comments ENABLE ROW LEVEL SECURITY;
ALTER TABLE reel_comment_likes ENABLE ROW LEVEL SECURITY;
ALTER TABLE reel_saves ENABLE ROW LEVEL SECURITY;

-- RLS Policy: Users can view all comments
CREATE POLICY "Allow public read comments"
    ON reel_comments FOR SELECT
    USING (true);

-- RLS Policy: Users can create comments on their own reels or any reel if enabled
CREATE POLICY "Users can create comments"
    ON reel_comments FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- RLS Policy: Users can update their own comments
CREATE POLICY "Users can update own comments"
    ON reel_comments FOR UPDATE
    USING (auth.uid() = user_id);

-- RLS Policy: Users can delete their own comments
CREATE POLICY "Users can delete own comments"
    ON reel_comments FOR DELETE
    USING (auth.uid() = user_id);

-- RLS Policy: Anyone can view comment likes
CREATE POLICY "Allow public read comment likes"
    ON reel_comment_likes FOR SELECT
    USING (true);

-- RLS Policy: Users can like comments (polymorphic)
CREATE POLICY "Users can like comments"
    ON reel_comment_likes FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- RLS Policy: Users can remove their own likes
CREATE POLICY "Users can remove own comment likes"
    ON reel_comment_likes FOR DELETE
    USING (auth.uid() = user_id);

-- RLS Policy: Anyone can view reel saves (for recommendation systems)
CREATE POLICY "Allow public read reel saves"
    ON reel_saves FOR SELECT
    USING (true);

-- RLS Policy: Users can save reels
CREATE POLICY "Users can save reels"
    ON reel_saves FOR INSERT
    WITH CHECK (auth.uid() = user_id);

-- RLS Policy: Users can remove their own saves
CREATE POLICY "Users can remove own reel saves"
    ON reel_saves FOR DELETE
    USING (auth.uid() = user_id);
