# Frontend tests: 20 browser scenarios

**Owner:** Gulim (25B150372). **Tool:** Playwright with Chromium. **Code:** [`tests/front/run.mjs`](../../tests/front/run.mjs). **Results:** [`tests/reports/front.json`](../../tests/reports/front.json) (each scenario with its time in ms).

Each scenario drives a real browser against a real FastAPI server and a separate `*_test` PostgreSQL database. Desktop is tested at 1440 × 1000 and the phone layout at 390 × 844.

## Result: 20 / 20 passed

| # | Scenario | Result |
| --- | --- | --- |
| 1 | The site opens without a shared gateway password | Pass |
| 2 | Log in with username and password | Pass |
| 3 | The session survives a page reload | Pass |
| 4 | Log out closes the session | Pass |
| 5 | Sign up with a `@kbtu.kz` email | Pass |
| 6 | Another email domain is rejected | Pass |
| 7 | Dark theme switches and is remembered | Pass |
| 8 | Desktop: side menu, wide feed, no horizontal scroll | Pass |
| 9 | 390 px phone: bottom navigation, no horizontal scroll | Pass |
| 10 | Press animation and the "reduce motion" setting | Pass |
| 11 | Publish a thread | Pass |
| 12 | Like and unlike | Pass |
| 13 | Reply to a thread | Pass |
| 14 | An anonymous post hides the author's name | Pass |
| 15 | Delete your own post | Pass |
| 16 | Search from the desktop header (exact `#hashtag`) | Pass |
| 17 | Create a community; the author joins it automatically | Pass |
| 18 | A site moderator without the organizer role publishes an event | Pass |
| 19 | Get a free ticket | Pass |
| 20 | Next page of the feed has no duplicates | Pass |

Screenshots from the run: [light theme](../../tests/reports/desktop-light.png), [dark theme](../../tests/reports/desktop-dark.png).

## What the tests found

- **Scenario 18 failed at first.** Our real admin account was a site moderator without the separate organizer role, and the old code let only organizers publish events. Migration 9 changed `campus_api.can_create_event` so that site moderators can publish too, and the scenario now passes.
- Scenarios 16–18 also cover the three backend bugs that Egor found (exact hashtag search, the last community admin, a new event that was hidden beyond page 1). They make sure the fixes stay fixed in the real interface.

## How to run

```powershell
npm install
npx playwright install chromium
$env:TEST_DATABASE_URL = 'postgresql://USER:PASSWORD@127.0.0.1:5432/campus_threads_test'
npm run test:front
```

The run clears the test database, so never point it at the main database.
