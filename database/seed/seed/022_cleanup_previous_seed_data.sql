-- Cleanup legacy placeholder rows created by the previous Seed 022 script.
-- Safe to run before executing 022_rich_registered_user_content.sql.

DO $$
DECLARE
    legacy_event_ids UUID[];
    legacy_reg_ids UUID[];
    legacy_post_ids UUID[];
BEGIN
    SELECT COALESCE(array_agg(id), ARRAY[]::UUID[])
    INTO legacy_event_ids
    FROM events
    WHERE title LIKE 'Naami Seed 022 %';

    SELECT COALESCE(array_agg(id), ARRAY[]::UUID[])
    INTO legacy_reg_ids
    FROM registrations
    WHERE event_id = ANY(legacy_event_ids);

    SELECT COALESCE(array_agg(id), ARRAY[]::UUID[])
    INTO legacy_post_ids
    FROM feed_posts
    WHERE content LIKE '[seed022]%';

    IF to_regclass('public.comment_likes') IS NOT NULL THEN
        DELETE FROM comment_likes
        WHERE comment_id IN (
            SELECT pc.id
            FROM post_comments pc
            WHERE pc.post_id = ANY(legacy_post_ids)
        );
    END IF;

    DELETE FROM post_comments WHERE post_id = ANY(legacy_post_ids);
    DELETE FROM post_likes WHERE post_id = ANY(legacy_post_ids);
    DELETE FROM saved_posts WHERE post_id = ANY(legacy_post_ids);
    DELETE FROM feed_posts WHERE id = ANY(legacy_post_ids);

    DELETE FROM notifications
    WHERE title LIKE 'Seed 022 - %'
       OR data->>'seed' = '022';

    DELETE FROM highlights
    WHERE caption LIKE 'seed022-story-%';

    DELETE FROM payments
    WHERE registration_id = ANY(legacy_reg_ids)
       OR event_id = ANY(legacy_event_ids);

    DELETE FROM qr_tickets
    WHERE registration_id = ANY(legacy_reg_ids)
       OR event_id = ANY(legacy_event_ids);

    DELETE FROM follows
    WHERE entity_type = 'event'
      AND entity_id = ANY(legacy_event_ids);

    DELETE FROM registrations WHERE id = ANY(legacy_reg_ids);
    DELETE FROM events WHERE id = ANY(legacy_event_ids);

    RAISE NOTICE 'Legacy Seed 022 cleanup completed. Events removed: %, Posts removed: %',
        COALESCE(array_length(legacy_event_ids, 1), 0),
        COALESCE(array_length(legacy_post_ids, 1), 0);
END $$;
