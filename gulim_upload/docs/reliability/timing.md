# Response-time measurements

**Owner:** Gulim (25B150372). Raw data: [timing-2026-12-09.json](timing-2026-12-09.json), [`tests/reports/startup-live.json`](../../tests/reports/startup-live.json), [`tests/reports/deployed.json`](../../tests/reports/deployed.json).

## How we measure

The server adds two headers to every response:

- `Server-Timing: app;dur=…` is the time spent inside the application. `dbwait;dur=…` is the time spent waiting for PostgreSQL, when the request needs the database.
- `X-App-Revision` is the Git commit that is running, so every number belongs to a known version.

The difference between the total time seen by the client and `app` is network and hosting time (TLS, Render proxy, distance).

## 1. Live site, 9 December 2026 (version `876dd5e`)

10 sequential requests per address from Almaty, each with a new HTTPS connection:

| Request | Status | Median total | Min – max | Inside the app (median) | Waiting for DB (median) |
| --- | --- | ---: | ---: | ---: | ---: |
| `GET /` (page) | 200 | 402 ms | 360 – 562 ms | 1.6 ms | — |
| `GET /api/auth/me` (guest) | 401 | 338 ms | 310 – 406 ms | 0.7 ms | — |
| `GET /api/health` (with DB query) | 200 | 641 ms | 605 – 1,228 ms | 285.7 ms | 142.6 ms |

**What this shows**

- The page and guest requests cost the application about 1–2 ms. Almost all of the 300–400 ms is the network path to Render.
- A request that touches the database adds about 300 ms inside the app. The database is in Frankfurt (Neon `eu-central-1`), while the Render web service runs in Oregon (USA), so each database round trip crosses the Atlantic (about 140 ms of waiting per request).
- **Recommendation:** run the Render service in Frankfurt next to Neon. Temirlan's deployment notes describe this step.

## 2. First screen, 18 November 2026 (version `9dd6a4c`)

After Temirlan's startup fix, three fresh browser openings of the live site showed the login form after **2.01 s, 1.40 s and 1.21 s**. Once the HTML arrived, the form appeared in 0.84–0.87 s. The guest made no `/api/auth/*` requests and there were no JavaScript errors. The app spent 1.1–1.3 ms on the HTML.

## 3. Parallel reads on the live site, 18 November 2026

20 parallel HTTP clients made 60 feed requests: **0 errors**, median **1,704 ms**, 95th percentile **20,573 ms**. Most requests were fine, but a few waited about 20 seconds. This is typical for the free Render plan, and it is why we recommend the paid plan or the Frankfurt region for a real launch.

## Targets

| Metric | Target | Now |
| --- | --- | --- |
| Login form visible (warm server) | < 3 s | 1.2–2.0 s ✔ |
| Time inside the app for a page | < 50 ms | 1–2 ms ✔ |
| API request with a DB query, median | < 500 ms | ~640 ms (needs the same region for app and DB) |
| Errors under 20 parallel readers | 0 | 0 ✔ |

The first request after the free Render server has been asleep takes much longer, because the server has to wake up. These measurements do not include that case.
