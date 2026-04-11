-- ============================================================
-- Supabase Functions & Triggers
-- ============================================================

-- Function: get conversations for a user (used by chat module)
CREATE OR REPLACE FUNCTION get_conversations(p_user_id UUID)
RETURNS TABLE (
    user_id UUID,
    name TEXT,
    avatar_url TEXT,
    last_message TEXT,
    last_message_at TIMESTAMPTZ,
    unread_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT DISTINCT ON (partner.id)
        partner.id,
        partner.name,
        partner.avatar_url,
        m.content,
        m.created_at,
        COUNT(*) FILTER (WHERE m.is_read = FALSE AND m.receiver_id = p_user_id) OVER (PARTITION BY partner.id)
    FROM messages m
    JOIN users partner ON (
        CASE WHEN m.sender_id = p_user_id THEN m.receiver_id ELSE m.sender_id END = partner.id
    )
    WHERE m.sender_id = p_user_id OR m.receiver_id = p_user_id
    ORDER BY partner.id, m.created_at DESC;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function: auto-increment events_hosted on user when event is created
CREATE OR REPLACE FUNCTION increment_events_hosted()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE users SET events_hosted = events_hosted + 1 WHERE id = NEW.created_by;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_increment_events_hosted
AFTER INSERT ON events
FOR EACH ROW WHEN (NEW.status = 'published')
EXECUTE FUNCTION increment_events_hosted();

-- Function: auto-increment events_attended when attendance marked
CREATE OR REPLACE FUNCTION increment_events_attended()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.attended = TRUE AND OLD.attended = FALSE THEN
        UPDATE users SET events_attended = events_attended + 1 WHERE id = NEW.user_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_increment_events_attended
AFTER UPDATE ON registrations
FOR EACH ROW EXECUTE FUNCTION increment_events_attended();

-- Function: auto-update followers_count on colleges/clubs/events
CREATE OR REPLACE FUNCTION update_followers_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        IF NEW.entity_type = 'college' THEN
            UPDATE colleges SET followers_count = followers_count + 1 WHERE id = NEW.entity_id;
        ELSIF NEW.entity_type = 'club' THEN
            UPDATE clubs SET followers_count = followers_count + 1 WHERE id = NEW.entity_id;
        ELSIF NEW.entity_type = 'event' THEN
            UPDATE events SET followers_count = followers_count + 1 WHERE id = NEW.entity_id;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        IF OLD.entity_type = 'college' THEN
            UPDATE colleges SET followers_count = GREATEST(followers_count - 1, 0) WHERE id = OLD.entity_id;
        ELSIF OLD.entity_type = 'club' THEN
            UPDATE clubs SET followers_count = GREATEST(followers_count - 1, 0) WHERE id = OLD.entity_id;
        ELSIF OLD.entity_type = 'event' THEN
            UPDATE events SET followers_count = GREATEST(followers_count - 1, 0) WHERE id = OLD.entity_id;
        END IF;
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_follows_count
AFTER INSERT OR DELETE ON follows
FOR EACH ROW EXECUTE FUNCTION update_followers_count();

-- Function: auto-update clubs_count on college when club added
CREATE OR REPLACE FUNCTION update_clubs_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE colleges SET clubs_count = clubs_count + 1 WHERE id = NEW.college_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE colleges SET clubs_count = GREATEST(clubs_count - 1, 0) WHERE id = OLD.college_id;
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

-- Add clubs_count column if missing
ALTER TABLE colleges ADD COLUMN IF NOT EXISTS clubs_count INT DEFAULT 0;

CREATE TRIGGER trg_clubs_count
AFTER INSERT OR DELETE ON clubs
FOR EACH ROW EXECUTE FUNCTION update_clubs_count();

-- Enable Realtime on messages table (for chat)
ALTER PUBLICATION supabase_realtime ADD TABLE messages;

-- Enable Realtime on notifications table
ALTER PUBLICATION supabase_realtime ADD TABLE notifications;
