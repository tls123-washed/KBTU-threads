## Diagram

Browser → HTTPS (poll ~4s) → FastAPI/Uvicorn → PostgreSQL (Neon)
                                     ↕
                               Microsoft Identity (optional)

## Tech Table

| Tech | For | Why |
|------|-----|-----|
| Python 3.11 + FastAPI | API | Async, auto-OpenAPI, thin layer over SQL |
| PostgreSQL 15 + `campus_api` | Business logic, storage | `FOR UPDATE` locking, ACID |
| Psycopg 3 | DB driver | Modern, pooling |
| Vanilla JS | Frontend | No build step, fast static load |
| Render Free | Hosting | Zero cost, `render.yaml` |
| Neon Free | Cloud PG | Free, serverless |
| bcrypt + HttpOnly cookie | Auth | No JS token |
| MSAL | SSO | KBTU AD |

## Key decision: SQL-first

Domain rules live in PostgreSQL functions (`campus_api.*`), not Python.
- Atomic row locking in the engine, not in app code.
- ACID survives process crashes.
- FastAPI becomes a thin HTTP adapter.
- Trade-off: harder to debug from IDE → mitigated by < 40-line functions + `COMMENT ON`.
