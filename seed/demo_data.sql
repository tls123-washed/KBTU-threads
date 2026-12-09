-- Demo data for Campus Threads (local review database only).
-- Run AFTER `python -m server.manage migrate` on an EMPTY database.
-- All demo accounts share the demo password from seed/README.md. Never load this into a production database.

BEGIN;

DO $$
DECLARE
    demo_hash CONSTANT TEXT := '$2b$12$EhRopJdHeTcPcn5nwn9iM..ZwOY7hPp1K3rPWe0sdWV6bYl5NT4lu';
    site INT := (SELECT faculty_id FROM public.faculties WHERE short_name = 'SITE');
    bs INT := (SELECT faculty_id FROM public.faculties WHERE short_name = 'BS');
    sam INT := (SELECT faculty_id FROM public.faculties WHERE short_name = 'SAM');
    admin_id INT; organizer_id INT; aruzhan INT; daniyar INT; madina INT; timur INT;
    it_club INT; debate INT; esports INT;
    p1 INT; p2 INT; p3 INT; p4 INT; p5 INT;
    hackathon INT; career INT; fair INT; past_meetup INT; past_lecture INT;
BEGIN
    IF EXISTS (SELECT 1 FROM public.users WHERE username LIKE 'demo.%') THEN
        RAISE EXCEPTION 'Demo data is already loaded. Use an empty database.';
    END IF;

    -- Accounts: 1 site moderator (admin), 1 event organizer, 4 students.
    SELECT user_id INTO admin_id FROM campus_api.create_domain_student(
        'demo.admin', 'demo.admin@kbtu.kz', demo_hash, 'Admin', 'Campus', 3, site);
    SELECT user_id INTO organizer_id FROM campus_api.create_domain_student(
        'demo.organizer', 'demo.organizer@kbtu.kz', demo_hash, 'Aigerim', 'Sultanova', 3, bs);
    SELECT user_id INTO aruzhan FROM campus_api.create_domain_student(
        'demo.student', 'demo.student@kbtu.kz', demo_hash, 'Aruzhan', 'Nurlanova', 1, site);
    SELECT user_id INTO daniyar FROM campus_api.create_domain_student(
        'demo.daniyar', 'demo.daniyar@kbtu.kz', demo_hash, 'Daniyar', 'Abenov', 2, site);
    SELECT user_id INTO madina FROM campus_api.create_domain_student(
        'demo.madina', 'demo.madina@kbtu.kz', demo_hash, 'Madina', 'Seitkali', 2, sam);
    SELECT user_id INTO timur FROM campus_api.create_domain_student(
        'demo.timur', 'demo.timur@kbtu.kz', demo_hash, 'Timur', 'Zhakupov', 4, bs);

    PERFORM campus_api.change_moderator('demo.admin', TRUE);
    PERFORM campus_api.grant_event_organizer('demo.organizer');
    UPDATE public.users SET bio = 'First-year SITE student. Looking for a hackathon team.' WHERE user_id = aruzhan;
    UPDATE public.users SET bio = 'President of the KBTU Debate Club.' WHERE user_id = organizer_id;

    -- Communities (the creator becomes the community admin).
    it_club := campus_api.create_community(daniyar, 'KBTU IT Club', 'Coding nights, hackathons and study groups.');
    debate := campus_api.create_community(organizer_id, 'Debate Club', 'Weekly debates in English and Russian.');
    esports := campus_api.create_community(timur, 'KBTU Esports', 'CS2 and Dota 2 teams of the university.');
    CALL campus_api.set_membership(aruzhan, it_club, TRUE);
    CALL campus_api.set_membership(madina, it_club, TRUE);
    CALL campus_api.set_membership(aruzhan, debate, TRUE);
    CALL campus_api.set_membership(daniyar, esports, TRUE);

    -- Threads, replies and hashtags.
    SELECT post_id INTO p1 FROM campus_api.publish_post(aruzhan, NULL, NULL,
        'Looking for teammates for the winter #hackathon. Frontend + Python welcome! #teammates', FALSE,
        ARRAY['hackathon', 'teammates']);
    SELECT post_id INTO p2 FROM campus_api.publish_post(daniyar, it_club, NULL,
        'IT Club study night on Thursday: PostgreSQL indexes and FastAPI. Bring your laptop. #database #study', FALSE,
        ARRAY['database', 'study']);
    SELECT post_id INTO p3 FROM campus_api.publish_post(madina, NULL, NULL,
        'Who else is preparing for the Calculus final? Let us make a study group in the library. #study #finals', FALSE,
        ARRAY['finals', 'study']);
    SELECT post_id INTO p4 FROM campus_api.publish_post(organizer_id, debate, NULL,
        'Debate Club tournament registration is open. Tickets are in the Events tab. #debate', FALSE,
        ARRAY['debate']);
    SELECT post_id INTO p5 FROM campus_api.publish_post(timur, NULL, NULL,
        'The canteen on the 2nd floor now has a quiet zone. Perfect before exams. #campuslife', TRUE,
        ARRAY['campuslife']);
    PERFORM campus_api.publish_post(daniyar, NULL, p1, 'I can do the backend part, DM me!', FALSE, ARRAY[]::TEXT[]);
    PERFORM campus_api.publish_post(madina, NULL, p1, 'Count me in for design and slides.', FALSE, ARRAY[]::TEXT[]);
    PERFORM campus_api.publish_post(aruzhan, NULL, p3, 'Yes! Room 312, Saturday at 12:00?', FALSE, ARRAY[]::TEXT[]);

    PERFORM campus_api.set_like(u, p, TRUE)
    FROM unnest(ARRAY[daniyar, madina, timur, organizer_id]) u, unnest(ARRAY[p1, p3]) p;
    PERFORM campus_api.set_like(aruzhan, p2, TRUE);
    PERFORM campus_api.set_like(madina, p4, TRUE);

    CALL campus_api.set_follow(aruzhan, daniyar, TRUE);
    CALL campus_api.set_follow(aruzhan, madina, TRUE);
    CALL campus_api.set_follow(daniyar, aruzhan, TRUE);
    CALL campus_api.set_follow(madina, organizer_id, TRUE);
    CALL campus_api.set_follow(timur, aruzhan, TRUE);

    -- Upcoming events (relative to the moment the seed runs).
    INSERT INTO public.events (title, description, venue, starts_at, capacity, organizer_id) VALUES
        ('Winter Hackathon 2026', '24-hour team hackathon. Teams of 3-4 students.', 'KBTU, Main hall',
         (date_trunc('day', now() AT TIME ZONE 'Asia/Almaty') + interval '3 days 15 hours') AT TIME ZONE 'Asia/Almaty', 40, organizer_id)
        RETURNING event_id INTO hackathon;
    INSERT INTO public.events (title, description, venue, starts_at, capacity, organizer_id) VALUES
        ('Career Day: IT companies', 'Meet recruiters from Kazakhstan IT companies.', 'KBTU, Room 202',
         (date_trunc('day', now() AT TIME ZONE 'Asia/Almaty') + interval '6 days 11 hours') AT TIME ZONE 'Asia/Almaty', 60, admin_id)
        RETURNING event_id INTO career;
    INSERT INTO public.events (title, description, venue, starts_at, capacity, organizer_id) VALUES
        ('Debate Club Tournament', 'British Parliamentary format, English and Russian rounds.', 'KBTU, Room 305',
         (date_trunc('day', now() AT TIME ZONE 'Asia/Almaty') + interval '9 days 14 hours') AT TIME ZONE 'Asia/Almaty', 3, organizer_id)
        RETURNING event_id INTO fair;
    PERFORM campus_api.issue_ticket(u, hackathon) FROM unnest(ARRAY[aruzhan, daniyar, madina]) u;
    PERFORM campus_api.issue_ticket(u, career) FROM unnest(ARRAY[aruzhan, timur]) u;
    PERFORM campus_api.issue_ticket(u, fair) FROM unnest(ARRAY[aruzhan, madina]) u;

    -- Past events stay in the archive with tickets and check-ins.
    INSERT INTO public.events (title, description, venue, starts_at, capacity, organizer_id) VALUES
        ('IT Club Meetup', 'Intro meeting for first-year students.', 'KBTU, Room 101',
         (date_trunc('day', now() AT TIME ZONE 'Asia/Almaty') - interval '4 days' + interval '18 hours') AT TIME ZONE 'Asia/Almaty', 30, organizer_id)
        RETURNING event_id INTO past_meetup;
    INSERT INTO public.events (title, description, venue, starts_at, capacity, organizer_id) VALUES
        ('Guest lecture: Databases in production', 'PostgreSQL in real projects.', 'KBTU, Main hall',
         (date_trunc('day', now() AT TIME ZONE 'Asia/Almaty') - interval '11 days' + interval '16 hours') AT TIME ZONE 'Asia/Almaty', 80, admin_id)
        RETURNING event_id INTO past_lecture;
    INSERT INTO public.event_tickets (event_id, user_id, issued_at, checked_in_at)
    SELECT past_meetup, u, now() - interval '6 days',
           CASE WHEN u <> timur THEN now() - interval '4 days' END
    FROM unnest(ARRAY[aruzhan, daniyar, madina, timur]) u;
    INSERT INTO public.event_tickets (event_id, user_id, issued_at, checked_in_at)
    SELECT past_lecture, u, now() - interval '14 days', now() - interval '11 days'
    FROM unnest(ARRAY[daniyar, madina]) u;
END;
$$;

COMMIT;
