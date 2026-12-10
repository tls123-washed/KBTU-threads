# Database design

**Owner:** Milana (25B150374). Diagram: [ER diagram](../er-diagram.md). EER source: [campus_threads_eer.drawio](campus_threads_eer.drawio). Schema snapshot: [`database/schema.sql`](../../database/schema.sql).

## DBMS and tools

- **PostgreSQL 18.** Designed and tested locally in **pgAdmin 4**. In production it runs on **Neon** (free plan, region `eu-central-1`, Frankfurt).
- The database has two schemas. **`public`** holds 24 tables. **`campus_api`** holds the SQL functions the API calls, so every rule is checked in one place.
- The schema is built by numbered migrations (`server/schema/02_…` to `12_admin_panel.sql`). Each one is recorded in `campus_migrations`, and the app refuses to start if a version is missing.

## Main tables

| Table | Purpose | Key columns |
| --- | --- | --- |
| `users` | Every account | `user_id` PK, `username` UK, `email` UK, `password_hash`, `avatar_jpeg` |
| `students` | Study profile | `user_id` PK/FK, `faculty_id` FK, `year_of_study` 1–6 |
| `faculties` | Reference list of 6 KBTU faculties | `faculty_id` PK, `short_name` UK |
| `posts` | Threads and replies | `post_id` PK, `author_id` FK, `community_id` FK, `parent_post_id` FK, `is_anonymous` |
| `communities`, `community_members` | Clubs and their members with roles | PK `(user_id, community_id)`, role `member / moderator / admin` |
| `likes`, `follows`, `hashtags`, `post_hashtags` | Social links | Composite PKs, so each like or follow exists only once |
| `events` | Campus events | `event_id` PK, `organizer_id` FK, `starts_at`, `capacity > 0`, `cover_jpeg` |
| `event_tickets` | Free tickets | `ticket_id` UUID PK, `UNIQUE (event_id, user_id)`, `issued_at`, `checked_in_at` |
| `sessions` | Login sessions | `token_hash` PK (the token itself is never stored), `expires_at` |
| `moderators`, `event_organizers` | Site roles | `user_id` PK/FK |

## Rules enforced by the database

| Rule | How |
| --- | --- |
| Only KBTU addresses | `CHECK` constraint `domain_registration_kbtu_email`: the email must match `…@kbtu.kz` |
| Valid usernames | `CHECK (username ~ '^[a-z0-9_.]{3,30}$')` |
| An event has at least one seat | `CHECK (capacity > 0)`; title and venue cannot be empty |
| One ticket per student per event | `UNIQUE (event_id, user_id)` |
| The last seat goes to one student only | The ticket function locks the event row (`FOR UPDATE`) before counting tickets |
| A community always has an admin | `set_membership` refuses to remove the last admin |
| You cannot follow yourself; a post cannot reply to itself | `CHECK (follower_id <> followee_id)`, `CHECK (parent_post_id <> post_id)` |
| Photos stay small | `CHECK (octet_length(avatar_jpeg) <= 200000)` |

## Events, tickets and the archive

The events part stores the title, description, venue, start time (`timestamptz`, shown in Almaty time), capacity, cover image (poster) and the organizer. Tickets record when they were issued and when they were checked in at the door.

**Past events are kept, not deleted.** When an event's start time has passed, it moves to the **archive** tab, together with its tickets and check-in counts. The organizer link uses `ON DELETE SET NULL`, so an event stays in the archive even if the organizer's account is removed. These archived events are the source of the past-event reports (tickets issued, attendance in %).

## Moving to Neon

1. Created the Neon project on the free plan in Frankfurt and copied the direct (non-pooled) TLS connection string into the server's `DATABASE_URL`. The real password is never in Git.
2. Ran the same migrations as locally (`python -m server.manage migrate`). On Render they run automatically at every start (`server/cloud.py`).
3. Checked in Neon that the tables, the `campus_api` functions and the 6 faculties exist, and that test accounts appear in the right database.

## Schema snapshot for pgAdmin

[`database/schema.sql`](../../database/schema.sql) (structure only) and [`database/reference_data.sql`](../../database/reference_data.sql) (faculties and migration versions) rebuild an empty copy of the database in pgAdmin. We restored them into a new empty database: all 24 tables and the `campus_api` functions were created, and the full API test suite passed on the restored copy (`tests/reports/database-restore.json`).

## Database tests in Neon (9 December 2026)

[integrity_checks.sql](integrity_checks.sql) holds 8 read-only queries. We ran them on the production database in a `READ ONLY` transaction. Raw result: [integrity-neon-2026-12-09.json](integrity-neon-2026-12-09.json).

| Check | Result |
| --- | ---: |
| Users with a non-`@kbtu.kz` email | 0 |
| Events with more tickets than seats | 0 |
| Duplicate tickets | 0 |
| Communities without an admin | 0 |
| Check-in earlier than ticket | 0 |
| Replies without a parent | 0 |
| Past events kept in the archive | 4 (plus 18 upcoming) |
| Schema versions applied | 1–12, no gaps |

**All integrity checks passed.**

## Conceptual EER model

Our first model was an EER diagram in Chen / Elmasri–Navathe notation: [eer-initial.png](eer-initial.png) (source: [campus_threads_eer.drawio](campus_threads_eer.drawio)). The physical schema follows it:

| EER construct | Table(s) in PostgreSQL |
| --- | --- |
| USER with disjoint, total specialization on `user_type` into STUDENT and TEACHER | `users`, `students`, `teachers` (subclass tables share the `user_id` key) |
| Overlapping, partial specialization of STUDENT into MENTOR and SCHOLARSHIP_HOLDER | `mentors`, `scholarship_holders` |
| Weak entity ATTACHMENT, identified by POST | `attachments` (key: `post_id` + `attachment_no`) |
| STUDIES_AT, WORKS_AT (N:1 to FACULTY) | `faculties` + foreign keys |
| WRITES, POSTED_IN, REPLIES_TO | `posts.author_id`, `posts.community_id`, `posts.parent_post_id` |
| FOLLOWS, LIKES, MEMBER_OF, TAGGED (M:N) | `follows`, `likes`, `community_members`, `post_hashtags` + `hashtags` |
| Derived attributes `like_count`, `reply_count` | Computed in queries, not stored |

Added after the EER, when events became a core feature after our survey: `events`, `event_tickets` (check-in and archive), `event_organizers` and `moderators` (roles for the admin panel), and `sessions` for login. The full physical diagram with all primary and foreign keys is in [er-diagram.md](../er-diagram.md).
