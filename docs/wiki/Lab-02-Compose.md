# Lab 02 — Compose

Four `docker run` commands with the right flags is a party trick.
Four services that start in the right order, on the right network,
with the right environment, every time, is a homelab. That is what
Compose is for.

## Steps

1. **Read `docker-compose.yml` until you can explain every line:**
   which service publishes ports (only Caddy), how the app finds
   Postgres (`DATABASE_URL` + `depends_on`), what makes the stack
   wait for Postgres (`healthcheck` + `condition: service_healthy`),
   and where the data lives (`pgdata`).
2. **Validate without starting anything:**
   `docker compose config -q` renders the file with variables
   substituted — the fastest way to catch a typo.
3. **Start the stack and watch the order:** `docker compose up -d
   --build`, then `docker compose ps` and `docker compose logs`.
   The notes app prints `Database is ready.` before gunicorn starts.
4. **Prove each service through the proxy** — notes and Kuma both
   answer, and nothing else on the stack answers directly on the
   host.
5. **Learn the lifecycle:** `exec`, `stop`/`start`, `down`/`up -d`,
   and the difference between them. `down` removes containers but
   not volumes — the data survives.
6. **Prove the data survives a restart:** create a note, restart
   the notes container, list the notes. It is still there, because
   it never lived in the container.

## The lesson

- **Compose is a description, not a script.** One file says what
  the stack is; `up`/`down` make reality match it. If you can
  describe it, you can rebuild it — which is the whole point of
  the capstone.
- **`depends_on` with `service_healthy` is a startup order, not
  a guarantee.** It waits until Postgres answers, then starts
  the app.
- **`down` removes containers, not volumes.** Only `down -v`
  removes them — and that is a deliberate, destructive act.

The full lab is in [labs/02-compose/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/02-compose/README.md).

Next: [Lab 03 — Volumes & Data](Lab-03-Volumes-and-Data)
