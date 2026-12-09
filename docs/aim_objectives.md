## Problem

KBTU students lack a single platform for course posts, event management with
controlled attendance, and peer discovery — without broader social-media noise.

## Aim

Build a closed, KBTU-only social network with event management and
ticket-based attendance tracking.

## Objectives

1. Restrict registration to `@kbtu.kz`; verify: `@gmail.com` → 403.
2. Issue exactly `capacity` tickets; verify: 10 concurrent, capacity 5 → 5 pass.
3. Search across ≥ 3 entity types; verify: `#kbtu` + "database" + "physics".
4. Switch RU ↔ EN without reload; verify: 0 extra API calls in DevTools.
5. `live_summary` reflects new ticket within 10 s.
