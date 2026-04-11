-- ============================================================
-- Row Level Security Policies
-- ============================================================

ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE colleges ENABLE ROW LEVEL SECURITY;
ALTER TABLE clubs ENABLE ROW LEVEL SECURITY;
ALTER TABLE events ENABLE ROW LEVEL SECURITY;
ALTER TABLE registrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE payments ENABLE ROW LEVEL SECURITY;
ALTER TABLE qr_tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE follows ENABLE ROW LEVEL SECURITY;
ALTER TABLE feed_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE post_likes ENABLE ROW LEVEL SECURITY;
ALTER TABLE saved_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE ratings ENABLE ROW LEVEL SECURITY;
ALTER TABLE points_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE reports ENABLE ROW LEVEL SECURITY;

-- Users: public read, owner write
CREATE POLICY "users_public_read" ON users FOR SELECT USING (true);
CREATE POLICY "users_owner_update" ON users FOR UPDATE USING (auth.uid() = id);

-- Colleges: public read, service role write
CREATE POLICY "colleges_public_read" ON colleges FOR SELECT USING (true);

-- Clubs: public read, creator can update
CREATE POLICY "clubs_public_read" ON clubs FOR SELECT USING (true);
CREATE POLICY "clubs_auth_create" ON clubs FOR INSERT WITH CHECK (auth.uid() IS NOT NULL);
CREATE POLICY "clubs_creator_update" ON clubs FOR UPDATE USING (auth.uid() = created_by);

-- Events: published events public, creator full access
CREATE POLICY "events_public_read" ON events FOR SELECT USING (status = 'published' OR auth.uid() = created_by);
CREATE POLICY "events_auth_create" ON events FOR INSERT WITH CHECK (auth.uid() IS NOT NULL);
CREATE POLICY "events_creator_update" ON events FOR UPDATE USING (auth.uid() = created_by);

-- Registrations: user sees own, organizer sees all for their event
CREATE POLICY "registrations_user_read" ON registrations FOR SELECT USING (
    auth.uid() = user_id OR
    auth.uid() IN (SELECT created_by FROM events WHERE id = event_id)
);
CREATE POLICY "registrations_auth_create" ON registrations FOR INSERT WITH CHECK (auth.uid() = user_id);
CREATE POLICY "registrations_owner_update" ON registrations FOR UPDATE USING (
    auth.uid() = user_id OR
    auth.uid() IN (SELECT created_by FROM events WHERE id = event_id)
);

-- Payments: user sees own only
CREATE POLICY "payments_user_read" ON payments FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "payments_user_create" ON payments FOR INSERT WITH CHECK (auth.uid() = user_id);

-- QR tickets: user sees own only
CREATE POLICY "qr_user_read" ON qr_tickets FOR SELECT USING (auth.uid() = user_id);

-- Follows: user manages own follows
CREATE POLICY "follows_user_read" ON follows FOR SELECT USING (auth.uid() = follower_id);
CREATE POLICY "follows_user_create" ON follows FOR INSERT WITH CHECK (auth.uid() = follower_id);
CREATE POLICY "follows_user_delete" ON follows FOR DELETE USING (auth.uid() = follower_id);

-- Feed posts: public read, author write
CREATE POLICY "posts_public_read" ON feed_posts FOR SELECT USING (true);
CREATE POLICY "posts_auth_create" ON feed_posts FOR INSERT WITH CHECK (auth.uid() = author_id);
CREATE POLICY "posts_author_delete" ON feed_posts FOR DELETE USING (auth.uid() = author_id);

-- Messages: user sees own conversations
CREATE POLICY "messages_user_read" ON messages FOR SELECT USING (auth.uid() = sender_id OR auth.uid() = receiver_id);
CREATE POLICY "messages_user_send" ON messages FOR INSERT WITH CHECK (auth.uid() = sender_id);
CREATE POLICY "messages_user_update" ON messages FOR UPDATE USING (auth.uid() = receiver_id);

-- Notifications: user sees own
CREATE POLICY "notifications_user_read" ON notifications FOR SELECT USING (auth.uid() = user_id);
CREATE POLICY "notifications_user_update" ON notifications FOR UPDATE USING (auth.uid() = user_id);

-- Points log: user sees own
CREATE POLICY "points_user_read" ON points_log FOR SELECT USING (auth.uid() = user_id);
