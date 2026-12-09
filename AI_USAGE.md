# AI usage

We used AI a lot, especially for the technical part. Most of the code in this repository was written with an AI coding assistant. The team chose what to build, gave the requirements, ran the results, found the problems and decided how to fix them. Every claim below can be checked in the code, the tests or the commit history. Commits made with the assistant end with a `Co-Authored-By: Claude` line.

## Tools

| AI tool | Who used it | Used for | What we checked or changed |
| --- | --- | --- | --- |
| Claude Code (Claude Opus, Anthropic) | Adilet | Writing and refactoring most of the code: FastAPI routes, PostgreSQL functions and migrations, the browser client and screens, translations, tests, load test, seed data, README files, first drafts of the documents in `docs/` and of the diagrams | We ran every migration on an empty database and ran the tests: 20 API tests, 20 browser scenarios and load runs. We restored the schema snapshot into a new empty database. We read each SQL function that changes data to check who is allowed to call it. Each document in `docs/` was checked by its owner; every number comes from our own test reports, our survey (n = 31) or a query we ran. The fixes we made are listed below. |
| ChatGPT / Gemini | Temirlan, Gulim | Brainstorming failure cases for the online payment flow, structuring architecture and research documents, English wording of reports | We compared every scenario with our real system and removed features we do not have. For example, tickets are free; paid tickets and QR codes are only a design for the future. We recalculated the analytics numbers and marked synthetic data as synthetic. |

## What AI got wrong and how we fixed it

| Problem in AI-generated code | How we found it | What we changed |
| --- | --- | --- |
| Only event organizers could publish events. Site moderators could not, but our real moderator account needed to. | Browser scenario 18 logged in as a moderator without the organizer role and failed. | Migration 9 changed `campus_api.can_create_event` so that organizers **or** site moderators can publish. The test now uses a moderator. |
| At 50 simultaneous users, 36 of 600 requests failed with HTTP 503. | Our load test (`tests/load.py`, results in `tests/reports/load-before.json`). | In `server/db.py`, waiting for a PostgreSQL connection now uses a separate limiter, and returning a connection is protected from cancellation. After the fix, 50 and 100 users ran with 0 errors. |
| Searching `#python` also returned `#pythonics`. | Backend testing reproduced the bug before the fix (`tests/reports/bugs-before.json`). | A `#tag` query now uses exact hashtag search in PostgreSQL. |
| The last administrator could leave a community, leaving it with no admin. | Same bug reproduction. | The SQL procedure `set_membership` locks the community row and refuses this; the API returns 409. |

## Rules we followed

- No passwords, API keys or the real `.env` were put into the repository. `.env.example` has placeholders only.
- The analytics datasets are **synthetic**. Real user data from Neon was not exported for analysis.
- Every team member must be able to explain the code in their individual report, including the parts AI wrote.
