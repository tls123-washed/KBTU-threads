# Events dataset analysis

**Owner:** Egor (25B152277). **Data:** [campus_events_20.csv](campus_events_20.csv), 20 events with one row each.

> **The data is synthetic** (`data_source = synthetic`). It was generated to match the Campus Threads data model (events, capacity, tickets, check-ins) so we could test the analysis before real usage data exists. It is not real KBTU attendance.

## Columns

`event_id`, `title`, `category`, `venue`, `starts_at` (Almaty time), `capacity`, `tickets_issued`, `checked_in_count`, `seats_left`, `fill_pct` = tickets / capacity × 100, `check_in_pct` = check-ins / tickets × 100, `data_source`.

## Totals

| Metric | Value |
| --- | ---: |
| Events | 20 |
| Seats offered | 860 |
| Tickets issued | 675 |
| Checked in at the door | 522 |
| Seats filled | **78.5%** |
| Ticket holders who came | **77.3%** |
| Events with 2 seats or fewer left | 9 of 20 |

## By category

| Category | Events | Seats | Tickets | Fill | Came |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sport | 4 | 155 | 144 | 92.9% | 78.5% |
| Career | 4 | 120 | 103 | 85.8% | 78.6% |
| Study | 6 | 260 | 212 | 81.5% | 80.2% |
| Clubs | 4 | 180 | 132 | 73.3% | 72.0% |
| Volunteering | 2 | 145 | 84 | 57.9% | 75.0% |

## Findings

1. **About one ticket in four is not used** (77.3% came). For popular events this means empty chairs while other students could not get a ticket. *Idea:* a reminder before the event and a "give back my ticket" button.
2. **Sport and career events fill up almost completely** (93% and 86%). Organizers could open more seats or a waiting list for them.
3. **Volunteering events are the least full** (58%). Their capacity (65–80) is too large for the demand; smaller rooms or more promotion would help.
4. **Room size alone does not predict demand.** Events with 15–30 seats ranged from 30% to 100% full, and the 80-seat events from 58% to 100%. The topic matters more than the size.
5. Start time (12:00–19:00) made little difference to attendance in this data (74–78% at every hour).

## How these numbers are used

The same metrics (tickets, check-ins, archive) are shown to moderators in the app's team dashboard and in the event archive. The full BI dashboard with 600 users is in [`docs/database/dashboard`](../database/dashboard/) (Milana).
