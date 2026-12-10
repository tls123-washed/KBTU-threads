"""Back up the Neon database and prove the backup can be restored.

Usage (from the repository root):
  python tools/backup_neon.py                          # new archive in .runtime/backups
  python tools/backup_neon.py --verify FILE --portable # restore into a temporary local DB and compare

Needs .env.cloud with DATABASE_URL_UNPOOLED (Neon) and .env with a local DATABASE_URL.
Both files are git-ignored. Archives contain real user data and are never committed.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import psycopg
from dotenv import dotenv_values
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo

root = Path(__file__).resolve().parent.parent
tool_directory = Path('D:/PostgreSQL/bin')
output = root / '.runtime/backups'
zone = timezone(timedelta(hours=5))


def postgres_tool(program, connection, arguments, *, input_text=None, show_errors=True):
    parameters = {'host': 'PGHOST', 'port': 'PGPORT', 'dbname': 'PGDATABASE',
                  'user': 'PGUSER', 'password': 'PGPASSWORD', 'sslmode': 'PGSSLMODE',
                  'channel_binding': 'PGCHANNELBINDING', 'sslrootcert': 'PGSSLROOTCERT'}
    environment = {key: value for key, value in os.environ.items() if not key.startswith('PG')}
    environment.update({parameters[key]: value for key, value in connection.items() if key in parameters})
    environment.update(PGCONNECT_TIMEOUT='15', PGCLIENTENCODING='UTF8', LC_MESSAGES='C')
    result = subprocess.run([str(tool_directory / f'{program}.exe'), '--no-password', *arguments],
                            env=environment, capture_output=True, text=True, encoding='utf-8',
                            errors='replace', timeout=180, input=input_text)
    if show_errors and result.stderr.strip():
        details = result.stderr.strip()
        if connection.get('password'):
            details = details.replace(connection['password'], '[hidden]')
        print(details, flush=True)
    if result.returncode != 0:
        raise RuntimeError(f'{program} exited with status {result.returncode}')
    return result.stdout


def table_counts(db):
    tables = db.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename").fetchall()
    return {table: db.execute(sql.SQL('SELECT count(*) FROM {}').format(sql.Identifier('public', table))).fetchone()[0]
            for table, in tables}


def event_summary(db, cutoff):
    return dict(zip(('events', 'archive', 'covers', 'tickets', 'check_ins'), db.execute('''
        SELECT count(*), count(*) FILTER (WHERE starts_at <= %s), count(cover_jpeg),
               (SELECT count(*) FROM public.event_tickets),
               (SELECT count(checked_in_at) FROM public.event_tickets)
        FROM public.events
    ''', (cutoff,)).fetchone(), strict=True))


def write_report(path, report):
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')


def backup():
    output.mkdir(parents=True, exist_ok=True)
    url = dotenv_values(root / '.env.cloud')['DATABASE_URL_UNPOOLED']
    source = conninfo_to_dict(url)
    if not source.get('host', '').endswith('.neon.tech') or source.get('sslmode') != 'require':
        raise RuntimeError('Expected a direct TLS connection to Neon')
    with psycopg.connect(url, connect_timeout=15) as db:
        db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        snapshot, timestamp = db.execute('SELECT pg_export_snapshot(), transaction_timestamp()').fetchone()
        timestamp = timestamp.astimezone(zone)
        name = f'campus-threads-neon-{timestamp:%Y-%m-%d_%H%M%S}'
        archive = output / f'{name}.backup'
        temporary = output / f'.{name}-{uuid4().hex[:8]}.partial'
        if archive.exists():
            raise RuntimeError('A backup with this timestamp already exists')
        try:
            postgres_tool('pg_dump', source, ['--format=custom', '--no-owner', '--no-privileges',
                                            '--snapshot', snapshot, '--file', str(temporary)])
            report = {'backup_file': archive.name, 'source': 'Campus Threads / Neon',
                      'as_of': timestamp.isoformat(), 'server_version': db.execute('SHOW server_version').fetchone()[0],
                      'schema_version': db.execute('SELECT max(version) FROM public.campus_migrations').fetchone()[0],
                      'table_counts': table_counts(db), 'events': event_summary(db, timestamp),
                      'size_bytes': temporary.stat().st_size, 'sha256': hashlib.sha256(temporary.read_bytes()).hexdigest(),
                      'restore_verified': False}
            temporary.rename(archive)
            write_report(archive.with_suffix('.json'), report)
        finally:
            temporary.unlink(missing_ok=True)
    print(f'Created {archive.name} ({report["size_bytes"]} bytes); schema version {report["schema_version"]}.', flush=True)


def verify(filename, portable=False):
    archive = output / Path(filename).name
    report_path = archive.with_suffix('.json')
    report = json.loads(report_path.read_text(encoding='utf-8'))
    listing = postgres_tool('pg_restore', {}, ['--list', str(archive)])
    for table in ('users', 'events', 'event_tickets'):
        if f'TABLE DATA public {table} ' not in listing:
            raise RuntimeError(f'Archive data missing: {table}')
    local_url = dotenv_values(root / '.env')['DATABASE_URL']
    local = conninfo_to_dict(local_url)
    if local.get('host') != '127.0.0.1' or local.get('port') != '55432':
        raise RuntimeError('Restore verification requires the workspace PostgreSQL on 127.0.0.1:55432')
    name = f'campus_backup_{uuid4().hex[:8]}_test'
    admin_url = make_conninfo(local_url, dbname='postgres')
    with psycopg.connect(admin_url, autocommit=True) as admin:
        admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(name)))
        try:
            target = conninfo_to_dict(make_conninfo(local_url, dbname=name))
            if portable:
                restore_and_repack(archive, report, target, name)
                return
            postgres_tool('pg_restore', target, ['--dbname', name, '--exit-on-error', '--single-transaction',
                                                '--no-owner', '--no-privileges', str(archive)], show_errors=False)
            with psycopg.connect(make_conninfo(local_url, dbname=name)) as db:
                verify_contents(db, report)
        finally:
            admin.execute(sql.SQL('DROP DATABASE {}').format(sql.Identifier(name)))
    report.update(restore_verified=True, restore_checked_at=datetime.now(zone).isoformat(),
                  restored_tables=len(report['table_counts']))
    write_report(report_path, report)
    print(f'Restored and matched {report["restored_tables"]} tables in temporary PostgreSQL. Temporary database dropped.', flush=True)


def verify_contents(db, report):
    assert table_counts(db) == report['table_counts']
    assert event_summary(db, datetime.fromisoformat(report['as_of'])) == report['events']
    assert db.execute('SELECT max(version) FROM public.campus_migrations').fetchone()[0] == report['schema_version']
    assert db.execute('SELECT 1 FROM campus_api.live_summary').fetchone() == (1,)


def restore_and_repack(archive, report, target, name):
    # The Neon server adds an internal column-version setting which stock PostgreSQL lacks.
    ddl = postgres_tool('pg_restore', {}, ['--file=-', '--section=pre-data', '--no-owner', '--no-privileges', str(archive)])
    ddl, stripped = re.subn(r'^ALTER TABLE ONLY [^\n;]+ ALTER COLUMN [^\n;]+ SET \(pg_attver=\d+\);\n', '', ddl, flags=re.M)
    if not stripped or 'pg_attver=' in ddl:
        raise RuntimeError('Unexpected representation of Neon column metadata')
    postgres_tool('psql', target, ['--no-psqlrc', '--dbname', name, '--set=ON_ERROR_STOP=1',
                                 '--single-transaction', '--file=-'], input_text=ddl)
    postgres_tool('pg_restore', target, ['--dbname', name, '--section=data', '--section=post-data',
                                        '--single-transaction', '--exit-on-error', '--no-owner', '--no-privileges',
                                        str(archive)], show_errors=False)
    with psycopg.connect(make_conninfo(**target)) as db:
        verify_contents(db, report)
    portable = archive.with_name(archive.stem + '-portable.backup')
    temporary = portable.with_suffix('.partial')
    if portable.exists() or temporary.exists():
        raise RuntimeError('Portable archive path already exists')
    try:
        postgres_tool('pg_dump', target, ['--format=custom', '--no-owner', '--no-privileges', '--file', str(temporary)])
        updated = dict(report, backup_file=portable.name, original_backup=archive.name,
                       neon_column_version_settings_omitted=stripped, size_bytes=temporary.stat().st_size,
                       sha256=hashlib.sha256(temporary.read_bytes()).hexdigest(), restore_verified=False)
        temporary.rename(portable)
        write_report(portable.with_suffix('.json'), updated)
    finally:
        temporary.unlink(missing_ok=True)
    print(f'Created portable archive {portable.name}; {stripped} Neon column-version settings omitted.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', metavar='FILE')
    parser.add_argument('--portable', action='store_true')
    args = parser.parse_args()
    if args.verify:
        verify(args.verify, args.portable)
    else:
        backup()
