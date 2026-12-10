# Startup and load tests

**Owner:** Temirlan (25B150376). Code: [`tests/front/startup.mjs`](../../tests/front/startup.mjs), [`tests/load.py`](../../tests/load.py). Results: [`tests/reports/startup.json`](../../tests/reports/startup.json), [`tests/reports/load.json`](../../tests/reports/load.json), [`tests/reports/load-before.json`](../../tests/reports/load-before.json).

## Startup checks: 5 / 5 passed

These Playwright checks break the network on purpose and confirm that the user always gets a working screen or a clear way out.

| # | Situation | Expected behaviour | Result |
| --- | --- | --- | --- |
| 1 | A guest opens the site | Login form appears with no settings or session requests | Pass |
| 2 | The session check returns an error | A **Retry** button appears; the cookie is kept | Pass |
| 3 | The session check hangs | After the time limit a message and **Retry** appear | Pass |
| 4 | The main JavaScript file fails to load | An independent **Reload** button appears | Pass |
| 5 | The main JavaScript file hangs | No endless spinner; **Reload** appears | Pass |

Run: `npm run test:startup` (uses a separate `*_test` database).

## Load test

[`tests/load.py`](../../tests/load.py) starts a real HTTP server on a `*_test` database and creates 35 posts. Then each virtual user signs in with their own session and performs 12 actions with a 100 ms pause between them: 50% reading the feed, and the rest split evenly between likes, search and replies.

**Environment:** Windows, 12 logical CPUs (AMD), Python 3.12.14, local PostgreSQL, pool of 8 connections.

### Before the fix (`load-before.json`)

| Users | Requests | Requests/s | Errors | 95% faster than |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 240 | 148.2 | 0 | 94.1 ms |
| 50 | 600 | 61.8 | **36 (HTTP 503)** | 5,107.0 ms |
| 100 | stopped | — | — | — |

The 100-user stage was stopped once the failure was reproduced at 50 users.

### After the fix (`load.json`)

| Users | Requests | Requests/s | Errors | Median | 95% faster than | Slowest |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 240 | 144.9 | 0 | 35.3 ms | 87.4 ms | 119.9 ms |
| 50 | 600 | 163.8 | 0 | 122.2 ms | 424.0 ms | 854.9 ms |
| 100 | 1,200 | 143.9 | 0 | 293.4 ms | 1,894.4 ms | 4,059.7 ms |

Run: `python tests/load.py`.

## Limits of these tests

- They are simultaneous HTTP clients, not 100 real browsers. Sign-up and the bcrypt password check are not part of the load.
- They ran on a local machine. The free Render + Neon setup is slower; Gulim's [timing measurements](../reliability/timing.md) cover the live site.
