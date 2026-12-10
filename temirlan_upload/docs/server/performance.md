# Server performance work

**Owner:** Temirlan (25B150376). Test data: [`tests/reports/load-before.json`](../../tests/reports/load-before.json), [`tests/reports/load.json`](../../tests/reports/load.json), [`tests/reports/startup.json`](../../tests/reports/startup.json). Test details: [startup-and-load-tests.md](../testing/startup-and-load-tests.md).

## 1. Requests failed under load: connection-pool fix

**Problem.** With 50 simultaneous users, **36 of 600 requests (6%) failed with HTTP 503**, throughput fell from 148 to 62 requests per second, and the 95th percentile was 5,107 ms.

**Cause.** FastAPI runs normal (non-async) handlers in a shared thread pool. Requests that were waiting for a free PostgreSQL connection (the pool has at most 8) blocked those threads. Requests that already had a connection could not get a thread to finish, so waiting requests timed out after 5 seconds.

**Fix in [`server/db.py`](../../server/db.py).**

```python
async def connection(request: Request):
    pool = request.app.state.pool
    started = perf_counter()
    # Wait for a DB connection with a separate limiter, not in FastAPI's shared threads.
    conn = await to_thread.run_sync(pool.getconn, limiter=request.app.state.connection_limiter)
    request.state.db_wait_ms = (perf_counter() - started) * 1000
    try:
        yield conn
    finally:
        # Always return the connection, even if the client disconnected.
        with CancelScope(shield=True):
            await to_thread.run_sync(pool.putconn, conn)
```

`server/main.py` creates the limiter with the same size as the pool (`CapacityLimiter(pool.max_size)`). The time spent waiting is sent to the client as `Server-Timing: dbwait;dur=…`.

**Result.**

| Users at once | Before: errors | After: errors | After: median | After: 95% faster than |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 0 / 240 | 0 / 240 | 35 ms | 87 ms |
| 50 | **36 / 600** | **0 / 600** | 122 ms | 424 ms |
| 100 | not run (stopped at 50) | 0 / 1,200 | 293 ms | 1,894 ms |

## 2. Slow first screen: startup fix

**Problem.** Users saw "Connecting…" for a long time. Before showing the login form, the page waited for two API requests in a row (`/api/auth/options` and `/api/auth/me`), and each of them could wait for a sleeping database.

**Fix.**

- The public login settings are now written into the HTML by the server. A guest sees the form without any API request and without touching the database.
- A cookie is only a hint to check the session. The API still checks every request, and a fake cookie gives no access (test `test_session_bootstrap_is_a_hint_not_authentication`).
- CSS and the theme script are inlined into the HTML, so they do not block the first paint. Interface modules are preloaded.
- All network requests have a 15-second timeout. If the session check fails, the page shows a **Retry** button instead of spinning forever. If the JavaScript itself fails to load, a small script in the HTML shows a **Reload** button after an error or 12 seconds.
- The HTML is never cached, and static files are revalidated, so users always get the current version.

**Result.** On the live site the login form appeared after **1.2–2.0 s** from a new browser (before the fix, users reported long waits). The app spends **1–2 ms** building the page. Guests make **0** API requests before the form appears.

## 3. Diagnostics added

- `Server-Timing` header: time inside the app (`app`) and waiting for the database (`dbwait`).
- `X-App-Revision` header: the commit that is running.
- `GET /api/health` checks the database and is used by Render's health check.
