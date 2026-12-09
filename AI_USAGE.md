# AI Usage Log

| Week | Task | Tool | AI produced | We verified / changed |
|------|------|------|-------------|-----------------------|
| W10 | `issue_ticket()` with `FOR UPDATE` | ChatGPT-4o | Draft function | Rewrote lock clause; added `RETURNING`; tested 10 concurrent |
| W11 | Auth middleware | Copilot | `get_current_user()` skeleton | Added bcrypt, domain check, refresh |
| W12 | 4-theme CSS variables | ChatGPT-4o | Variable map | Fixed dark-mode contrast; added New Year layer |
| W13 | `full_search()` 4-way UNION | ChatGPT-4o | Initial query | Added `#tag` branch; fixed NULL in profile search |
| W13 | i18n extraction | Copilot | JSON template | Verified 120+ strings; removed unused |
| W14 | Load test script | ChatGPT-4o | Script skeleton | Adjusted concurrency for Render Free; recorded p99 |
| W14 | `live_summary` view | ChatGPT-4o | SQL view | Changed to MATERIALIZED + 10 s refresh |

**Rule:** no AI code reached `main` without line-by-line review + ≥ 1 test.
