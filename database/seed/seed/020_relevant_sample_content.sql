-- Seed 020: Relevant sample content for Naami pages
-- Goal: Ensure every college has clubs, events, media, and feed content.
-- Prerequisite: run migration 011_align_schema_with_backend_contract.sql first.

-- -------------------------------------------------------------------------
-- 1) College visual identity
-- -------------------------------------------------------------------------
UPDATE colleges
SET
    logo_url = COALESCE(
        logo_url,
        'https://api.dicebear.com/9.x/shapes/svg?seed=' || replace(lower(name), ' ', '-')
    ),
    bio = COALESCE(
        bio,
        'Official Naami profile for ' || name || '. Discover events, clubs, and campus culture.'
    )
WHERE logo_url IS NULL OR bio IS NULL;

-- -------------------------------------------------------------------------
-- 2) Clubs, Events, Posts, Reels, Notifications
-- -------------------------------------------------------------------------
DO $$
DECLARE
    seed_user UUID;
BEGIN
    SELECT id INTO seed_user FROM users ORDER BY created_at ASC LIMIT 1;

    IF seed_user IS NULL THEN
        RAISE NOTICE 'No users found in public.users. Create at least one auth user, then run this seed again.';
        RETURN;
    END IF;

    -- Ensure each college has at least one tech club
    INSERT INTO clubs (
        college_id,
        name,
        description,
        avatar_url,
        category,
        created_by,
        followers_count,
        events_count,
        created_at,
        updated_at
    )
    SELECT
        c.id,
        c.name || ' Innovation Cell',
        'Official innovation and startup club of ' || c.name || '.',
        'https://api.dicebear.com/9.x/shapes/svg?seed=' || replace(lower(c.name || '-innovation'), ' ', '-'),
        'tech',
        seed_user,
        0,
        0,
        NOW(),
        NOW()
    FROM colleges c
    WHERE NOT EXISTS (
        SELECT 1
        FROM clubs cl
        WHERE cl.college_id = c.id
          AND lower(cl.name) = lower(c.name || ' Innovation Cell')
    );

    -- Ensure each college has at least one cultural club
    INSERT INTO clubs (
        college_id,
        name,
        description,
        avatar_url,
        category,
        created_by,
        followers_count,
        events_count,
        created_at,
        updated_at
    )
    SELECT
        c.id,
        c.name || ' Cultural Collective',
        'Official cultural community of ' || c.name || '.',
        'https://api.dicebear.com/9.x/shapes/svg?seed=' || replace(lower(c.name || '-culture'), ' ', '-'),
        'cultural',
        seed_user,
        0,
        0,
        NOW(),
        NOW()
    FROM colleges c
    WHERE NOT EXISTS (
        SELECT 1
        FROM clubs cl
        WHERE cl.college_id = c.id
          AND lower(cl.name) = lower(c.name || ' Cultural Collective')
    );

    -- Paid flagship event per college (HackSprint)
    INSERT INTO events (
        title,
        description,
        college_id,
        club_id,
        created_by,
        creator_id,
        status,
        venue,
        start_date,
        end_date,
        start_at,
        end_at,
        registration_deadline,
        is_paid,
        price,
        currency,
        max_seats,
        cover_image_url,
        tags,
        is_sponsored,
        promotion_priority,
        eligibility,
        registrations_count,
        created_at,
        updated_at
    )
    SELECT
        'Naami HackSprint @ ' || c.name,
        'Campus-wide innovation sprint with mentorship, rapid prototyping, and jury pitches.',
        c.id,
        cl.id,
        seed_user,
        seed_user,
        'approved',
        c.city || ' Main Auditorium',
        date_trunc('day', NOW())
            + ((3 + MOD(ABS(HASHTEXT(c.id::TEXT || 'hack')), 20))::TEXT || ' days')::INTERVAL
            + INTERVAL '10 hours',
        date_trunc('day', NOW())
            + ((3 + MOD(ABS(HASHTEXT(c.id::TEXT || 'hack')), 20))::TEXT || ' days')::INTERVAL
            + INTERVAL '18 hours',
        date_trunc('day', NOW())
            + ((3 + MOD(ABS(HASHTEXT(c.id::TEXT || 'hack')), 20))::TEXT || ' days')::INTERVAL
            + INTERVAL '10 hours',
        date_trunc('day', NOW())
            + ((3 + MOD(ABS(HASHTEXT(c.id::TEXT || 'hack')), 20))::TEXT || ' days')::INTERVAL
            + INTERVAL '18 hours',
        date_trunc('day', NOW())
            + ((2 + MOD(ABS(HASHTEXT(c.id::TEXT || 'hack')), 20))::TEXT || ' days')::INTERVAL
            + INTERVAL '23 hours',
        TRUE,
        299.00,
        'INR',
        500,
        'https://images.unsplash.com/photo-1523580846011-d3a5bc25702b?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(c.id::TEXT || 'hack-cover')),
        ARRAY['Hackathon', 'AI', 'Innovation'],
        TRUE,
        90,
        'all',
        0,
        NOW(),
        NOW()
    FROM colleges c
    JOIN clubs cl
      ON cl.college_id = c.id
     AND lower(cl.name) = lower(c.name || ' Innovation Cell')
    WHERE NOT EXISTS (
        SELECT 1
        FROM events e
        WHERE e.college_id = c.id
          AND e.title = 'Naami HackSprint @ ' || c.name
    );

    -- Free culture event per college (Culture Night)
    INSERT INTO events (
        title,
        description,
        college_id,
        club_id,
        created_by,
        creator_id,
        status,
        venue,
        start_date,
        end_date,
        start_at,
        end_at,
        registration_deadline,
        is_paid,
        price,
        currency,
        max_seats,
        cover_image_url,
        tags,
        is_sponsored,
        promotion_priority,
        eligibility,
        registrations_count,
        created_at,
        updated_at
    )
    SELECT
        'Naami Culture Night @ ' || c.name,
        'Music, dance, theatre, and spotlight performances by campus creators.',
        c.id,
        cl.id,
        seed_user,
        seed_user,
        'approved',
        c.city || ' Open Amphitheatre',
        date_trunc('day', NOW())
            + ((6 + MOD(ABS(HASHTEXT(c.id::TEXT || 'culture')), 25))::TEXT || ' days')::INTERVAL
            + INTERVAL '17 hours',
        date_trunc('day', NOW())
            + ((6 + MOD(ABS(HASHTEXT(c.id::TEXT || 'culture')), 25))::TEXT || ' days')::INTERVAL
            + INTERVAL '21 hours',
        date_trunc('day', NOW())
            + ((6 + MOD(ABS(HASHTEXT(c.id::TEXT || 'culture')), 25))::TEXT || ' days')::INTERVAL
            + INTERVAL '17 hours',
        date_trunc('day', NOW())
            + ((6 + MOD(ABS(HASHTEXT(c.id::TEXT || 'culture')), 25))::TEXT || ' days')::INTERVAL
            + INTERVAL '21 hours',
        date_trunc('day', NOW())
            + ((5 + MOD(ABS(HASHTEXT(c.id::TEXT || 'culture')), 25))::TEXT || ' days')::INTERVAL
            + INTERVAL '23 hours',
        FALSE,
        0.00,
        'INR',
        1200,
        'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(c.id::TEXT || 'culture-cover')),
        ARRAY['Cultural', 'Music', 'Campus'],
        FALSE,
        10,
        'all',
        0,
        NOW(),
        NOW()
    FROM colleges c
    JOIN clubs cl
      ON cl.college_id = c.id
     AND lower(cl.name) = lower(c.name || ' Cultural Collective')
    WHERE NOT EXISTS (
        SELECT 1
        FROM events e
        WHERE e.college_id = c.id
          AND e.title = 'Naami Culture Night @ ' || c.name
    );

    -- Register seed user to generated events
    INSERT INTO registrations (
        event_id,
        user_id,
        status,
        registered_at,
        updated_at
    )
    SELECT
        e.id,
        seed_user,
        CASE WHEN e.is_paid THEN 'pending' ELSE 'approved' END,
        NOW() - INTERVAL '2 hours',
        NOW()
    FROM events e
    WHERE e.title LIKE 'Naami % @ %'
      AND NOT EXISTS (
          SELECT 1
          FROM registrations r
          WHERE r.event_id = e.id
            AND r.user_id = seed_user
      );

    -- Sync registrations_count for all events
    UPDATE events ev
    SET registrations_count = src.cnt
    FROM (
        SELECT event_id, COUNT(*)::INT AS cnt
        FROM registrations
        WHERE status <> 'cancelled'
        GROUP BY event_id
    ) src
    WHERE ev.id = src.event_id;

    -- Pending payment rows for paid events
    INSERT INTO payments (
        registration_id,
        user_id,
        event_id,
        amount,
        currency,
        status,
        created_at
    )
    SELECT
        r.id,
        r.user_id,
        r.event_id,
        COALESCE(e.price, 0),
        'INR',
        'pending',
        NOW()
    FROM registrations r
    JOIN events e ON e.id = r.event_id
    LEFT JOIN payments p ON p.registration_id = r.id
    WHERE e.is_paid = TRUE
      AND p.id IS NULL;

    -- Feed posts tied to events
    INSERT INTO feed_posts (
        author_id,
        creator_id,
        event_id,
        club_id,
        college_id,
        content,
        media_urls,
        hashtags,
        tags,
        likes_count,
        comments_count,
        is_active,
        created_at
    )
    SELECT
        e.creator_id,
        e.creator_id,
        e.id,
        e.club_id,
        e.college_id,
        'Join us for ' || e.title || ' — registrations are now open on Naami.',
        ARRAY[COALESCE(e.cover_image_url, 'https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=80')],
        COALESCE(e.tags, ARRAY['Campus']),
        COALESCE(e.tags, ARRAY['Campus']),
        5 + MOD(ABS(HASHTEXT(e.id::TEXT || 'likes')), 300),
        1 + MOD(ABS(HASHTEXT(e.id::TEXT || 'comments')), 40),
        TRUE,
        NOW() - ((1 + MOD(ABS(HASHTEXT(e.id::TEXT || 'hours')), 120))::TEXT || ' hours')::INTERVAL
    FROM events e
    WHERE e.title LIKE 'Naami % @ %'
      AND NOT EXISTS (
          SELECT 1
          FROM feed_posts fp
          WHERE fp.event_id = e.id
      );

    -- Reels for discover page (sample subset)
    INSERT INTO reels (
        creator_id,
        college_id,
        club_id,
        event_id,
        video_url,
        thumbnail_url,
        caption,
        tags,
        duration_secs,
        views_count,
        likes_count,
        shares_count,
        is_active,
        created_at,
        updated_at
    )
    SELECT
        e.creator_id,
        e.college_id,
        e.club_id,
        e.id,
        'https://samplelib.com/lib/preview/mp4/sample-5s.mp4',
        COALESCE(e.cover_image_url, 'https://images.unsplash.com/photo-1523580846011-d3a5bc25702b?auto=format&fit=crop&w=1400&q=80'),
        'Highlights from ' || e.title,
        COALESCE(e.tags, ARRAY['Campus']),
        25,
        50 + MOD(ABS(HASHTEXT(e.id::TEXT || 'views')), 3000),
        10 + MOD(ABS(HASHTEXT(e.id::TEXT || 'likes-reel')), 500),
        1 + MOD(ABS(HASHTEXT(e.id::TEXT || 'shares')), 120),
        TRUE,
        NOW() - ((1 + MOD(ABS(HASHTEXT(e.id::TEXT || 'reel-hours')), 240))::TEXT || ' hours')::INTERVAL,
        NOW()
    FROM events e
    WHERE e.title LIKE 'Naami % @ %'
      AND NOT EXISTS (
          SELECT 1
          FROM reels r
          WHERE r.event_id = e.id
      )
    LIMIT 2000;

    -- Highlights for home highlight ring
    INSERT INTO highlights (
        user_id,
        image_url,
        caption,
        duration,
        expires_at,
        is_active,
        created_at
    )
    SELECT
        seed_user,
        'https://images.unsplash.com/photo-1523580846011-d3a5bc25702b?auto=format&fit=crop&w=1200&q=80&sig=' || gs,
        'Campus moment #' || gs,
        24,
        NOW() + INTERVAL '24 hours',
        TRUE,
        NOW() - (gs::TEXT || ' hours')::INTERVAL
    FROM generate_series(1, 8) gs
    WHERE NOT EXISTS (
        SELECT 1
        FROM highlights h
        WHERE h.user_id = seed_user
          AND h.caption = 'Campus moment #' || gs
    );

    -- Notifications for the signed-in user journey
    INSERT INTO notifications (
        user_id,
        title,
        body,
        type,
        data,
        is_read,
        created_at
    )
    SELECT
        seed_user,
        'Recommended Event',
        'New event: ' || e.title,
        'event_recommendation',
        jsonb_build_object('event_id', e.id, 'college_id', e.college_id),
        FALSE,
        NOW() - ((1 + MOD(ABS(HASHTEXT(e.id::TEXT || 'notif-hours')), 168))::TEXT || ' hours')::INTERVAL
    FROM events e
    WHERE e.title LIKE 'Naami % @ %'
      AND NOT EXISTS (
          SELECT 1
          FROM notifications n
          WHERE n.user_id = seed_user
            AND n.type = 'event_recommendation'
            AND n.data->>'event_id' = e.id::TEXT
      )
    LIMIT 500;

    RAISE NOTICE 'Sample content seed completed successfully for Naami pages.';
END $$;
