# Backup and restore

**Owner:** Gulim (25B150372). **Script:** [`tools/backup_neon.py`](../../tools/backup_neon.py).

## Why

All real data (accounts, posts, events, tickets) is in one Neon PostgreSQL database on a free plan. If the database is lost or a bad migration damages it, we need a copy that we **know** can be restored.

## Procedure

1. **Back up.** `backup_neon.py` connects to Neon over TLS with the direct (non-pooled) address. It opens a `REPEATABLE READ, READ ONLY` transaction, exports a snapshot and runs `pg_dump --format=custom` on that snapshot. The archive is consistent even while students keep using the site.
2. **Record a fingerprint.** Next to the archive, the script writes a JSON report: time, schema version, the row count of every table, the number of events, archived events, covers, tickets and check-ins, the file size and its SHA-256.
3. **Restore into a throw-away database.** `backup_neon.py --verify FILE --portable` creates a new temporary database on the local PostgreSQL and restores the archive into it.
4. **Compare.** The row counts, the event summary and the schema version must match the report exactly, and the `campus_api.live_summary` view must work.
5. **Clean up.** The temporary database is dropped. The report is marked `restore_verified: true`.

Neon adds an internal column setting (`pg_attver`) that normal PostgreSQL does not know. The `--portable` mode removes these lines from the restore script, restores the data and saves a second "portable" archive that any PostgreSQL 18 can restore.

## Result (26 November 2026)

| Item | Value |
| --- | --- |
| Source | Neon production database, schema version 10 |
| Archive size | 753,078 bytes (portable copy: 745,387 bytes) |
| Tables restored | 24 of 24, row counts identical |
| Neon-only settings removed | 92 |
| Restore verified | Yes (10:48, Almaty time) |

Archives are stored outside the repository because they contain real user data.

## How to restore after an incident

```powershell
createdb campus_threads_restored
pg_restore --dbname campus_threads_restored --no-owner --no-privileges --single-transaction campus-threads-neon-YYYY-MM-DD_HHMMSS-portable.backup
```

Then point `DATABASE_URL` to the restored database and start the server. `python -m server.manage migrate` brings an older backup up to the current schema version.
