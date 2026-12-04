"""Wait for Postgres, then create the notes table.

Run by entrypoint.sh before gunicorn starts. Retries the connection
for up to 60 seconds — Postgres takes a few seconds to accept
connections after the container starts, and a crash loop on a slow
machine is not a useful error message.
"""

import os
import sys
import time

import psycopg

DATABASE_URL = os.environ.get("DATABASE_URL")
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), "schema.sql")

if not DATABASE_URL:
    print("ERROR: DATABASE_URL is not set.", file=sys.stderr)
    print(
        "The notes app needs a Postgres database. Set DATABASE_URL like:",
        file=sys.stderr,
    )
    print(
        "  postgresql://notes:notes-secret@postgres:5432/notes",
        file=sys.stderr,
    )
    sys.exit(1)

last_error = None
for attempt in range(60):
    try:
        conn = psycopg.connect(DATABASE_URL, connect_timeout=3)
        break
    except Exception as exc:  # noqa: BLE001 - report the last one below
        last_error = exc
        time.sleep(1)
else:
    print(f"ERROR: could not reach Postgres after 60s: {last_error}", file=sys.stderr)
    sys.exit(1)

with conn:
    with conn.cursor() as cur:
        cur.execute(open(SCHEMA_PATH, encoding="utf-8").read())
conn.close()
print("Database is ready.")
