-- Migration 011: Add DB-backed signup OTP state columns
-- This enables custom OTP store/verify/resend/cancel signup workflow.

ALTER TABLE users
    ADD COLUMN IF NOT EXISTS signup_otp TEXT,
    ADD COLUMN IF NOT EXISTS signup_otp_expires_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS signup_temp_password TEXT,
    ADD COLUMN IF NOT EXISTS signup_completed BOOLEAN NOT NULL DEFAULT TRUE;

-- Existing users are considered completed signups.
UPDATE users
SET signup_completed = TRUE
WHERE signup_completed IS NULL;

CREATE INDEX IF NOT EXISTS idx_users_signup_completed ON users(signup_completed);
