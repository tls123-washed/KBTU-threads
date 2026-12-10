# System architecture

![Architecture diagram](architecture-diagram.png)

Source: [architecture-diagram.svg](architecture-diagram.svg).

## Layers

| Layer | Technology | Folder | Responsibility |
| --- | --- | --- | --- |
| Client | HTML, CSS, vanilla JavaScript (single-page app) | `pilot/`, `site/` | Screens, translations, themes, calls to the JSON API |
| API server | Python 3.12, FastAPI, Uvicorn, Pydantic | `server/` | HTTP routes, input validation, sessions, photo processing |
| Database | PostgreSQL 18 (Neon in the cloud) | `server/schema/`, `server/sql/`, `database/` | Tables, keys, constraints and the `campus_api` functions that hold the business rules |
| Hosting | Render (web service, free plan) + Neon (free plan, Frankfurt) | `render.yaml`, `server/cloud.py` | Build on every push to `main`, run migrations, serve the app over HTTPS |

## Design decisions

1. **Business rules live in PostgreSQL functions.** Rules such as "only organizers and site moderators can publish events", "the last free seat goes to only one student" and "a community cannot lose its last admin" run inside the database in one transaction. The API calls one function per action. Two requests at the same moment cannot break a rule.
2. **Sessions use an `HttpOnly`, `Secure`, `SameSite=Lax` cookie.** JavaScript cannot read the token. The database stores only a hash of it.
3. **Migrations are numbered.** `server/manage.py` applies files `02`–`12` in order and records each version in `campus_migrations`. The server refuses to start if the database version is wrong.
4. **No frontend framework.** The client is plain JavaScript modules, so the first screen appears quickly even on the free hosting plan.

## Request flow: getting a ticket

1. The browser sends `POST /api/events/{id}/ticket` with the session cookie.
2. FastAPI checks the session and takes a connection from the pool (`server/db.py`).
3. The SQL function locks the event row, counts the issued tickets, and inserts a ticket if a seat is left.
4. The API returns the ticket (HTTP 200) or a clear error (HTTP 409 when the event is full).

## Future feature: paid tickets (design only)

Tickets are free today. For paid events we designed a six-step payment flow and checked how each step can fail. **This part is not implemented.**

1. The student presses **Buy**. The server creates an order with status `pending`, holds one seat for 10 minutes and saves a unique idempotency key. All of this happens in one database transaction.
2. The server asks the payment provider to create a payment, sending the same idempotency key, and gets a payment page URL.
3. The student pays on the provider's page.
4. The provider calls our webhook `POST /api/payments/webhook`. The body is signed with HMAC-SHA256 and a shared secret.
5. The server checks the signature, then marks the order `paid` and issues the ticket in one ACID transaction.
6. The student sees the ticket. If the order is still unpaid after 10 minutes, a job releases the held seat.

### Failure analysis

| What can go wrong | Risk | Protection |
| --- | --- | --- |
| Network timeout after the student paid; the browser retries | Charged twice or two tickets | Idempotency key per order: the provider and our database accept the same key only once (`UNIQUE` constraint) |
| Server crashes between "paid" and "ticket issued" | Paid without a ticket | Both updates are in one transaction (atomicity). Either both are saved or neither is, and the webhook is retried by the provider |
| Two students pay for the last seat | Over-selling | The seat is held when the order is created, under a row lock (isolation) |
| Someone sends a fake "paid" webhook | Free tickets | HMAC-SHA256 signature check with a constant-time comparison; requests with a bad signature are rejected with 401 |
| The webhook arrives twice | Duplicate tickets | The order status changes from `pending` to `paid` only once; repeats are ignored |
| The student never pays | Seats blocked | Holds expire after 10 minutes |
