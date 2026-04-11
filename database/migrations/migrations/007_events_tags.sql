-- Migration 007: Add tags and promotion support to events table
-- Created: 2026-04-11
-- Purpose: Support event categorization via tags and event promotion/sponsorship

-- Add tags column to events table (for categorizing events)
ALTER TABLE events
    ADD COLUMN IF NOT EXISTS tags TEXT[] DEFAULT '{}';

-- Add sponsorship columns for featured carousel
ALTER TABLE events
    ADD COLUMN IF NOT EXISTS is_sponsored BOOLEAN DEFAULT FALSE;

ALTER TABLE events
    ADD COLUMN IF NOT EXISTS promotion_priority INT DEFAULT 0;

-- Create index for efficient filtering by tags
CREATE INDEX IF NOT EXISTS idx_events_tags ON events USING GIN (tags);

-- Create index for featured carousel sorting
CREATE INDEX IF NOT EXISTS idx_events_promotion ON events(is_sponsored DESC, promotion_priority DESC, created_at DESC);

-- Add registration_deadline validation if not exists
-- (assuming registration_deadline already exists - if not, uncomment below)
-- ALTER TABLE events
--     ADD COLUMN IF NOT EXISTS registration_deadline TIMESTAMPTZ;
