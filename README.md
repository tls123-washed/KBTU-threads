> **Course:** IIS (Information Systems) · KBTU · **Team 3** · **Fall 2026**
> **Live:** https://campus-threads-am1s.onrender.com/
> **Git workflow:** single push-to-main led by team lead (`tls123-washed`).
> This is a workflow choice, not a statement about authorship.
> All 5 members own distinct layers — see team table below.


# Campus Threads (KBTU Threads)

| | |
| --- | --- |
| **Lecture time** | Monday 11:00–13:00 |
| **Practice time** | Thursday 13:00–14:00 |
| **Group / Team** | Team 3 |
| **Project name** | Campus Threads: a verified KBTU-only social network and event-ticket platform |
| **Live demo** | https://campus-threads-am1s.onrender.com/ |
| **Repository** | https://github.com/tls123-washed/IIS_kbtu |

## Team

| Student ID | GitHub username | Contribution |
| --- | --- | --- |
| 25B152315 | [tls123-washed](https://github.com/tls123-washed) | Full-stack developer and UI/UX designer: FastAPI routes and browser client that connect the UI to PostgreSQL, feed, threads, communities, events UI, admin panel (event CRUD and roles), English/Russian interface, campus search, four interface styles, New Year theme, demo seed data, README and AI_USAGE |
| 25B152277 | [EGOR4ES](https://github.com/EGOR4ES) | Research and market analysis: student survey (n = 31) and interviews, competitor analysis, SWOT, events dataset analysis, backend API testing (3 bugs found), user flow |
| 25B150374 | [milanaso](https://github.com/milanaso) | Database developer and data analyst: EER diagram, PostgreSQL schema and keys, `@kbtu.kz` constraint, events and tickets tables, event archive instead of deletion, upload to Neon, database tests, analytics dashboard |
| 25B150376 | [TEM1RON](https://github.com/TEM1RON) | Backend developer and server engineer: Render + Neon deployment, environment and health check, faster first page and startup recovery, connection-pool fix under load, startup and load testing |
| 25B150372 | [gulim507](https://github.com/gulim507) | Product manager and system architect: aim and objectives, use-case diagram, system architecture and payment-failure analysis, 20 frontend test scenarios, database backup and restore check, response-time measurements |

## What the system does

Student life at KBTU is spread across many Telegram chats and Instagram pages, so students miss events and cannot find peers outside their group. Campus Threads puts conversations, communities and event tickets in one place that only KBTU students can join.

- **Verified access.** Sign-up only with a `@kbtu.kz` email and a password (bcrypt). The session lives in an `HttpOnly` cookie.
- **Feed and threads.** Posts, replies, anonymous posts, likes, follows and `#hashtags`. Open pages refresh about every 4 seconds.
- **Profiles.** Faculty, year, bio and a profile photo (JPG/PNG/WebP up to 8 MB, stored in PostgreSQL).
- **Communities.** Clubs with their own admins and moderators.
- **Events with free tickets.** Seat limit, one ticket per student, safe handling of the last seat, check-in by ticket number, and an archive with attendance statistics.
- **Admin panel.** Site moderators create, read, update and delete events, grant and revoke roles, delete posts and see a live team dashboard.
- **Two languages and four styles.** Russian and English, light and dark themes, and an optional New Year theme.

## Demo components

| Component | Status | What is done | Code |
| --- | --- | --- | --- |
| 5+ functions | Works | Registration/login with `@kbtu.kz`, feed with threads and replies, likes and follows, communities, events with free tickets and check-in, profile photo upload, team dashboard | [auth.py](server/auth.py), [social.py](server/social.py), [events.py](server/events.py) |
| Multi-language | Works | Full Russian and English UI, including server error messages. The choice is saved in the browser. | [i18n.js](site/i18n.js) |
| Search | Works | One search box finds people, threads, communities and events; `#tag` finds the exact hashtag | [people.sql](server/sql/people.sql), [10_campus_dashboard.sql](server/schema/10_campus_dashboard.sql) |
| Admin panel | Works | Event CRUD, grant/revoke site moderator and event organizer, role check in every SQL function, team dashboard | [admin.py](server/admin.py), [12_admin_panel.sql](server/schema/12_admin_panel.sql), [views.js](pilot/assets/views.js) |

Screenshots are in [docs/screenshots](docs/screenshots).

## Project structure

The course template asks for one `src/` folder. Our source code is split into three top-level folders because the live Render service starts `python -m server.cloud` from the repository root, so moving them would break the deployment. **These folders are our `src/`:**

| Folder | What it contains |
| --- | --- |
| [`server/`](server) | Backend: FastAPI app, API routes, auth, migrations runner. SQL functions in `server/sql/`, migrations in `server/schema/`. |
| [`pilot/`](pilot) | Frontend of the live app: `index.html`, `assets/app.js` (API client and actions), `assets/views.js` (screens), CSS. |
| [`site/`](site) | Shared UI helpers and translations (`ui.js`, `i18n.js`), base SQL schema in `site/sql/`, and the older PGlite teaching demo. |
| [`database/`](database) | Full schema snapshot (version 12) and reference data to restore the database in pgAdmin. |
| [`seed/`](seed) | Demo data with demo accounts. |
| [`tests/`](tests) | API integration tests, browser scenarios, load test, and test reports. |
| [`docs/`](docs) | Aim and objectives, research, competitors, SWOT, use-case and ER diagrams, architecture, test and reliability notes. |

Config: [`.env.example`](.env.example) (no real secrets), [`.gitignore`](.gitignore), [`render.yaml`](render.yaml). Real passwords and keys live only in a local `.env` and in Render's environment settings.

## How to run

**Tools:** Python 3.11+ (Render uses 3.12), PostgreSQL 16+ (tested on 18), Git. pgAdmin is optional.

```powershell
git clone https://github.com/tls123-washed/IIS_kbtu.git
cd IIS_kbtu
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env: DATABASE_URL to an EMPTY database, APP_SECRET to a random string:
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
.\.venv\Scripts\python.exe -m server.manage migrate
psql "<your DATABASE_URL>" -v ON_ERROR_STOP=1 -f seed/demo_data.sql
.\.venv\Scripts\python.exe -m uvicorn server.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and sign in with a demo account from [seed/README.md](seed/README.md): `demo.student` (user) or `demo.admin` (site moderator). The demo password is in that file. API docs are at http://127.0.0.1:8000/docs.

On Windows the team also uses [CampusThreads.cmd](CampusThreads.cmd), a menu that starts a local PostgreSQL, applies migrations and runs the site. A detailed Russian developer guide is in [README.ru.md](README.ru.md), and cloud deployment is described in [DEPLOY.md](DEPLOY.md).

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:TEST_DATABASE_URL = 'postgresql://USER:PASSWORD@127.0.0.1:5432/campus_threads_test'
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

- **API integration tests:** 20/20 pass on a separate `*_test` database (15 in `test_pilot.py`, 5 bug regression tests in `test_api_regressions.py`).
- **Browser scenarios:** 20/20 pass (Playwright). There are also 5 startup checks and 2 event scenarios.
- **Load test:** 100 simultaneous clients made 1,200 requests with 0 errors on a local server.

Details are in [TEST_REPORT.md](TEST_REPORT.md) and [tests/README.md](tests/README.md).

## Documentation

See [docs/README.md](docs/README.md) for the full list: aim and objectives, research, competitors, SWOT, use-case diagram, ER diagram, architecture, user flow, and test and reliability notes. AI use is described in [AI_USAGE.md](AI_USAGE.md).

## Repository layout


## For the reviewer

- Evaluate the **current tree**, not the commit history.
  Weeks 1–4 commits are prototyping; the architecture settled by week 7.
- Business logic lives in **PostgreSQL functions** (`server/sql/campus_api.sql`),
  not in Python. Read that file first to understand the system.
- All 5 team members' code is in this repository. See `AGENTS.md`
  for the layer-to-file ownership map.
- Demo credentials (from seed): `adilet@kbtu.kz` / `demo1234`

