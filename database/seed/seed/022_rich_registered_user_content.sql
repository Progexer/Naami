-- Seed 022: Realistic registered-user content for Home, Explore, Events, Notifications, and Profile pages.
-- Idempotent: safe to run multiple times.
-- Prerequisite: migrations up to 011_align_schema_with_backend_contract.sql are applied.
-- Legacy cleanup query: run database/seed/seed/022_cleanup_previous_seed_data.sql once
-- to remove older placeholder Seed 022 rows before reseeding.

DO $$
DECLARE
    fallback_college_id UUID;
    fallback_college_name TEXT;
    fallback_college_city TEXT;
    user_rec RECORD;
    seed_club_id UUID;
    seed_key TEXT;
    event_title_1 TEXT;
    event_title_2 TEXT;
    event_title_3 TEXT;
    post_content_1 TEXT;
    post_content_2 TEXT;
    post_content_3 TEXT;
    event_1 UUID;
    event_2 UUID;
    event_3 UUID;
    reg_1 UUID;
    reg_2 UUID;
    reg_3 UUID;
    post_1 UUID;
    post_2 UUID;
    post_3 UUID;
    highlight_idx INT;
    feed_image_pool TEXT[] := ARRAY[
        'https://images.unsplash.com/photo-1519389950473-47ba0277781c',
        'https://images.unsplash.com/photo-1521737604893-d14cc237f11d',
        'https://images.unsplash.com/photo-1551434678-e076c223a692',
        'https://images.unsplash.com/photo-1552664730-d307ca884978',
        'https://images.unsplash.com/photo-1518770660439-4636190af475',
        'https://images.unsplash.com/photo-1504639725590-34d0984388bd',
        'https://images.unsplash.com/photo-1498050108023-c5249f4df085',
        'https://images.unsplash.com/photo-1517433456452-f9633a875f6f',
        'https://images.unsplash.com/photo-1522071820081-009f0129c71c',
        'https://images.unsplash.com/photo-1531497865144-0464ef8fb9a9',
        'https://images.unsplash.com/photo-1556761175-b413da4baf72',
        'https://images.unsplash.com/photo-1522202176988-66273c2fd55f',
        'https://images.unsplash.com/photo-1504384308090-c894fdcc538d',
        'https://images.unsplash.com/photo-1523240795612-9a054b0db644',
        'https://images.unsplash.com/photo-1515169067865-5387ec356754',
        'https://images.unsplash.com/photo-1517245386807-bb43f82c33c4',
        'https://images.unsplash.com/photo-1516117172878-fd2c41f4a759',
        'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee',
        'https://images.unsplash.com/photo-1519389950473-47ba0277781c',
        'https://images.unsplash.com/photo-1526378722484-cc5c7d5b6d36'
    ];
    feed_image_pool_shuffled TEXT[] := ARRAY[
        'https://images.unsplash.com/photo-1498050108023-c5249f4df085',
        'https://images.unsplash.com/photo-1522202176988-66273c2fd55f',
        'https://images.unsplash.com/photo-1552664730-d307ca884978',
        'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee',
        'https://images.unsplash.com/photo-1521737604893-d14cc237f11d',
        'https://images.unsplash.com/photo-1515169067865-5387ec356754',
        'https://images.unsplash.com/photo-1522071820081-009f0129c71c',
        'https://images.unsplash.com/photo-1526378722484-cc5c7d5b6d36',
        'https://images.unsplash.com/photo-1518770660439-4636190af475',
        'https://images.unsplash.com/photo-1523240795612-9a054b0db644',
        'https://images.unsplash.com/photo-1556761175-b413da4baf72',
        'https://images.unsplash.com/photo-1551434678-e076c223a692',
        'https://images.unsplash.com/photo-1517245386807-bb43f82c33c4',
        'https://images.unsplash.com/photo-1519389950473-47ba0277781c',
        'https://images.unsplash.com/photo-1531497865144-0464ef8fb9a9',
        'https://images.unsplash.com/photo-1504639725590-34d0984388bd',
        'https://images.unsplash.com/photo-1516117172878-fd2c41f4a759',
        'https://images.unsplash.com/photo-1517433456452-f9633a875f6f',
        'https://images.unsplash.com/photo-1504384308090-c894fdcc538d',
        'https://images.unsplash.com/photo-1519389950473-47ba0277781c'
    ];
    feed_pair_idx INT;
    feed_image_1 TEXT;
    feed_image_2 TEXT;
    has_followee_columns BOOLEAN := FALSE;
    has_user_follows_table BOOLEAN := FALSE;
