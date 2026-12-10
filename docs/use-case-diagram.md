# Use-case diagram

![Use-case diagram](use-case-diagram.png)

Source: [use-case-diagram.svg](use-case-diagram.svg).

## Actors

| Actor | Who it is |
| --- | --- |
| **Student** | Any user signed up with a `@kbtu.kz` email |
| **Event organizer** | A student who was given the organizer role (for example a club leader) |
| **Site moderator** | Administrator of the platform. Can do everything an organizer can (generalization arrow), plus the admin panel |

## Use cases

| # | Use case | Actor | Where in the code |
| --- | --- | --- | --- |
| 1 | Sign up / log in with a `@kbtu.kz` email | Student | `server/auth.py` |
| 2 | Post a thread or a reply (optionally anonymous) | Student | `server/social.py` |
| 3 | Like posts and follow people | Student | `server/social.py` |
| 4 | Join a community | Student | `server/social.py` |
| 5 | Search people, threads, communities and events | Student | `server/social.py`, `server/sql/people.sql` |
| 6 | Get a free event ticket | Student | `server/events.py` |
| 7 | Create an event | Organizer, moderator | `server/events.py` |
| 8 | Check in tickets at the door | Organizer of that event, moderator | `server/events.py` |
| 9 | Edit or delete events | Moderator | `server/admin.py` |
| 10 | Grant or revoke the moderator and organizer roles | Moderator | `server/admin.py` |
| 11 | Delete any post | Moderator | `server/social.py` |
| 12 | View the team dashboard | Moderator | `server/social.py`, `server/schema/10_campus_dashboard.sql` |

## Main scenario: a student gets a ticket

1. The student opens **Events** and chooses an upcoming event.
2. The student presses **Get a ticket**.
3. The database locks the event row, checks that a seat is left and that the student has no ticket yet, and creates the ticket.
4. The ticket appears in **My tickets**.

**Alternative flows.** If the last seat was just taken, the student sees a "no seats left" message (HTTP 409). If the student already has a ticket, the same ticket is returned and no second ticket is created.
