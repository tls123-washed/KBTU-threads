# AI usage

## Tools

| Tool | What we used it for |
| --- | --- |
| Codex | Backend: FastAPI, PostgreSQL functions and migrations, tests |
| Claude Code | Frontend: browser client, screens, styles, translations |
| Gemini | Searching for information: competitors, PostgreSQL, Render and Neon documentation |

Our team used AI assistants (neural networks) to search for information and to find solutions to some problems. We used them most in the hard technical parts: database locking, the connection pool, startup speed, backup and restore. AI gave explanations and possible solutions. We chose the solution, applied it to our code and checked it with our own tests and measurements.

## Problems where AI helped us find a solution

| Problem (where it is described) | Who | Tool | What we asked AI | What we did and how we checked it |
| --- | --- | --- | --- | --- |
| HTTP 503 errors at 50 simultaneous users ([performance.md](docs/server/performance.md)) | Temirlan | Codex | Why requests time out when a FastAPI app waits for a PostgreSQL pool | Moved waiting for a connection to a separate limiter in `server/db.py`; the load test went from 36/600 errors to 0/600, and 100 users ran with 0 errors |
| Slow first screen: "Connecting…" for a long time ([performance.md](docs/server/performance.md)) | Temirlan | Claude Code | How to show a page without waiting for API requests | Put the public settings and styles into the first HTML; 5 startup checks pass; the live form opens in 1.2–2.0 s |
| `#python` also found `#pythonics` ([backend-tests.md](docs/testing/backend-tests.md)) | Egor | Codex | How to search hashtags exactly instead of by text | A single `#tag` now uses the exact hashtag table; reproduced before the fix, regression test after |
| The last admin could leave a community ([backend-tests.md](docs/testing/backend-tests.md)) | Egor | Codex | How to stop two requests from breaking a rule at the same time | The SQL procedure locks the community row and refuses; API returns 409; regression test |
| Past events disappeared from the app ([database-design.md](docs/database/database-design.md)) | Milana | Codex | How to keep history instead of hiding old rows | Archive mode in `event_cards`; checked in Neon that past events and their tickets are kept |
| Neon backup did not restore into normal PostgreSQL ([backup-and-restore.md](docs/reliability/backup-and-restore.md)) | Gulim | Codex | What the unknown `pg_attver` setting is and how to restore without it | `--portable` mode removes these lines; 24/24 tables restored with identical row counts |
| Failure cases of a future paid-ticket flow ([architecture.md](docs/architecture.md)) | Gulim | Gemini | Typical payment failures: retries, crashes, fake webhooks | Kept the cases that apply to our 6-step design (idempotency key, ACID transaction, HMAC-SHA256); not built yet |
| Demo events shown at night, wrong time zone ([seed/demo_data.sql](seed/demo_data.sql)) | Adilet | Codex | How to build dates in the Asia/Almaty time zone in SQL | Event times are built from the Almaty day plus a fixed hour; checked on the demo screens |

## Rules we followed

- We did not put passwords, keys or the real `.env` into AI chats or into the repository.
- We checked every AI answer against our code and tests before using it. Each team member can explain the parts of the code in their individual report.
- Numbers in our documents come from our own tests, our survey (n = 31) or queries we ran. Synthetic analytics data is marked as synthetic.
