# Analytics dashboard

**Owner:** Milana (25B150374). Russian guide: [README.ru.md](README.ru.md).

![Dashboard preview](dashboard-preview.png)

> **Synthetic data.** The dashboard uses a generated dataset that follows the real Campus Threads schema: 600 fictional students, 18 communities, 1,972 posts, 5,184 likes, 2,589 follows, 32 events and 1,056 free tickets, from 1 September to 23 November 2026 (Almaty time). No real user data was exported.

## Files

| File | What it is |
| --- | --- |
| [Campus_Threads_Dashboard.html](Campus_Threads_Dashboard.html) | Ready dashboard with 5 interactive Plotly charts (open in a browser) |
| [Campus_Threads_Part2.ipynb](Campus_Threads_Part2.ipynb) | Notebook that builds every chart; runs in Google Colab with filters by faculty, date and event category |
| [campus_threads_dataset.zip](campus_threads_dataset.zip) | The dataset: 11 tables in `tables/` with the same keys as the database, plus 3 ready aggregates in `bi/` for Tableau or Power BI |
| [dataset_info.json](dataset_info.json) | Row counts, period, time zone and random seed |
| [action_dictionary.csv](action_dictionary.csv) | 35 user actions grouped into feature areas |
| [real_stats_readonly.sql](real_stats_readonly.sql) | Read-only SQL for the same metrics on the real Neon database. It never selects emails, usernames or password hashes |

## Charts

| Chart | Question it answers | Main result in the synthetic data |
| --- | --- | --- |
| Registrations and active users per week | Is the platform growing? | Active users grow almost every week, to about 590; registrations come in waves at the start of the semester |
| Largest communities | Which clubs pull students in? | The programming club leads (131 members), then robotics and campus volunteers |
| Event fill rate vs capacity | Are seats used well? | Many events reach 100%; large volunteering events stay half empty |
| Activity by day and hour | When should organizers post? | Evenings (16:00–22:00) are the busiest time, especially on Monday |
| Feature usage | What do students actually use? | Posts and reactions (29.6%) and the feed (18.1%) lead; events and tickets are 9.2% of actions |

## Real data

`real_stats_readonly.sql` runs the same aggregates in the Neon SQL Editor or in pgAdmin. Only aggregate numbers leave the database.
