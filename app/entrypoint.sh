#!/bin/sh
# Notes app entrypoint: refuse to start without a database, wait for
# Postgres, create the table, then hand over to gunicorn.
#
# The DATABASE_URL check is the whole point of Lab 01: this image
# runs on its own and exits immediately with a clear error if you
# forget the environment variable — the same image the author runs
# with the variable set, where it "works on my machine".
set -e

if [ -z "$DATABASE_URL" ]; then
  echo "ERROR: DATABASE_URL is not set." >&2
  echo "The notes app needs a Postgres database. Set DATABASE_URL like:" >&2
  echo "  postgresql://notes:notes-secret@postgres:5432/notes" >&2
  echo "This image does not ship a database." >&2
  exit 1
fi

python wait_for_db.py

exec gunicorn --bind 0.0.0.0:8000 --workers 2 app:app
