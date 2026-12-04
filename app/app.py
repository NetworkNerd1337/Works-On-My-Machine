"""Notes — the tiny app this whole series self-hosts.

A Flask notes app with a Postgres backend. Small on purpose: Docker
is the hard part, not the app. State lives in Postgres, so a lost
volume is a real loss — which is the point of Lab 03 and Lab 06.

The app imports cleanly without a database configured: routes that
need the database answer 503 until DATABASE_URL is set and the
database answers. The entrypoint script (entrypoint.sh) is what
refuses to start without DATABASE_URL — that is the "works on my
machine" moment in Lab 01.
"""

import os

import psycopg
from flask import Flask, jsonify, request

APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")

INDEX_HTML = """<!doctype html>
<html>
<head><title>Notes</title></head>
<body>
<h1>Notes</h1>
{error}
<form method="post" action="/api/notes">
<input name="body" placeholder="Write a note..." size="40">
<button type="submit">Add</button>
</form>
<ul>
{items}
</ul>
<p><small>notes app v{version} — data lives in Postgres.</small></p>
</body>
</html>
"""


def create_app():
    app = Flask(__name__)

    def get_conn():
        database_url = os.environ.get("DATABASE_URL")
        if not database_url:
            return None
        return psycopg.connect(database_url, connect_timeout=3)

    def list_notes():
        conn = get_conn()
        if conn is None:
            return None
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id, body FROM notes ORDER BY id")
                return [{"id": row[0], "body": row[1]} for row in cur.fetchall()]
        finally:
            conn.close()

    @app.get("/health")
    def health():
        conn = get_conn()
        if conn is None:
            return jsonify({"status": "degraded", "reason": "no database configured"}), 503
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        except Exception as exc:  # noqa: BLE001 - health must never raise
            return jsonify({"status": "degraded", "reason": str(exc)}), 503
        finally:
            conn.close()
        return jsonify({"status": "ok", "version": APP_VERSION})

    @app.get("/")
    def index():
        notes = list_notes()
        if notes is None:
            error = "<p><strong>No database configured.</strong> Set DATABASE_URL.</p>"
            items = ""
        else:
            error = ""
            items = "".join(f"<li>{n['body']}</li>" for n in notes)
        return INDEX_HTML.format(error=error, items=items, version=APP_VERSION)

    @app.get("/api/notes")
    def api_list():
        notes = list_notes()
        if notes is None:
            return jsonify({"error": "no database configured"}), 503
        return jsonify(notes)

    @app.post("/api/notes")
    def api_create():
        data = request.get_json(silent=True) or {}
        body = data.get("body") or request.form.get("body", "")
        body = body.strip()
        if not body:
            return jsonify({"error": "body is required"}), 400
        conn = get_conn()
        if conn is None:
            return jsonify({"error": "no database configured"}), 503
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO notes (body) VALUES (%s) RETURNING id",
                    (body,),
                )
                note_id = cur.fetchone()[0]
            conn.commit()
        finally:
            conn.close()
        if request.is_json:
            return jsonify({"id": note_id, "body": body}), 201
        return (
            '<p>Note added. <a href="/">Back to notes</a></p>',
            201,
            {"Content-Type": "text/html"},
        )

    @app.delete("/api/notes/<int:note_id>")
    def api_delete(note_id):
        conn = get_conn()
        if conn is None:
            return jsonify({"error": "no database configured"}), 503
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
                deleted = cur.rowcount
            conn.commit()
        finally:
            conn.close()
        if deleted == 0:
            return jsonify({"error": "not found"}), 404
        return jsonify({"deleted": note_id})

    return app


app = create_app()
