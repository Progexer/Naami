-- Migration 010: Add missing profile/account-settings fields for onboarding flow
-- Required by signup-complete step (after OTP verification)

ALTER TABLE users
    ADD COLUMN IF NOT EXISTS year TEXT,
    ADD COLUMN IF NOT EXISTS secondary_email TEXT;

-- Optional helper index for account recovery lookups
CREATE INDEX IF NOT EXISTS idx_users_secondary_email ON users(secondary_email);
