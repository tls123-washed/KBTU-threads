# Demo data (seed)

`demo_data.sql` fills an empty local database with a small KBTU campus. It is meant for the demo and for reviewers who run the project locally.

| What | Amount |
| --- | --- |
| Accounts | 6 (1 site moderator, 1 event organizer, 4 students) |
| Communities | 3 (KBTU IT Club, Debate Club, KBTU Esports) |
| Threads and replies | 5 threads with hashtags, 3 replies |
| Likes / follows | 10 / 5 |
| Events | 3 upcoming and 2 past (archive) |
| Tickets | 13, including 5 recorded check-ins |

Event dates are calculated from the moment you run the script, so "upcoming" events stay upcoming.

## Demo accounts

All demo accounts use the same demo password: **`CampusDemo2026`**. These are demo accounts only. The real cloud database has none of them.

| Username | Role | Use it to show |
| --- | --- | --- |
| `demo.admin` | Site moderator | Admin panel (event CRUD, roles), team dashboard, post deletion |
| `demo.organizer` | Event organizer | Creating events, checking in tickets |
| `demo.student` | Student | Feed, threads, likes, follows, tickets, search |
| `demo.daniyar`, `demo.madina`, `demo.timur` | Students | Second user for likes, follows and tickets |

## How to load

1. Create an empty PostgreSQL database and point `DATABASE_URL` in `.env` to it.
2. Create the schema:

   ```powershell
   .\.venv\Scripts\python.exe -m server.manage migrate
   ```

3. Load the demo data (psql or pgAdmin → Query Tool → Open File):

   ```powershell
   psql "postgresql://USER:PASSWORD@127.0.0.1:5432/campus_threads_demo" -v ON_ERROR_STOP=1 -f seed/demo_data.sql
   ```

4. Start the app and sign in as `demo.admin`.

The script refuses to run twice (it stops if `demo.*` accounts already exist). Do **not** load it into the production database on Neon: the demo password is public in this repository.