BEGIN
    SELECT
        id,
        name,
        COALESCE(city, 'Campus City')
    INTO
        fallback_college_id,
        fallback_college_name,
        fallback_college_city
    FROM colleges
    ORDER BY created_at ASC
    LIMIT 1;

    IF fallback_college_id IS NULL THEN
        RAISE NOTICE 'Seed 022 skipped: no colleges found.';
        RETURN;
    END IF;

    -- Ensure colleges have basic branding fields for Explore and profile cards.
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

    SELECT EXISTS (
        SELECT 1
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'follows'
          AND column_name = 'followee_id'
    )
    INTO has_followee_columns;

    SELECT (to_regclass('public.user_follows') IS NOT NULL)
    INTO has_user_follows_table;

    -- Seed 20 realistic user profiles using available auth users.
    IF to_regclass('auth.users') IS NOT NULL THEN
        BEGIN
            INSERT INTO auth.users (id, email, aud, role, created_at, updated_at)
            SELECT
                uuid_generate_v4(),
                users.email,
                'authenticated',
                'authenticated',
                NOW(),
                NOW()
            FROM (
                VALUES
                    ('aarav.shah@naami.ac.in', 'Aarav Shah', 'aarav.shah', 'B.Tech Computer Science', '4th Year', 'Indian Institute of Technology Bombay'),
                    ('isha.malhotra@naami.ac.in', 'Isha Malhotra', 'isha.malhotra', 'B.Tech Electronics', '3rd Year', 'Indian Institute of Technology Delhi'),
                    ('samarth.kapoor@naami.ac.in', 'Samarth Kapoor', 'samarth.kapoor', 'B.Tech Data Science', '2nd Year', 'Indian Institute of Technology Madras'),
                    ('neha.patel@naami.ac.in', 'Neha Patel', 'neha.patel', 'BBA', '2nd Year', 'Bennett University'),
                    ('tanvi.singh@naami.ac.in', 'Tanvi Singh', 'tanvi.singh', 'B.Tech Computer Science', '4th Year', 'Vellore Institute of Technology'),
                    ('vikram.jain@naami.ac.in', 'Vikram Jain', 'vikram.jain', 'B.Tech Mechanical Engineering', '3rd Year', 'National Institute of Technology Trichy'),
                    ('maya.ray@naami.ac.in', 'Maya Ray', 'maya.ray', 'B.Des', '1st Year', 'National Institute of Fashion Technology'),
                    ('arjun.verma@naami.ac.in', 'Arjun Verma', 'arjun.verma', 'MBA', '1st Year', 'Delhi Technological University'),
                    ('priya.kumar@naami.ac.in', 'Priya Kumar', 'priya.kumar', 'B.Sc Data Science', '3rd Year', 'Birla Institute of Technology and Science Pilani'),
                    ('kiran.gupta@naami.ac.in', 'Kiran Gupta', 'kiran.gupta', 'B.Tech Civil Engineering', '4th Year', 'Indian Institute of Technology Kanpur'),
                    ('shruti.nanda@naami.ac.in', 'Shruti Nanda', 'shruti.nanda', 'B.Tech Chemical Engineering', '2nd Year', 'Anna University'),
                    ('rohan.mehta@naami.ac.in', 'Rohan Mehta', 'rohan.mehta', 'B.Tech Computer Science', '1st Year', 'Anna University'),
                    ('shivani.pandey@naami.ac.in', 'Shivani Pandey', 'shivani.pandey', 'B.Com', '2nd Year', 'University of Mumbai'),
                    ('aman.singh@naami.ac.in', 'Aman Singh', 'aman.singh', 'BBA', '3rd Year', 'Amity University, Noida'),
                    ('neelima.desai@naami.ac.in', 'Neelima Desai', 'neelima.desai', 'M.Tech AI', '1st Year', 'Indian Institute of Science Bangalore'),
                    ('dadia.joshi@naami.ac.in', 'Dadia Joshi', 'dadia.joshi', 'B.Tech Aerospace', '2nd Year', 'Indian Institute of Technology Kharagpur'),
                    ('manav.nair@naami.ac.in', 'Manav Nair', 'manav.nair', 'B.Tech Electronics', '4th Year', 'National Institute of Technology Warangal'),
                    ('kavya.menon@naami.ac.in', 'Kavya Menon', 'kavya.menon', 'B.Des', '3rd Year', 'Symbiosis International University'),
                    ('rhea.bhatia@naami.ac.in', 'Rhea Bhatia', 'rhea.bhatia', 'B.Tech Computer Science', '3rd Year', 'Manipal Academy of Higher Education'),
                    ('aditya.sahni@naami.ac.in', 'Aditya Sahni', 'aditya.sahni', 'B.Tech Information Technology', '4th Year', 'Jawaharlal Nehru University'),
                    ('seeduser@naami.ac.in', 'Seed User', 'seeduser', 'B.Tech Computer Science', '4th Year', 'Bennett University')
            ) AS users(email, full_name, username, course, year, college_name)
            WHERE NOT EXISTS (
                SELECT 1
                FROM auth.users au
                WHERE lower(au.email) = lower(users.email)
            );
        EXCEPTION WHEN OTHERS THEN
            RAISE NOTICE 'Skipping auth.users creation for seed 022 users: %', SQLERRM;
        END;

        WITH seed_users AS (
            SELECT
                au.id,
                users.email,
                users.full_name AS name,
                users.username,
                users.course,
                users.year,
                COALESCE(c.id, fallback_college_id) AS college_id,
                COALESCE(c.name, fallback_college_name) AS college_name,
                COALESCE(c.city, fallback_college_city) AS college_city
            FROM (
                VALUES
                    ('aarav.shah@naami.ac.in', 'Aarav Shah', 'aarav.shah', 'B.Tech Computer Science', '4th Year', 'Indian Institute of Technology Bombay'),
                    ('isha.malhotra@naami.ac.in', 'Isha Malhotra', 'isha.malhotra', 'B.Tech Electronics', '3rd Year', 'Indian Institute of Technology Delhi'),
                    ('samarth.kapoor@naami.ac.in', 'Samarth Kapoor', 'samarth.kapoor', 'B.Tech Data Science', '2nd Year', 'Indian Institute of Technology Madras'),
                    ('neha.patel@naami.ac.in', 'Neha Patel', 'neha.patel', 'BBA', '2nd Year', 'Bennett University'),
                    ('tanvi.singh@naami.ac.in', 'Tanvi Singh', 'tanvi.singh', 'B.Tech Computer Science', '4th Year', 'Vellore Institute of Technology'),
                    ('vikram.jain@naami.ac.in', 'Vikram Jain', 'vikram.jain', 'B.Tech Mechanical Engineering', '3rd Year', 'National Institute of Technology Trichy'),
                    ('maya.ray@naami.ac.in', 'Maya Ray', 'maya.ray', 'B.Des', '1st Year', 'National Institute of Fashion Technology'),
                    ('arjun.verma@naami.ac.in', 'Arjun Verma', 'arjun.verma', 'MBA', '1st Year', 'Delhi Technological University'),
                    ('priya.kumar@naami.ac.in', 'Priya Kumar', 'priya.kumar', 'B.Sc Data Science', '3rd Year', 'Birla Institute of Technology and Science Pilani'),
                    ('kiran.gupta@naami.ac.in', 'Kiran Gupta', 'kiran.gupta', 'B.Tech Civil Engineering', '4th Year', 'Indian Institute of Technology Kanpur'),
                    ('shruti.nanda@naami.ac.in', 'Shruti Nanda', 'shruti.nanda', 'B.Tech Chemical Engineering', '2nd Year', 'Anna University'),
                    ('rohan.mehta@naami.ac.in', 'Rohan Mehta', 'rohan.mehta', 'B.Tech Computer Science', '1st Year', 'Anna University'),
                    ('shivani.pandey@naami.ac.in', 'Shivani Pandey', 'shivani.pandey', 'B.Com', '2nd Year', 'University of Mumbai'),
                    ('aman.singh@naami.ac.in', 'Aman Singh', 'aman.singh', 'BBA', '3rd Year', 'Amity University, Noida'),
                    ('neelima.desai@naami.ac.in', 'Neelima Desai', 'neelima.desai', 'M.Tech AI', '1st Year', 'Indian Institute of Science Bangalore'),
                    ('dadia.joshi@naami.ac.in', 'Dadia Joshi', 'dadia.joshi', 'B.Tech Aerospace', '2nd Year', 'Indian Institute of Technology Kharagpur'),
                    ('manav.nair@naami.ac.in', 'Manav Nair', 'manav.nair', 'B.Tech Electronics', '4th Year', 'National Institute of Technology Warangal'),
                    ('kavya.menon@naami.ac.in', 'Kavya Menon', 'kavya.menon', 'B.Des', '3rd Year', 'Symbiosis International University'),
                    ('rhea.bhatia@naami.ac.in', 'Rhea Bhatia', 'rhea.bhatia', 'B.Tech Computer Science', '3rd Year', 'Manipal Academy of Higher Education'),
                    ('aditya.sahni@naami.ac.in', 'Aditya Sahni', 'aditya.sahni', 'B.Tech Information Technology', '4th Year', 'Jawaharlal Nehru University'),
                    ('seeduser@naami.ac.in', 'Seed User', 'seeduser', 'B.Tech Computer Science', '4th Year', 'Bennett University')
            ) AS users(email, full_name, username, course, year, college_name)
            JOIN auth.users au ON lower(au.email) = lower(users.email)
            LEFT JOIN colleges c ON lower(c.name) = lower(users.college_name)
        )
        INSERT INTO users (
            id,
            email,
            name,
            username,
            college_id,
            course,
            year,
            avatar_url,
            bio,
            is_verified,
            created_at,
            updated_at
        )
        SELECT
            su.id,
            su.email,
            su.name,
            su.username,
            su.college_id,
            su.course,
            su.year,
            'https://api.dicebear.com/9.x/avataaars/svg?seed=' || replace(lower(su.username), '.', '-'),
            'Exploring campus life, events, and opportunities with Naami.',
            TRUE,
            NOW(),
            NOW()
        FROM seed_users su
        WHERE NOT EXISTS (
            SELECT 1
            FROM users u
            WHERE u.id = su.id
        );
    END IF;

    -- Ensure every existing event has complete datetime + media fields for UI cards.
    UPDATE events
    SET
        start_at = COALESCE(start_at, start_date, NOW() + INTERVAL '7 days'),
        end_at = COALESCE(end_at, end_date, COALESCE(start_at, start_date, NOW() + INTERVAL '7 days') + INTERVAL '3 hours'),
        start_date = COALESCE(start_date, start_at, NOW() + INTERVAL '7 days'),
        end_date = COALESCE(end_date, end_at, COALESCE(start_at, start_date, NOW() + INTERVAL '7 days') + INTERVAL '3 hours'),
        registration_deadline = COALESCE(
            registration_deadline,
            COALESCE(start_at, start_date, NOW() + INTERVAL '7 days') - INTERVAL '1 day'
        ),
        cover_image_url = COALESCE(
            cover_image_url,
            poster_url,
            'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(id::TEXT || '-cover'))
        ),
        poster_url = COALESCE(
            poster_url,
            cover_image_url,
            'https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=1200&q=80&sig=' || ABS(HASHTEXT(id::TEXT || '-poster'))
        ),
        tags = CASE
            WHEN tags IS NULL OR CARDINALITY(tags) = 0 THEN ARRAY['Campus']
            ELSE tags
        END,
        status = CASE
            WHEN status = 'published' THEN 'approved'
            ELSE status
        END;

    -- Ensure every feed post has at least one media URL.
    UPDATE feed_posts fp
    SET media_urls = ARRAY[
        COALESCE(
            (SELECT e.cover_image_url FROM events e WHERE e.id = fp.event_id),
            'https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1200&q=80&sig=' || ABS(HASHTEXT(fp.id::TEXT || '-post'))
        )
    ]
    WHERE fp.media_urls IS NULL OR CARDINALITY(fp.media_urls) = 0;

    FOR user_rec IN
        SELECT
            u.id,
            u.email,
            COALESCE(
                NULLIF(u.name, ''),
                INITCAP(REPLACE(REPLACE(SPLIT_PART(u.email, '@', 1), '.', ' '), '_', ' '))
            ) AS name,
            COALESCE(NULLIF(u.username, ''), SPLIT_PART(u.email, '@', 1)) AS username,
            COALESCE(u.college_id, fallback_college_id) AS college_id,
            COALESCE(
                c.name,
                fallback_college_name,
                'Campus College'
            ) AS college_name,
            COALESCE(
                c.city,
                fallback_college_city,
                'Campus City'
            ) AS college_city,
            COALESCE(
                NULLIF(u.course, ''),
                (
                    ARRAY[
                        'B.Tech Computer Science',
                        'B.Tech Mechanical Engineering',
                        'BBA',
                        'MBA',
                        'B.Sc Data Science'
                    ]
                )[1 + MOD(ABS(HASHTEXT(u.id::TEXT || '-course')), 5)]
            ) AS course,
            COALESCE(
                NULLIF(u.year, ''),
                (
                    ARRAY['1st Year', '2nd Year', '3rd Year', '4th Year']
                )[1 + MOD(ABS(HASHTEXT(u.id::TEXT || '-year')), 4)]
            ) AS year,
            ROW_NUMBER() OVER (ORDER BY u.created_at ASC) AS seed_rank
        FROM users u
        LEFT JOIN colleges c ON c.id = u.college_id
        ORDER BY u.created_at ASC
    LOOP
        seed_key := SUBSTRING(REPLACE(user_rec.id::TEXT, '-', '') FROM 1 FOR 8);
        feed_image_1 := NULL;
        feed_image_2 := NULL;

        IF user_rec.seed_rank BETWEEN 1 AND 10 THEN
            feed_pair_idx := user_rec.seed_rank - 1;
            feed_image_1 := feed_image_pool[1 + (feed_pair_idx * 2)];
            feed_image_2 := feed_image_pool[2 + (feed_pair_idx * 2)];
        ELSIF user_rec.seed_rank BETWEEN 11 AND 20 THEN
            feed_pair_idx := user_rec.seed_rank - 11;
            feed_image_1 := feed_image_pool_shuffled[1 + (feed_pair_idx * 2)];
            feed_image_2 := feed_image_pool_shuffled[2 + (feed_pair_idx * 2)];
        END IF;

        IF feed_image_1 IS NULL OR feed_image_2 IS NULL THEN
            feed_pair_idx := MOD(ABS(HASHTEXT(user_rec.id::TEXT || '-feed-img')), 10);
            feed_image_1 := feed_image_pool[1 + (feed_pair_idx * 2)];
            feed_image_2 := feed_image_pool[2 + (feed_pair_idx * 2)];
        END IF;

        -- Profile completeness for /users/me and sidebar/profile widgets.
        UPDATE users
        SET
            name = COALESCE(NULLIF(users.name, ''), user_rec.name),
            username = COALESCE(NULLIF(users.username, ''), user_rec.username),
            college_id = COALESCE(users.college_id, user_rec.college_id),
            course = COALESCE(NULLIF(users.course, ''), user_rec.course),
            year = COALESCE(NULLIF(users.year, ''), user_rec.year),
            avatar_url = COALESCE(users.avatar_url, 'https://api.dicebear.com/9.x/avataaars/svg?seed=' || seed_key),
            bio = COALESCE(
                NULLIF(users.bio, ''),
                'Building on-campus experiences through Naami events, collaborations, and projects.'
            ),
            updated_at = NOW()
        WHERE users.id = user_rec.id;

        INSERT INTO user_points (user_id, total_points, updated_at)
        VALUES (user_rec.id, 1200 + MOD(ABS(HASHTEXT(seed_key || '-points')), 2400), NOW())
        ON CONFLICT (user_id) DO UPDATE
        SET
            total_points = EXCLUDED.total_points,
            updated_at = NOW();

        INSERT INTO user_skills (user_id, skill, created_at)
        SELECT user_rec.id, seed_skill.skill, NOW() - (seed_skill.idx || ' days')::INTERVAL
        FROM (
            VALUES
                (1, 'React'),
                (2, 'Node.js'),
                (3, 'Public Speaking'),
                (4, 'Design Thinking')
        ) AS seed_skill(idx, skill)
        WHERE NOT EXISTS (
            SELECT 1
            FROM user_skills us
            WHERE us.user_id = user_rec.id
              AND LOWER(us.skill) = LOWER(seed_skill.skill)
        );

        INSERT INTO user_interests (user_id, tag, score, updated_at)
        VALUES
            (user_rec.id, 'Hackathon', 8.8, NOW()),
            (user_rec.id, 'Workshop', 7.9, NOW()),
            (user_rec.id, 'Cultural', 7.2, NOW())
        ON CONFLICT (user_id, tag) DO UPDATE
        SET
            score = GREATEST(user_interests.score, EXCLUDED.score),
            updated_at = NOW();

        SELECT id
        INTO seed_club_id
        FROM clubs
        WHERE college_id = user_rec.college_id
                    AND category IN ('tech', 'academic', 'cultural', 'other')
        ORDER BY created_at ASC
        LIMIT 1;

        IF seed_club_id IS NULL THEN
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
            VALUES (
                user_rec.college_id,
                user_rec.college_name || ' Innovation Cell',
                'Student-led innovation community focused on projects, events, and campus collaboration.',
                'https://api.dicebear.com/9.x/shapes/svg?seed=club-' || seed_key,
                'tech',
                user_rec.id,
                0,
                0,
                NOW(),
                NOW()
            )
            RETURNING id INTO seed_club_id;
        END IF;

        event_title_1 := user_rec.college_name || ' AI Buildathon 2026';
        event_title_2 := user_rec.college_name || ' Cultural Night 2026';
        event_title_3 := user_rec.college_name || ' Product Design Sprint';

        post_content_1 := 'Registrations are now open for ' || event_title_1 || '. Form your team and apply today.';
        post_content_2 := 'Backstage preparations are live for ' || event_title_2 || '. Performers and creators are ready.';
        post_content_3 := 'Agenda is now out for ' || event_title_3 || '. Mentors, practical sessions, and portfolio reviews included.';

        INSERT INTO events (
            title,
            description,
            college_id,
            club_id,
            created_by,
            creator_id,
            category,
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
            requires_approval,
            poster_url,
            cover_image_url,
            tags,
            is_sponsored,
            promotion_priority,
            eligibility,
            eligible_college_id,
            registrations_count,
            created_at,
            updated_at
        )
        SELECT
            event_title_1,
            'Build and ship AI-first prototypes with mentor support, live jury feedback, and campus showcase rounds.',
            user_rec.college_id,
            seed_club_id,
            user_rec.id,
            user_rec.id,
            'tech',
            'approved',
            'Innovation Hall, ' || user_rec.college_name,
            date_trunc('day', NOW()) + INTERVAL '4 days' + INTERVAL '10 hours',
            date_trunc('day', NOW()) + INTERVAL '4 days' + INTERVAL '18 hours',
            date_trunc('day', NOW()) + INTERVAL '4 days' + INTERVAL '10 hours',
            date_trunc('day', NOW()) + INTERVAL '4 days' + INTERVAL '18 hours',
            date_trunc('day', NOW()) + INTERVAL '3 days' + INTERVAL '23 hours',
            FALSE,
            0,
            'INR',
            450,
            FALSE,
            'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(seed_key || '-event1-poster')),
            'https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(seed_key || '-event1-cover')),
            ARRAY['Hackathon', 'AI', 'Innovation'],
            TRUE,
            95,
            'all',
            NULL,
            0,
            NOW(),
            NOW()
        WHERE NOT EXISTS (
            SELECT 1
            FROM events e
            WHERE e.creator_id = user_rec.id
              AND e.title = event_title_1
        );

        INSERT INTO events (
            title,
            description,
            college_id,
            club_id,
            created_by,
            creator_id,
            category,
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
            requires_approval,
            poster_url,
            cover_image_url,
            tags,
            is_sponsored,
            promotion_priority,
            eligibility,
            eligible_college_id,
            registrations_count,
            created_at,
            updated_at
        )
        SELECT
            event_title_2,
            'A curated campus showcase featuring music, dance, theatre, and student creator performances.',
            user_rec.college_id,
            seed_club_id,
            user_rec.id,
            user_rec.id,
            'cultural',
            'approved',
            'Open Amphitheatre, ' || user_rec.college_city,
            date_trunc('day', NOW()) + INTERVAL '7 days' + INTERVAL '17 hours',
            date_trunc('day', NOW()) + INTERVAL '7 days' + INTERVAL '22 hours',
            date_trunc('day', NOW()) + INTERVAL '7 days' + INTERVAL '17 hours',
            date_trunc('day', NOW()) + INTERVAL '7 days' + INTERVAL '22 hours',
            date_trunc('day', NOW()) + INTERVAL '6 days' + INTERVAL '23 hours',
            TRUE,
            299,
            'INR',
            1200,
            FALSE,
            'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(seed_key || '-event2-poster')),
            'https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(seed_key || '-event2-cover')),
            ARRAY['Cultural', 'Music', 'Campus'],
            TRUE,
            70,
            'all',
            NULL,
            0,
            NOW(),
            NOW()
        WHERE NOT EXISTS (
            SELECT 1
            FROM events e
            WHERE e.creator_id = user_rec.id
              AND e.title = event_title_2
        );

        INSERT INTO events (
            title,
            description,
            college_id,
            club_id,
            created_by,
            creator_id,
            category,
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
            requires_approval,
            poster_url,
            cover_image_url,
            tags,
            is_sponsored,
            promotion_priority,
            eligibility,
            eligible_college_id,
            registrations_count,
            created_at,
            updated_at
        )
        SELECT
            event_title_3,
            'Hands-on product workshop focused on shipping MVPs, user research, and portfolio-ready case studies.',
            user_rec.college_id,
            seed_club_id,
            user_rec.id,
            user_rec.id,
            'academic',
            'approved',
            'Product Lab, ' || user_rec.college_name,
            date_trunc('day', NOW()) + INTERVAL '10 days' + INTERVAL '11 hours',
            date_trunc('day', NOW()) + INTERVAL '10 days' + INTERVAL '15 hours',
            date_trunc('day', NOW()) + INTERVAL '10 days' + INTERVAL '11 hours',
            date_trunc('day', NOW()) + INTERVAL '10 days' + INTERVAL '15 hours',
            date_trunc('day', NOW()) + INTERVAL '9 days' + INTERVAL '23 hours',
            FALSE,
            0,
            'INR',
            180,
            TRUE,
            'https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(seed_key || '-event3-poster')),
            'https://images.unsplash.com/photo-1523580846011-d3a5bc25702b?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(seed_key || '-event3-cover')),
            ARRAY['Workshop', 'Product', 'Career'],
            FALSE,
            40,
            'college_only',
            user_rec.college_id,
            0,
            NOW(),
            NOW()
        WHERE NOT EXISTS (
            SELECT 1
            FROM events e
            WHERE e.creator_id = user_rec.id
              AND e.title = event_title_3
        );

        SELECT id INTO event_1 FROM events WHERE creator_id = user_rec.id AND title = event_title_1 LIMIT 1;
        SELECT id INTO event_2 FROM events WHERE creator_id = user_rec.id AND title = event_title_2 LIMIT 1;
        SELECT id INTO event_3 FROM events WHERE creator_id = user_rec.id AND title = event_title_3 LIMIT 1;

        reg_1 := NULL;
        reg_2 := NULL;
        reg_3 := NULL;

        IF has_followee_columns THEN
            INSERT INTO follows (follower_id, entity_id, entity_type, followee_id, followee_type, created_at)
            VALUES (user_rec.id, user_rec.college_id, 'college', user_rec.college_id, 'college', NOW() - INTERVAL '7 days')
            ON CONFLICT (follower_id, entity_id, entity_type)
            DO UPDATE SET
                followee_id = EXCLUDED.followee_id,
                followee_type = EXCLUDED.followee_type;

            INSERT INTO follows (follower_id, entity_id, entity_type, followee_id, followee_type, created_at)
            VALUES (user_rec.id, seed_club_id, 'club', seed_club_id, 'club', NOW() - INTERVAL '6 days')
            ON CONFLICT (follower_id, entity_id, entity_type)
            DO UPDATE SET
                followee_id = EXCLUDED.followee_id,
                followee_type = EXCLUDED.followee_type;

            IF event_1 IS NOT NULL THEN
                INSERT INTO follows (follower_id, entity_id, entity_type, followee_id, followee_type, created_at)
                VALUES (user_rec.id, event_1, 'event', event_1, 'event', NOW() - INTERVAL '5 days')
                ON CONFLICT (follower_id, entity_id, entity_type)
                DO UPDATE SET
                    followee_id = EXCLUDED.followee_id,
                    followee_type = EXCLUDED.followee_type;
            END IF;
        ELSE
            INSERT INTO follows (follower_id, entity_id, entity_type, created_at)
            VALUES (user_rec.id, user_rec.college_id, 'college', NOW() - INTERVAL '7 days')
            ON CONFLICT (follower_id, entity_id, entity_type) DO NOTHING;

            INSERT INTO follows (follower_id, entity_id, entity_type, created_at)
            VALUES (user_rec.id, seed_club_id, 'club', NOW() - INTERVAL '6 days')
            ON CONFLICT (follower_id, entity_id, entity_type) DO NOTHING;

            IF event_1 IS NOT NULL THEN
                INSERT INTO follows (follower_id, entity_id, entity_type, created_at)
                VALUES (user_rec.id, event_1, 'event', NOW() - INTERVAL '5 days')
                ON CONFLICT (follower_id, entity_id, entity_type) DO NOTHING;
            END IF;
        END IF;

        IF event_1 IS NOT NULL THEN
            INSERT INTO registrations (event_id, user_id, status, attended, registered_at, updated_at)
            VALUES (
                event_1,
                user_rec.id,
                'approved',
                FALSE,
                NOW() - INTERVAL '5 days',
                NOW() - INTERVAL '5 days'
            )
            ON CONFLICT (event_id, user_id) DO UPDATE
            SET
                status = EXCLUDED.status,
                attended = EXCLUDED.attended,
                registered_at = EXCLUDED.registered_at,
                updated_at = NOW()
            RETURNING id INTO reg_1;
        END IF;

        IF event_2 IS NOT NULL THEN
            INSERT INTO registrations (event_id, user_id, status, attended, registered_at, updated_at)
            VALUES (
                event_2,
                user_rec.id,
                'pending',
                FALSE,
                NOW() - INTERVAL '3 days',
                NOW() - INTERVAL '3 days'
            )
            ON CONFLICT (event_id, user_id) DO UPDATE
            SET
                status = EXCLUDED.status,
                attended = EXCLUDED.attended,
                registered_at = EXCLUDED.registered_at,
                updated_at = NOW()
            RETURNING id INTO reg_2;
        END IF;

        IF event_3 IS NOT NULL THEN
            INSERT INTO registrations (event_id, user_id, status, attended, registered_at, updated_at)
            VALUES (
                event_3,
                user_rec.id,
                'cancelled',
                FALSE,
                NOW() - INTERVAL '1 day',
                NOW() - INTERVAL '1 day'
            )
            ON CONFLICT (event_id, user_id) DO UPDATE
            SET
                status = EXCLUDED.status,
                attended = EXCLUDED.attended,
                registered_at = EXCLUDED.registered_at,
                updated_at = NOW()
            RETURNING id INTO reg_3;
        END IF;

        IF reg_1 IS NOT NULL THEN
            INSERT INTO qr_tickets (
                registration_id,
                user_id,
                event_id,
                qr_url,
                is_used,
                entry_state,
                created_at,
                last_scanned_at
            )
            SELECT
                reg_1,
                user_rec.id,
                event_1,
                'https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=NAAMI-' || reg_1,
                FALSE,
                'out',
                NOW() - INTERVAL '2 days',
                NOW() - INTERVAL '2 days'
            WHERE NOT EXISTS (
                SELECT 1
                FROM qr_tickets qt
                WHERE qt.registration_id = reg_1
            );
        END IF;

        IF reg_2 IS NOT NULL THEN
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
                reg_2,
                user_rec.id,
                event_2,
                299,
                'INR',
                'pending',
                NOW() - INTERVAL '3 days'
            WHERE NOT EXISTS (
                SELECT 1
                FROM payments p
                WHERE p.registration_id = reg_2
            );
        END IF;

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
            user_rec.id,
            user_rec.id,
            event_1,
            seed_club_id,
            user_rec.college_id,
            post_content_1,
            ARRAY[
                feed_image_1,
                feed_image_2
            ],
            ARRAY['Hackathon', 'AI'],
            ARRAY['Hackathon', 'AI'],
            60 + MOD(ABS(HASHTEXT(seed_key || '-likes1')), 120),
            8 + MOD(ABS(HASHTEXT(seed_key || '-comments1')), 24),
            TRUE,
            NOW() - INTERVAL '2 days'
        WHERE event_1 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM feed_posts fp
              WHERE fp.creator_id = user_rec.id
                AND fp.event_id = event_1
                                AND fp.content = post_content_1
          );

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
            user_rec.id,
            user_rec.id,
            event_2,
            seed_club_id,
            user_rec.college_id,
            post_content_2,
            ARRAY[
                feed_image_1,
                feed_image_2
            ],
            ARRAY['Cultural', 'Music'],
            ARRAY['Cultural', 'Music'],
            40 + MOD(ABS(HASHTEXT(seed_key || '-likes2')), 90),
            5 + MOD(ABS(HASHTEXT(seed_key || '-comments2')), 18),
            TRUE,
            NOW() - INTERVAL '36 hours'
        WHERE event_2 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM feed_posts fp
              WHERE fp.creator_id = user_rec.id
                AND fp.event_id = event_2
                                AND fp.content = post_content_2
          );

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
            user_rec.id,
            user_rec.id,
            event_3,
            seed_club_id,
            user_rec.college_id,
            post_content_3,
            ARRAY[
                feed_image_1,
                feed_image_2
            ],
            ARRAY['Workshop', 'Product'],
            ARRAY['Workshop', 'Product'],
            30 + MOD(ABS(HASHTEXT(seed_key || '-likes3')), 70),
            4 + MOD(ABS(HASHTEXT(seed_key || '-comments3')), 12),
            TRUE,
            NOW() - INTERVAL '20 hours'
        WHERE event_3 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM feed_posts fp
              WHERE fp.creator_id = user_rec.id
                AND fp.event_id = event_3
                                AND fp.content = post_content_3
          );

        SELECT id INTO post_1
        FROM feed_posts
        WHERE creator_id = user_rec.id
          AND event_id = event_1
                    AND content = post_content_1
        ORDER BY created_at DESC
        LIMIT 1;

        SELECT id INTO post_2
        FROM feed_posts
        WHERE creator_id = user_rec.id
          AND event_id = event_2
                    AND content = post_content_2
        ORDER BY created_at DESC
        LIMIT 1;

        SELECT id INTO post_3
        FROM feed_posts
        WHERE creator_id = user_rec.id
          AND event_id = event_3
                    AND content = post_content_3
        ORDER BY created_at DESC
        LIMIT 1;

        IF post_1 IS NOT NULL THEN
            INSERT INTO post_likes (user_id, post_id, created_at)
            VALUES (user_rec.id, post_1, NOW() - INTERVAL '30 hours')
            ON CONFLICT (user_id, post_id) DO NOTHING;

            INSERT INTO saved_posts (user_id, post_id, created_at)
            VALUES (user_rec.id, post_1, NOW() - INTERVAL '28 hours')
            ON CONFLICT (user_id, post_id) DO NOTHING;

            INSERT INTO post_comments (post_id, user_id, text, created_at)
            SELECT post_1, user_rec.id, 'Booked! Looking forward to this one.', NOW() - INTERVAL '26 hours'
            WHERE NOT EXISTS (
                SELECT 1
                FROM post_comments pc
                WHERE pc.post_id = post_1
                  AND pc.user_id = user_rec.id
                  AND pc.text = 'Booked! Looking forward to this one.'
            );
        END IF;

        IF post_2 IS NOT NULL THEN
            INSERT INTO post_likes (user_id, post_id, created_at)
            VALUES (user_rec.id, post_2, NOW() - INTERVAL '18 hours')
            ON CONFLICT (user_id, post_id) DO NOTHING;
        END IF;

        IF post_3 IS NOT NULL THEN
            INSERT INTO saved_posts (user_id, post_id, created_at)
            VALUES (user_rec.id, post_3, NOW() - INTERVAL '10 hours')
            ON CONFLICT (user_id, post_id) DO NOTHING;
        END IF;

        FOR highlight_idx IN 1..4 LOOP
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
                user_rec.id,
                CASE highlight_idx
                    WHEN 1 THEN 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1200&q=80&sig='
                    WHEN 2 THEN 'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1200&q=80&sig='
                    WHEN 3 THEN 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=1200&q=80&sig='
                    ELSE 'https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1200&q=80&sig='
                END || ABS(HASHTEXT(seed_key || '-story-' || highlight_idx::TEXT)),
                CASE highlight_idx
                    WHEN 1 THEN 'Hackathon prep at ' || user_rec.college_name
                    WHEN 2 THEN 'Campus stage check-in at ' || user_rec.college_name
                    WHEN 3 THEN 'Workshop snapshots from ' || user_rec.college_name
                    ELSE 'Creator moments from ' || user_rec.college_name
                END,
                24,
                NOW() + INTERVAL '24 hours',
                TRUE,
                NOW() - (highlight_idx || ' hours')::INTERVAL
            WHERE NOT EXISTS (
                SELECT 1
                FROM highlights h
                WHERE h.user_id = user_rec.id
                  AND h.caption = CASE highlight_idx
                      WHEN 1 THEN 'Hackathon prep at ' || user_rec.college_name
                      WHEN 2 THEN 'Campus stage check-in at ' || user_rec.college_name
                      WHEN 3 THEN 'Workshop snapshots from ' || user_rec.college_name
                      ELSE 'Creator moments from ' || user_rec.college_name
                  END
            );
        END LOOP;

        INSERT INTO notifications (user_id, title, body, type, data, is_read, created_at)
        SELECT
            user_rec.id,
                        'Registration Confirmed',
            'Your seat is confirmed for ' || event_title_1 || '.',
            'registration_update',
                        jsonb_build_object('source', 'seed_022_realistic', 'slot', 'registration', 'event_id', event_1),
            FALSE,
            NOW() - INTERVAL '12 hours'
        WHERE event_1 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM notifications n
              WHERE n.user_id = user_rec.id
                                AND n.data->>'source' = 'seed_022_realistic'
                                AND n.data->>'slot' = 'registration'
                                AND n.data->>'event_id' = event_1::TEXT
          );

        INSERT INTO notifications (user_id, title, body, type, data, is_read, created_at)
        SELECT
            user_rec.id,
                        'Event Reminder',
            event_title_2 || ' starts soon. Keep your pass ready.',
            'event_reminder',
                        jsonb_build_object('source', 'seed_022_realistic', 'slot', 'reminder', 'event_id', event_2),
            FALSE,
            NOW() - INTERVAL '8 hours'
        WHERE event_2 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM notifications n
              WHERE n.user_id = user_rec.id
                                AND n.data->>'source' = 'seed_022_realistic'
                                AND n.data->>'slot' = 'reminder'
                                AND n.data->>'event_id' = event_2::TEXT
          );

        INSERT INTO notifications (user_id, title, body, type, data, is_read, created_at)
        SELECT
            user_rec.id,
                        'Payment Update',
            'Payment for ' || event_title_2 || ' is pending confirmation.',
            'payment_success',
                        jsonb_build_object('source', 'seed_022_realistic', 'slot', 'payment', 'event_id', event_2),
            TRUE,
            NOW() - INTERVAL '6 hours'
        WHERE event_2 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM notifications n
              WHERE n.user_id = user_rec.id
                                AND n.data->>'source' = 'seed_022_realistic'
                                AND n.data->>'slot' = 'payment'
                                AND n.data->>'event_id' = event_2::TEXT
          );

        INSERT INTO notifications (user_id, title, body, type, data, is_read, created_at)
        SELECT
            user_rec.id,
                        'Recommended for You',
            'Recommended for you: ' || event_title_3 || '.',
            'event_recommendation',
                        jsonb_build_object('source', 'seed_022_realistic', 'slot', 'recommendation', 'event_id', event_3),
            FALSE,
            NOW() - INTERVAL '3 hours'
        WHERE event_3 IS NOT NULL
          AND NOT EXISTS (
              SELECT 1
              FROM notifications n
              WHERE n.user_id = user_rec.id
                                AND n.data->>'source' = 'seed_022_realistic'
                                AND n.data->>'slot' = 'recommendation'
                                AND n.data->>'event_id' = event_3::TEXT
          );
    END LOOP;

    -- Refresh seeduser home feed with fresh spotlight posts.
    <<seeduser_spotlight_block>>
    DECLARE
        seed_user_id UUID;
        seed_college_id UUID;
        seed_club_id UUID;
        seed_event_1 UUID;
        seed_event_2 UUID;
    BEGIN
        SELECT id, college_id INTO seed_user_id, seed_college_id
        FROM users
        WHERE lower(email) = 'seeduser@naami.ac.in'
        LIMIT 1;

        IF seed_user_id IS NOT NULL THEN
            SELECT id INTO seed_club_id
            FROM clubs
            WHERE college_id = seed_college_id
            ORDER BY created_at ASC
            LIMIT 1;

            SELECT id INTO seed_event_1
            FROM events
            WHERE creator_id = seed_user_id
            ORDER BY created_at DESC
            LIMIT 1;

            SELECT id INTO seed_event_2
            FROM events
            WHERE creator_id = seed_user_id
            ORDER BY created_at DESC
            OFFSET 1
            LIMIT 1;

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
                seed_user_id,
                seed_user_id,
                seed_event_1,
                seed_club_id,
                seed_college_id,
                'Seed Spotlight: Bennett University AMA and creator drop-in tonight.',
                ARRAY[
                    feed_image_pool_shuffled[19],
                    feed_image_pool_shuffled[20]
                ],
                ARRAY['Spotlight', 'Campus'],
                ARRAY['Spotlight', 'Campus'],
                120 + MOD(ABS(HASHTEXT(seed_user_id::TEXT || '-seeduser-spotlight-1')), 220),
                12 + MOD(ABS(HASHTEXT(seed_user_id::TEXT || '-seeduser-spotlight-1-comments')), 40),
                TRUE,
                NOW() - INTERVAL '2 hours'
            WHERE NOT EXISTS (
                SELECT 1
                FROM feed_posts fp
                WHERE fp.creator_id = seed_user_id
                  AND fp.content = 'Seed Spotlight: Bennett University AMA and creator drop-in tonight.'
            );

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
                seed_user_id,
                seed_user_id,
                seed_event_2,
                seed_club_id,
                seed_college_id,
                'Seed Spotlight: New reels and event recaps are live now.',
                ARRAY[
                    feed_image_pool_shuffled[17],
                    feed_image_pool_shuffled[18]
                ],
                ARRAY['Reels', 'Updates'],
                ARRAY['Reels', 'Updates'],
                95 + MOD(ABS(HASHTEXT(seed_user_id::TEXT || '-seeduser-spotlight-2')), 180),
                9 + MOD(ABS(HASHTEXT(seed_user_id::TEXT || '-seeduser-spotlight-2-comments')), 30),
                TRUE,
                NOW() - INTERVAL '90 minutes'
            WHERE NOT EXISTS (
                SELECT 1
                FROM feed_posts fp
                WHERE fp.creator_id = seed_user_id
                  AND fp.content = 'Seed Spotlight: New reels and event recaps are live now.'
            );
        END IF;
    END seeduser_spotlight_block;

    -- Ensure the first 100 colleges each have at least two upcoming approved events.
    <<college_seed_block>>
    DECLARE
        college_row RECORD;
        college_event_count INT;
        college_creator_id UUID;
        college_club_id UUID;
        college_event_id UUID;
        college_event_title TEXT;
        college_event_desc TEXT;
        college_event_tags TEXT[];
        college_event_paid BOOLEAN;
        college_event_price NUMERIC(10,2);
        college_event_priority INT;
        slot_idx INT;
    BEGIN
        FOR college_row IN
            SELECT id, name, city
            FROM colleges
            ORDER BY created_at ASC
            LIMIT 100
        LOOP
            SELECT COUNT(*) INTO college_event_count
            FROM events
            WHERE college_id = college_row.id
              AND status = 'approved'
              AND COALESCE(start_at, start_date) >= NOW();

            IF college_event_count < 2 THEN
                SELECT id INTO college_creator_id
                FROM users
                WHERE college_id = college_row.id
                ORDER BY created_at ASC
                LIMIT 1;

                IF college_creator_id IS NULL THEN
                    SELECT id INTO college_creator_id
                    FROM users
                    ORDER BY created_at ASC
                    LIMIT 1;
                END IF;

                SELECT id INTO college_club_id
                FROM clubs
                WHERE college_id = college_row.id
                ORDER BY created_at ASC
                LIMIT 1;

                IF college_club_id IS NULL AND college_creator_id IS NOT NULL THEN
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
                    ) VALUES (
                        college_row.id,
                        college_row.name || ' Campus Collective',
                        'A student-led club powering events and campus connections at ' || college_row.name || '.',
                        'https://api.dicebear.com/9.x/shapes/svg?seed=' || replace(lower(college_row.name || '-collective'), ' ', '-'),
                        'other',
                        college_creator_id,
                        0,
                        0,
                        NOW(),
                        NOW()
                    ) RETURNING id INTO college_club_id;
                END IF;

                FOR slot_idx IN college_event_count + 1..2 LOOP
                    IF slot_idx = 1 THEN
                        college_event_title := college_row.name || ' Campus Connect 2026';
                        college_event_desc := 'Join students from across disciplines at ' || college_row.name || ' for a hands-on innovation showcase and idea exchange.';
                        college_event_tags := ARRAY['Innovation', 'Networking', 'Campus'];
                        college_event_paid := FALSE;
                        college_event_price := 0;
                        college_event_priority := 55;
                    ELSE
                        college_event_title := college_row.name || ' Spring Showcase 2026';
                        college_event_desc := 'A celebration of campus culture, creative performances, and student-led showcases at ' || college_row.name || '.';
                        college_event_tags := ARRAY['Cultural', 'Music', 'Campus'];
                        college_event_paid := TRUE;
                        college_event_price := 199;
                        college_event_priority := 45;
                    END IF;

                    INSERT INTO events (
                        title,
                        description,
                        college_id,
                        club_id,
                        created_by,
                        creator_id,
                        category,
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
                        requires_approval,
                        poster_url,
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
                        college_event_title,
                        college_event_desc,
                        college_row.id,
                        college_club_id,
                        college_creator_id,
                        college_creator_id,
                        CASE WHEN slot_idx = 1 THEN 'academic' ELSE 'cultural' END,
                        'approved',
                        college_row.city || ' Campus Grounds',
                        date_trunc('day', NOW()) + INTERVAL '8 days' + ((slot_idx - 1) * INTERVAL '2 days') + INTERVAL '11 hours',
                        date_trunc('day', NOW()) + INTERVAL '8 days' + ((slot_idx - 1) * INTERVAL '2 days') + INTERVAL '16 hours',
                        date_trunc('day', NOW()) + INTERVAL '8 days' + ((slot_idx - 1) * INTERVAL '2 days') + INTERVAL '11 hours',
                        date_trunc('day', NOW()) + INTERVAL '8 days' + ((slot_idx - 1) * INTERVAL '2 days') + INTERVAL '16 hours',
                        date_trunc('day', NOW()) + INTERVAL '7 days' + ((slot_idx - 1) * INTERVAL '2 days') + INTERVAL '23 hours',
                        college_event_paid,
                        college_event_price,
                        'INR',
                        500,
                        FALSE,
                        'https://images.unsplash.com/photo-1523580846011-d3a5bc25702b?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(college_row.id::TEXT || college_event_title || '-poster')),
                        'https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(college_row.id::TEXT || college_event_title || '-cover')),
                        college_event_tags,
                        slot_idx = 1,
                        college_event_priority,
                        'all',
                        0,
                        NOW(),
                        NOW()
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM events e
                        WHERE e.college_id = college_row.id
                          AND e.title = college_event_title
                    );

                    SELECT id INTO college_event_id
                    FROM events
                    WHERE college_id = college_row.id
                      AND title = college_event_title
                    LIMIT 1;

                    IF college_event_id IS NOT NULL THEN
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
                            college_creator_id,
                            college_creator_id,
                            college_event_id,
                            college_club_id,
                            college_row.id,
                            'Happening soon at ' || college_row.name || ': ' || college_event_title || '. Register now.',
                            ARRAY[
                                'https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&w=1200&q=80&sig=' || ABS(HASHTEXT(college_event_id::TEXT || '-post1'))
                            ],
                            college_event_tags,
                            college_event_tags,
                            20 + MOD(ABS(HASHTEXT(college_event_id::TEXT || '-likes')), 120),
                            3 + MOD(ABS(HASHTEXT(college_event_id::TEXT || '-comments')), 18),
                            TRUE,
                            NOW() - INTERVAL '6 hours'
                        WHERE NOT EXISTS (
                            SELECT 1
                            FROM feed_posts fp
                            WHERE fp.event_id = college_event_id
                        );
                    END IF;
                END LOOP;
            END IF;
        END LOOP;
    END college_seed_block;

    -- Bennett University gets 20 additional featured campus events.
    <<bennett_seed_block>>
    DECLARE
        bennett_college_id UUID;
        bennett_creator_id UUID;
        bennett_club_id UUID;
        bennett_event_id UUID;
        bennett_event_title TEXT;
        bennett_event_desc TEXT;
        bennett_event_tags TEXT[];
        bennett_event_paid BOOLEAN;
        bennett_event_price NUMERIC(10,2);
        bennett_event_priority INT;
        slot_idx INT;
    BEGIN
        SELECT id INTO bennett_college_id
        FROM colleges
        WHERE lower(name) = 'bennett university'
        LIMIT 1;

        IF bennett_college_id IS NOT NULL THEN
            SELECT id INTO bennett_creator_id
            FROM users
            WHERE college_id = bennett_college_id
            ORDER BY created_at ASC
            LIMIT 1;

            IF bennett_creator_id IS NULL THEN
                SELECT id INTO bennett_creator_id
                FROM users
                ORDER BY created_at ASC
                LIMIT 1;
            END IF;

            SELECT id INTO bennett_club_id
            FROM clubs
            WHERE college_id = bennett_college_id
            ORDER BY created_at ASC
            LIMIT 1;

            IF bennett_club_id IS NULL AND bennett_creator_id IS NOT NULL THEN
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
                ) VALUES (
                    bennett_college_id,
                    'Bennett Campus Collective',
                    'A dynamic campus club for Bennett University students and events.',
                    'https://api.dicebear.com/9.x/shapes/svg?seed=bennett-club',
                    'other',
                    bennett_creator_id,
                    0,
                    0,
                    NOW(),
                    NOW()
                ) RETURNING id INTO bennett_club_id;
            END IF;

            FOR slot_idx IN 1..20 LOOP
                bennett_event_title := 'Bennett University ' ||
                    CASE
                        WHEN slot_idx % 5 = 1 THEN 'Hackathon ' || slot_idx
                        WHEN slot_idx % 5 = 2 THEN 'Startup Expo ' || slot_idx
                        WHEN slot_idx % 5 = 3 THEN 'Culture Fest ' || slot_idx
                        WHEN slot_idx % 5 = 4 THEN 'Design Sprint ' || slot_idx
                        ELSE 'Innovation Summit ' || slot_idx
                    END;

                bennett_event_desc := 'Experience Bennett University events with live workshops, competitions, and campus celebrations. This is event ' || slot_idx || ' in our curated flagship lineup.';
                bennett_event_tags := ARRAY[
                    CASE
                        WHEN slot_idx % 5 = 1 THEN 'Hackathon'
                        WHEN slot_idx % 5 = 2 THEN 'Startup'
                        WHEN slot_idx % 5 = 3 THEN 'Cultural'
                        WHEN slot_idx % 5 = 4 THEN 'Design'
                        ELSE 'Innovation'
                    END,
                    'Bennett',
                    'Campus'
                ];
                bennett_event_paid := (slot_idx % 3 = 0);
                bennett_event_price := CASE WHEN bennett_event_paid THEN 299.00 ELSE 0.00 END;
                bennett_event_priority := 100 - slot_idx;

                INSERT INTO events (
                    title,
                    description,
                    college_id,
                    club_id,
                    created_by,
                    creator_id,
                    category,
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
                    requires_approval,
                    poster_url,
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
                    bennett_event_title,
                    bennett_event_desc,
                    bennett_college_id,
                    bennett_club_id,
                    bennett_creator_id,
                    bennett_creator_id,
                    CASE
                        WHEN slot_idx % 5 = 1 THEN 'tech'
                        WHEN slot_idx % 5 = 2 THEN 'academic'
                        WHEN slot_idx % 5 = 3 THEN 'cultural'
                        WHEN slot_idx % 5 = 4 THEN 'academic'
                        ELSE 'tech'
                    END,
                    'approved',
                    'Bennett University Campus, Greater Noida',
                    date_trunc('day', NOW()) + INTERVAL '3 days' + ((slot_idx - 1) * INTERVAL '1 days') + INTERVAL '11 hours',
                    date_trunc('day', NOW()) + INTERVAL '3 days' + ((slot_idx - 1) * INTERVAL '1 days') + INTERVAL '17 hours',
                    date_trunc('day', NOW()) + INTERVAL '3 days' + ((slot_idx - 1) * INTERVAL '1 days') + INTERVAL '11 hours',
                    date_trunc('day', NOW()) + INTERVAL '3 days' + ((slot_idx - 1) * INTERVAL '1 days') + INTERVAL '17 hours',
                    date_trunc('day', NOW()) + INTERVAL '2 days' + ((slot_idx - 1) * INTERVAL '1 days') + INTERVAL '23 hours',
                    bennett_event_paid,
                    bennett_event_price,
                    'INR',
                    350,
                    FALSE,
                    'https://images.unsplash.com/photo-1488358191519-e21cc028cb29?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(bennett_event_title || '-poster')),
                    'https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=1400&q=80&sig=' || ABS(HASHTEXT(bennett_event_title || '-cover')),
                    bennett_event_tags,
                    slot_idx <= 10,
                    bennett_event_priority,
                    'all',
                    0,
                    NOW(),
                    NOW()
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM events e
                    WHERE e.college_id = bennett_college_id
                      AND e.title = bennett_event_title
                );

                SELECT id INTO bennett_event_id
                FROM events
                WHERE college_id = bennett_college_id
                  AND title = bennett_event_title
                LIMIT 1;

                IF bennett_event_id IS NOT NULL THEN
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
                        bennett_creator_id,
                        bennett_creator_id,
                        bennett_event_id,
                        bennett_club_id,
                        bennett_college_id,
                        'Bennett University event announced: ' || bennett_event_title || '. Book your spot today.',
                        ARRAY[
                            'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=1200&q=80&sig=' || ABS(HASHTEXT(bennett_event_id::TEXT || '-post'))
                        ],
                        bennett_event_tags,
                        bennett_event_tags,
                        45 + MOD(ABS(HASHTEXT(bennett_event_id::TEXT || '-likes')), 120),
                        6 + MOD(ABS(HASHTEXT(bennett_event_id::TEXT || '-comments')), 22),
                        TRUE,
                        NOW() - INTERVAL '8 hours'
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM feed_posts fp
                        WHERE fp.event_id = bennett_event_id
                    );
                END IF;
            END LOOP;
        END IF;
    END bennett_seed_block;

    -- Ensure Discover/Reels has content tied to upcoming events.
    <<reels_seed_block>>
    DECLARE
        reel_source RECORD;
        reel_creator_id UUID;
        reel_college_id UUID;
        reel_club_id UUID;
    BEGIN
        FOR reel_source IN
            SELECT
                e.id,
                e.title,
                e.cover_image_url,
                e.tags,
                e.college_id,
                e.club_id,
                e.creator_id,
                e.start_at,
                e.created_at,
                e.promotion_priority
            FROM events e
            WHERE e.status = 'approved'
              AND COALESCE(e.start_at, e.start_date) >= NOW() - INTERVAL '2 days'
            ORDER BY e.promotion_priority DESC, e.start_at ASC NULLS LAST, e.created_at DESC
            LIMIT 120
        LOOP
            reel_creator_id := reel_source.creator_id;
            reel_college_id := reel_source.college_id;
            reel_club_id := reel_source.club_id;

            IF reel_creator_id IS NULL THEN
                SELECT id INTO reel_creator_id
                FROM users
                ORDER BY created_at ASC
                LIMIT 1;
            END IF;

            IF reel_college_id IS NULL AND reel_creator_id IS NOT NULL THEN
                SELECT college_id INTO reel_college_id
                FROM users
                WHERE id = reel_creator_id;
            END IF;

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
                reel_creator_id,
                reel_college_id,
                reel_club_id,
                reel_source.id,
                'https://samplelib.com/lib/preview/mp4/sample-5s.mp4',
                COALESCE(
                    reel_source.cover_image_url,
                    'https://images.unsplash.com/photo-1523580846011-d3a5bc25702b?auto=format&fit=crop&w=1400&q=80'
                ),
                'Highlights from ' || reel_source.title,
                COALESCE(reel_source.tags, ARRAY['Campus']),
                20 + MOD(ABS(HASHTEXT(reel_source.id::TEXT || '-reel-duration')), 45),
                50 + MOD(ABS(HASHTEXT(reel_source.id::TEXT || '-reel-views')), 3500),
                10 + MOD(ABS(HASHTEXT(reel_source.id::TEXT || '-reel-likes')), 800),
                2 + MOD(ABS(HASHTEXT(reel_source.id::TEXT || '-reel-shares')), 200),
                TRUE,
                NOW() - (MOD(ABS(HASHTEXT(reel_source.id::TEXT || '-reel-hours')), 168) || ' hours')::INTERVAL,
                NOW()
            WHERE reel_creator_id IS NOT NULL
              AND NOT EXISTS (
                  SELECT 1
                  FROM reels r
                  WHERE r.event_id = reel_source.id
              );
        END LOOP;
    END reels_seed_block;

    -- Build a small user-to-user follow graph so connections/followers are non-zero.
    IF has_user_follows_table THEN
        WITH ranked AS (
            SELECT
                id,
                ROW_NUMBER() OVER (ORDER BY created_at ASC) AS rn,
                COUNT(*) OVER () AS total_rows
            FROM users
        )
        INSERT INTO user_follows (follower_id, followee_id, created_at, updated_at)
        SELECT
            r1.id,
            r2.id,
            NOW() - INTERVAL '4 days',
            NOW() - INTERVAL '4 days'
        FROM ranked r1
        JOIN ranked r2
          ON r2.rn = CASE WHEN r1.rn = r1.total_rows THEN 1 ELSE r1.rn + 1 END
        WHERE r1.id <> r2.id
        ON CONFLICT (follower_id, followee_id) DO NOTHING;
    END IF;

    -- Ensure the seed user follows all colleges, clubs, events, and users.
    DECLARE
        seed_user_id UUID;
    BEGIN
        SELECT id INTO seed_user_id
        FROM users
        WHERE lower(email) = 'seeduser@naami.ac.in'
        LIMIT 1;

        IF seed_user_id IS NOT NULL THEN
            IF has_followee_columns THEN
                INSERT INTO follows (follower_id, entity_id, entity_type, followee_id, followee_type, created_at)
                SELECT seed_user_id, c.id, 'college', c.id, 'college', NOW() - INTERVAL '2 days'
                FROM colleges c
                ON CONFLICT (follower_id, entity_id, entity_type)
                DO UPDATE SET followee_id = EXCLUDED.followee_id, followee_type = EXCLUDED.followee_type;

                INSERT INTO follows (follower_id, entity_id, entity_type, followee_id, followee_type, created_at)
                SELECT seed_user_id, c.id, 'club', c.id, 'club', NOW() - INTERVAL '2 days'
                FROM clubs c
                ON CONFLICT (follower_id, entity_id, entity_type)
                DO UPDATE SET followee_id = EXCLUDED.followee_id, followee_type = EXCLUDED.followee_type;

                INSERT INTO follows (follower_id, entity_id, entity_type, followee_id, followee_type, created_at)
                SELECT seed_user_id, e.id, 'event', e.id, 'event', NOW() - INTERVAL '2 days'
                FROM events e
                ON CONFLICT (follower_id, entity_id, entity_type)
                DO UPDATE SET followee_id = EXCLUDED.followee_id, followee_type = EXCLUDED.followee_type;

            ELSE
                INSERT INTO follows (follower_id, entity_id, entity_type, created_at)
                SELECT seed_user_id, c.id, 'college', NOW() - INTERVAL '2 days'
                FROM colleges c
                ON CONFLICT (follower_id, entity_id, entity_type) DO NOTHING;

                INSERT INTO follows (follower_id, entity_id, entity_type, created_at)
                SELECT seed_user_id, c.id, 'club', NOW() - INTERVAL '2 days'
                FROM clubs c
                ON CONFLICT (follower_id, entity_id, entity_type) DO NOTHING;

                INSERT INTO follows (follower_id, entity_id, entity_type, created_at)
                SELECT seed_user_id, e.id, 'event', NOW() - INTERVAL '2 days'
                FROM events e
                ON CONFLICT (follower_id, entity_id, entity_type) DO NOTHING;

            END IF;

            IF has_user_follows_table THEN
                INSERT INTO user_follows (follower_id, followee_id, created_at, updated_at)
                SELECT seed_user_id, u.id, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days'
                FROM users u
                WHERE u.id <> seed_user_id
                ON CONFLICT (follower_id, followee_id) DO NOTHING;
            END IF;
        END IF;
    END;

        -- Keep clubs.events_count aligned with seeded events.
        UPDATE clubs c
        SET events_count = COALESCE(src.cnt, 0)
        FROM (
                SELECT club_id, COUNT(*)::INT AS cnt
                FROM events
                WHERE club_id IS NOT NULL
                    AND status = 'approved'
                GROUP BY club_id
        ) src
        WHERE c.id = src.club_id;

        UPDATE clubs c
        SET events_count = 0
        WHERE NOT EXISTS (
                SELECT 1
                FROM events e
                WHERE e.club_id = c.id
                    AND e.status = 'approved'
        );

    -- Keep registrations_count accurate for all events.
    UPDATE events e
    SET registrations_count = COALESCE(src.cnt, 0)
    FROM (
        SELECT event_id, COUNT(*)::INT AS cnt
        FROM registrations
        WHERE status <> 'cancelled'
        GROUP BY event_id
    ) src
    WHERE e.id = src.event_id;

    UPDATE events e
    SET registrations_count = 0
    WHERE NOT EXISTS (
        SELECT 1
        FROM registrations r
        WHERE r.event_id = e.id
          AND r.status <> 'cancelled'
    );

    RAISE NOTICE 'Seed 022 realistic content completed. Users enriched: %', (SELECT COUNT(*) FROM users);
END $$;
