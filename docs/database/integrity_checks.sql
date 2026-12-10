-- Campus Threads: data integrity checks.
-- Every query only reads data. Each one must return 0 (no problems found).
-- Run in Neon SQL Editor or pgAdmin Query Tool. No emails, usernames or hashes are shown.

-- 1. Users whose email is not a @kbtu.kz address (domain sign-up only).
SELECT count(*) AS non_kbtu_users
FROM public.users
WHERE domain_registration AND email !~ '@kbtu[.]kz$';

-- 2. Events with more tickets than seats.
SELECT count(*) AS overbooked_events
FROM public.events AS e
WHERE (SELECT count(*) FROM public.event_tickets AS t WHERE t.event_id = e.event_id) > e.capacity;

-- 3. Students with two tickets for the same event.
SELECT count(*) AS duplicate_tickets
FROM (SELECT event_id, user_id FROM public.event_tickets GROUP BY 1, 2 HAVING count(*) > 1) AS d;

-- 4. Communities that have members but no admin.
SELECT count(*) AS communities_without_admin
FROM public.communities AS c
WHERE EXISTS (SELECT 1 FROM public.community_members m WHERE m.community_id = c.community_id)
  AND NOT EXISTS (SELECT 1 FROM public.community_members m
                  WHERE m.community_id = c.community_id AND m.role = 'admin');

-- 5. Check-ins recorded before the ticket was issued.
SELECT count(*) AS impossible_check_ins
FROM public.event_tickets
WHERE checked_in_at IS NOT NULL AND checked_in_at < issued_at;

-- 6. Replies whose parent thread is missing.
SELECT count(*) AS orphan_replies
FROM public.posts AS p
WHERE p.parent_post_id IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM public.posts q WHERE q.post_id = p.parent_post_id);

-- 7. Past events still in the database (the archive must keep them).
SELECT count(*) FILTER (WHERE starts_at <= now()) AS archived_events,
       count(*) FILTER (WHERE starts_at > now())  AS upcoming_events
FROM public.events;

-- 8. Applied schema versions (must be 1 … 12 without gaps).
SELECT min(version) AS first_version, max(version) AS last_version, count(*) AS versions
FROM public.campus_migrations;
