# ER diagram

**Owner:** Milana (25B150374).

## Core entities

![Core ER diagram](er-diagram.png)

The core of the database: 8 entities with their primary keys (PK), foreign keys (FK) and unique keys (UK).

## Full diagram

[er-diagram-full.png](er-diagram-full.png) shows the 15 main tables. GitHub also draws it from this source:

```mermaid
erDiagram
    FACULTIES ||--o{ STUDENTS : "studies at"
    USERS ||--o| STUDENTS : "has profile"
    USERS ||--o{ SESSIONS : "signs in"
    USERS ||--o| MODERATORS : "may be"
    USERS ||--o| EVENT_ORGANIZERS : "may be"
    USERS ||--o{ POSTS : writes
    POSTS |o--o{ POSTS : "reply to"
    COMMUNITIES |o--o{ POSTS : contains
    USERS ||--o{ COMMUNITY_MEMBERS : joins
    COMMUNITIES ||--o{ COMMUNITY_MEMBERS : has
    USERS ||--o{ LIKES : gives
    POSTS ||--o{ LIKES : receives
    USERS ||--o{ FOLLOWS : "follows / is followed"
    POSTS ||--o{ POST_HASHTAGS : tagged
    HASHTAGS ||--o{ POST_HASHTAGS : used
    USERS |o--o{ EVENTS : organizes
    EVENTS ||--o{ EVENT_TICKETS : admits
    USERS ||--o{ EVENT_TICKETS : holds

    USERS {
        int user_id PK
        varchar username UK
        varchar email UK "@kbtu.kz only"
        varchar password_hash "bcrypt"
        varchar first_name
        varchar last_name
        varchar user_type
        bytea avatar_jpeg
    }
    STUDENTS {
        int user_id PK,FK
        int faculty_id FK
        smallint year_of_study "1-6"
    }
    FACULTIES {
        int faculty_id PK
        varchar name
        varchar short_name UK
    }
    SESSIONS {
        char token_hash PK
        int user_id FK
        timestamptz expires_at
    }
    MODERATORS {
        int user_id PK,FK
        smallint access_level "2 = site"
    }
    EVENT_ORGANIZERS {
        int user_id PK,FK
    }
    POSTS {
        int post_id PK
        int author_id FK
        int community_id FK
        int parent_post_id FK
        varchar content
        boolean is_anonymous
        timestamp created_at
    }
    COMMUNITIES {
        int community_id PK
        varchar name UK
        varchar description
    }
    COMMUNITY_MEMBERS {
        int user_id PK,FK
        int community_id PK,FK
        varchar role "member / moderator / admin"
    }
    LIKES {
        int user_id PK,FK
        int post_id PK,FK
    }
    FOLLOWS {
        int follower_id PK,FK
        int followee_id PK,FK
    }
    HASHTAGS {
        int hashtag_id PK
        varchar tag UK
    }
    POST_HASHTAGS {
        int post_id PK,FK
        int hashtag_id PK,FK
    }
    EVENTS {
        int event_id PK
        int organizer_id FK
        varchar title
        varchar venue
        timestamptz starts_at
        int capacity "> 0"
        bytea cover_jpeg
    }
    EVENT_TICKETS {
        uuid ticket_id PK
        int event_id FK
        int user_id FK
        timestamptz issued_at
        timestamptz checked_in_at
    }
```

The editable EER source made in draw.io is [database/campus_threads_eer.drawio](database/campus_threads_eer.drawio). The full SQL schema (24 tables) is [`database/schema.sql`](../database/schema.sql).

## Relationships

| Relationship | Type | Rule in the database |
| --- | --- | --- |
| User → student profile | 1 : 0..1 | `students.user_id` is both PK and FK to `users` |
| Faculty → students | 1 : N | `students.faculty_id` FK |
| User → posts | 1 : N | `posts.author_id` FK, `ON DELETE CASCADE` |
| Post → replies | 1 : N (self) | `posts.parent_post_id` FK to `posts`; a post cannot reply to itself (`CHECK`) |
| Community → posts | 0..1 : N | `posts.community_id` FK, `ON DELETE SET NULL` |
| User ↔ community | M : N | through `community_members` (PK `user_id, community_id`, role `member / moderator / admin`) |
| User ↔ post (likes) | M : N | `likes` with PK `user_id, post_id`: one like per person |
| User ↔ user (follows) | M : N | `follows` with PK `follower_id, followee_id`; following yourself is blocked (`CHECK`) |
| Post ↔ hashtag | M : N | `post_hashtags` |
| User → organized events | 0..1 : N | `events.organizer_id` FK, `ON DELETE SET NULL`, so events stay in the archive |
| Event ↔ user (tickets) | M : N | `event_tickets` with `UNIQUE (event_id, user_id)`: one ticket per student |
