-- Seed 021: Populate events and registrations for seeduser@naami.ac.in
-- Goal: Ensure seeduser has registered, pending, and saved events on their My Events page

-- Get user ID for seeduser@naami.ac.in
DO $$
DECLARE
    seed_user_id UUID;
    iitb_college_id UUID;
    event_id_1 UUID;
    event_id_2 UUID;
    event_id_3 UUID;
    event_id_4 UUID;
    event_id_5 UUID;
    event_id_6 UUID;
    event_id_7 UUID;
    event_id_8 UUID;
    tech_club_id UUID;
BEGIN
    -- Get seeduser ID
    SELECT id INTO seed_user_id FROM auth.users WHERE email = 'seeduser@naami.ac.in' LIMIT 1;
    
    IF seed_user_id IS NULL THEN
        RAISE NOTICE 'seeduser@naami.ac.in not found in auth.users. Please create this user first.';
        RETURN;
    END IF;

    -- Ensure user record in public.users
    INSERT INTO public.users (id, email, name, username, is_verified)
    VALUES (seed_user_id, 'seeduser@naami.ac.in', 'Seed User', 'seeduser', TRUE)
    ON CONFLICT (id) DO NOTHING;

    -- Get IIT Bombay college
    SELECT id INTO iitb_college_id FROM colleges WHERE name = 'Indian Institute of Technology Bombay' LIMIT 1;
    
    IF iitb_college_id IS NULL THEN
        RAISE NOTICE 'IIT Bombay not found. Skipping event creation.';
        RETURN;
    END IF;

    -- Get or create tech club
    SELECT id INTO tech_club_id FROM clubs WHERE college_id = iitb_college_id AND category = 'tech' LIMIT 1;
    
    IF tech_club_id IS NULL THEN
        INSERT INTO clubs (college_id, name, description, category, created_by)
        VALUES (iitb_college_id, 'IIT Bombay Tech Club', 'Official Tech Club', 'tech', seed_user_id)
        RETURNING id INTO tech_club_id;
    END IF;

    -- ═══════════════════════════════════════════════════════════════════════
    -- CREATE EVENTS (8 events to match mock data)
    -- ═══════════════════════════════════════════════════════════════════════

    -- Event 1: Global AI Hackathon 2026 (APPROVED)
    INSERT INTO events (
        title, description, college_id, club_id, created_by, category, status,
        venue, start_date, end_date, is_paid, price, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'Global AI Hackathon 2026',
        'The biggest AI hackathon of the year. Build the future with Generative AI. Featuring top mentors from tech industry, ₹50,000 prize pool.',
        iitb_college_id, tech_club_id, seed_user_id, 'tech', 'published',
        'IIT Bombay, CSE Block',
        '2026-04-18 09:00:00+00'::timestamptz,
        '2026-04-19 17:00:00+00'::timestamptz,
        FALSE, 0, 200, TRUE,
        'https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&q=80&w=800',
        145
    ) RETURNING id INTO event_id_1;

    -- Event 2: Spring Symphony: Music Night (APPROVED)
    INSERT INTO events (
        title, description, college_id, created_by, category, status,
        venue, start_date, is_paid, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'Spring Symphony: Music Night',
        'An evening of classical and contemporary fusion music featuring the college choir and special guests.',
        iitb_college_id, seed_user_id, 'cultural', 'published',
        'Convocation Hall, IIT Bombay',
        '2026-04-20 18:00:00+00'::timestamptz,
        FALSE, 500, FALSE,
        'https://images.unsplash.com/photo-1514525253361-b83f859b73c0?auto=format&fit=crop&q=80&w=800',
        342
    ) RETURNING id INTO event_id_2;

    -- Event 3: Full Stack Web Dev Masterclass (PENDING)
    INSERT INTO events (
        title, description, college_id, club_id, created_by, category, status,
        venue, start_date, end_date, is_paid, price, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'Full Stack Web Dev Masterclass',
        'Intensive 2-day workshop on React, Node.js, and MongoDB with live projects.',
        iitb_college_id, tech_club_id, seed_user_id, 'tech', 'published',
        'BITS Pilani, Computer Lab',
        '2026-04-22 10:00:00+00'::timestamptz,
        '2026-04-23 17:00:00+00'::timestamptz,
        TRUE, 500, 50, TRUE,
        'https://images.unsplash.com/photo-1587620962725-abab7fe55159?auto=format&fit=crop&q=80&w=800',
        48
    ) RETURNING id INTO event_id_3;

    -- Event 4: Data Science Olympiad 2026
    INSERT INTO events (
        title, description, college_id, created_by, category, status,
        venue, start_date, is_paid, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'Data Science Olympiad 2026',
        'Compete in real-world data science challenges. Show your analytical skills.',
        iitb_college_id, seed_user_id, 'tech', 'published',
        'Delhi University, DB Block',
        '2026-04-25 09:00:00+00'::timestamptz,
        FALSE, 150, FALSE,
        'https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&q=80&w=800',
        87
    ) RETURNING id INTO event_id_4;

    -- Event 5: UI/UX Design Fundamentals
    INSERT INTO events (
        title, description, college_id, club_id, created_by, category, status,
        venue, start_date, end_date, is_paid, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'UI/UX Design Fundamentals',
        'Learn design principles, Figma, and creating amazing user experiences.',
        iitb_college_id, tech_club_id, seed_user_id, 'tech', 'published',
        'IIIT Hyderabad, Design Lab',
        '2026-04-24 14:00:00+00'::timestamptz,
        '2026-04-24 17:00:00+00'::timestamptz,
        FALSE, 80, FALSE,
        'https://images.unsplash.com/photo-1561070791-2526d30994b5?auto=format&fit=crop&q=80&w=800',
        52
    ) RETURNING id INTO event_id_5;

    -- Event 6: Techvarsity 2026 - Annual Tech Fest
    INSERT INTO events (
        title, description, college_id, created_by, category, status,
        venue, start_date, end_date, is_paid, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'Techvarsity 2026 - Annual Tech Fest',
        'Biggest tech fest of the year with hackathons, workshops, and performances. Prize pool: ₹5,00,000',
        iitb_college_id, seed_user_id, 'tech', 'published',
        'IIT Madras Campus',
        '2026-05-05 08:00:00+00'::timestamptz,
        '2026-05-07 22:00:00+00'::timestamptz,
        FALSE, 2000, FALSE,
        'https://images.unsplash.com/photo-1488358191519-e21cc028cb29?auto=format&fit=crop&q=80&w=800',
        1248
    ) RETURNING id INTO event_id_6;

    -- Event 7: Stand-up Comedy Night
    INSERT INTO events (
        title, description, college_id, created_by, category, status,
        venue, start_date, is_paid, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'Stand-up Comedy Night',
        'Featuring top comedians from across India. Comedy, laughter, and fun!',
        iitb_college_id, seed_user_id, 'cultural', 'published',
        'Savitribai Phule Pune University, Auditorium',
        '2026-04-21 20:00:00+00'::timestamptz,
        FALSE, 300, FALSE,
        'https://images.unsplash.com/photo-1501781426061-cb6f9a6505ee?auto=format&fit=crop&q=80&w=800',
        156
    ) RETURNING id INTO event_id_7;

    -- Event 8: BlockChain Innovation Hackathon
    INSERT INTO events (
        title, description, college_id, club_id, created_by, category, status,
        venue, start_date, end_date, is_paid, price, max_seats, requires_approval,
        poster_url, registrations_count
    ) VALUES (
        'BlockChain Innovation Hackathon',
        '24-hour hackathon focused on blockchain and Web3 technologies. Prize: ₹1,00,000',
        iitb_college_id, tech_club_id, seed_user_id, 'tech', 'published',
        'IIT Kharagpur, Tech Hub',
        '2026-04-26 00:00:00+00'::timestamptz,
        '2026-04-27 23:59:00+00'::timestamptz,
        FALSE, 0, 100, TRUE,
        'https://images.unsplash.com/photo-1639322537228-1c148147ae0e?auto=format&fit=crop&q=80&w=800',
        62
    ) RETURNING id INTO event_id_8;

    -- ═══════════════════════════════════════════════════════════════════════
    -- CREATE REGISTRATIONS FOR SEEDUSER
    -- ═══════════════════════════════════════════════════════════════════════

    -- Registration 1: Global AI Hackathon (APPROVED - Within 3 days, shows as "Confirmed")
    INSERT INTO registrations (event_id, user_id, status, registered_at)
    VALUES (event_id_1, seed_user_id, 'approved', NOW() - INTERVAL '2 days')
    ON CONFLICT (event_id, user_id) DO NOTHING;

    -- Registration 2: Spring Symphony (APPROVED - Shows as "Confirmed")
    INSERT INTO registrations (event_id, user_id, status, registered_at)
    VALUES (event_id_2, seed_user_id, 'approved', NOW() - INTERVAL '3 days')
    ON CONFLICT (event_id, user_id) DO NOTHING;

    -- Registration 3: Full Stack Web Dev (PENDING - Shows as "Awaiting Approval")
    INSERT INTO registrations (event_id, user_id, status, registered_at)
    VALUES (event_id_3, seed_user_id, 'pending', NOW() - INTERVAL '1 day')
    ON CONFLICT (event_id, user_id) DO NOTHING;

    -- Registration 4: Data Science Olympiad (PENDING - Shows as "Awaiting Approval")
    INSERT INTO registrations (event_id, user_id, status, registered_at)
    VALUES (event_id_4, seed_user_id, 'pending', NOW())
    ON CONFLICT (event_id, user_id) DO NOTHING;

    RAISE NOTICE 'Successfully seeded events and registrations for seeduser@naami.ac.in';
    RAISE NOTICE '  - 2 APPROVED events (Global AI Hackathon 2026, Spring Symphony)';
    RAISE NOTICE '  - 2 PENDING events (Full Stack Web Dev, Data Science Olympiad)';
    RAISE NOTICE '  - 4 additional events created for browsing';
    RAISE NOTICE 'Total: 8 events created, 4 registrations for seeduser';

END $$;
