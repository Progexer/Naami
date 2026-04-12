-- Migration 009: QR in/out tracking, expiry support, and uniqueness
-- Purpose:
-- 1) One QR per registration
-- 2) One QR per user per event
-- 3) Persist IN/OUT gate state for each scan

-- Add state tracking columns for gate entry/exit
ALTER TABLE qr_tickets
    ADD COLUMN IF NOT EXISTS entry_state TEXT NOT NULL DEFAULT 'out'
        CHECK (entry_state IN ('in', 'out')),
    ADD COLUMN IF NOT EXISTS check_in_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS check_out_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS last_scanned_at TIMESTAMPTZ;

-- Backfill state for existing rows created before this migration
UPDATE qr_tickets
SET entry_state = CASE WHEN is_used THEN 'in' ELSE 'out' END
WHERE entry_state IS NULL OR entry_state NOT IN ('in', 'out');

-- De-duplicate by registration_id (keep newest row)
WITH ranked AS (
    SELECT id,
           ROW_NUMBER() OVER (
               PARTITION BY registration_id
               ORDER BY created_at DESC, id DESC
           ) AS rn
    FROM qr_tickets
)
DELETE FROM qr_tickets q
USING ranked r
WHERE q.id = r.id
  AND r.rn > 1;

-- De-duplicate by user_id + event_id (keep newest row)
WITH ranked AS (
    SELECT id,
           ROW_NUMBER() OVER (
               PARTITION BY user_id, event_id
               ORDER BY created_at DESC, id DESC
           ) AS rn
    FROM qr_tickets
)
DELETE FROM qr_tickets q
USING ranked r
WHERE q.id = r.id
  AND r.rn > 1;

-- Ensure registration points to the surviving QR ticket
UPDATE registrations reg
SET qr_ticket_id = qt.id
FROM qr_tickets qt
WHERE qt.registration_id = reg.id
  AND reg.qr_ticket_id IS DISTINCT FROM qt.id;

-- Enforce one QR per registration
CREATE UNIQUE INDEX IF NOT EXISTS uq_qr_tickets_registration_id
    ON qr_tickets (registration_id);

-- Enforce one QR per participant per event
CREATE UNIQUE INDEX IF NOT EXISTS uq_qr_tickets_user_event
    ON qr_tickets (user_id, event_id);

-- Useful for gate dashboards
CREATE INDEX IF NOT EXISTS idx_qr_tickets_event_entry_state
    ON qr_tickets (event_id, entry_state);
