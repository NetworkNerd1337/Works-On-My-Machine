# Lab 02 — Compose

Four `docker run` commands with the right flags is a party trick.
Four services that start in the right order, on the right network,
with the right environment, every time, is a homelab. That is what
Compose is for: the whole stack described in one file, `docker
compose up` to start it, `docker compose down` to stop it.

## What you will do

1. Read `docker-compose.yml` until you can explain every line.
2. Start the stack, watch the startup order, and prove each service.
3. Learn the Compose lifecycle: `up`, `ps`, `logs`, `exec`, `down`.
4. Add a note through the proxy and prove it survives a restart.

## Steps

### 1. Read the Compose file

```bash
cat docker-compose.yml
```

The file describes four services. Before you run anything, find
the answers to these:

- Which service is the only one with published ports, and why?
- How does the notes app know where Postgres is? (Hint: look at
  `DATABASE_URL` and `depends_on`.)
- What makes the stack wait for Postgres to be ready before the
  notes app starts? (Hint: `healthcheck` + `condition:
  service_healthy`.)
- Where does the notes data live when every container is stopped?
  (Hint: `volumes: pgdata`.)
- What is `restart: unless-stopped` promising you?

Validate the file without starting anything:

```bash
docker compose config -q && echo "compose file is valid"
```

`docker compose config` renders the file with variables
substituted — it is the fastest way to catch a typo, a bad
variable, or a port you did not mean to publish.

### 2. Start the stack and watch the order

```bash
docker compose up -d --build
docker compose ps
```

Expected: four containers, all `running`. The `notes` container
may show `(healthy)` and `postgres` shows `(healthy)` too — the
healthchecks in the Compose file are what `depends_on:
condition: service_healthy` waits on. Watch the startup in the
logs:

```bash
docker compose logs notes --tail 20
docker compose logs postgres --tail 5
```

You should see the notes app print `Database is ready.` — that is
`wait_for_db.py` finishing, before gunicorn starts.

### 3. Prove each service through the proxy

```bash
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/health
curl --resolve kuma.localhost:80:127.0.0.1 http://kuma.localhost/ -o /dev/null -w "%{http_code}\n"
```

Expected: `{"status": "ok", ...}` and `200`. Nothing else should
answer on your laptop — check:

```bash
curl --max-time 2 http://localhost:8000/health || echo "port 8000 is closed, as intended"
curl --max-time 2 http://localhost:3001/ || echo "port 3001 is closed, as intended"
```

The app and Kuma are only reachable through Caddy. That is a
design decision, not an accident: one door, and the door is the
only thing listening.

### 4. The Compose lifecycle

```bash
docker compose exec notes env | grep DATABASE_URL
docker compose exec postgres pg_isready -U notes -d notes
docker compose stop notes
docker compose ps
docker compose start notes
docker compose ps
```

`exec` runs a command in a service's container. `stop`/`start`
pause and resume without deleting anything — the containers keep
their data and their names. Compare with `down`:

```bash
docker compose down
docker compose ps
docker compose up -d
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/health
```

`down` removes the containers (but not the named volumes — the
data survives). `up -d` recreates them. The notes app still
answers, because its data lives in the `pgdata` volume, not in
the container.

### 5. Prove the data survives a restart

```bash
curl --resolve notes.localhost:80:127.0.0.1 -X POST http://notes.localhost/api/notes \
  -H 'Content-Type: application/json' \
  -d '{"body": "survives a restart"}'
docker compose restart notes
sleep 3
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/api/notes
```

Expected: the note you just created is still listed. `restart`
kills the container and starts a fresh one from the same image —
and the note is still there, because it never lived in the
container. It lives in Postgres, in the `pgdata` volume. Lab 03
is about exactly where that is, and what happens when the volume
goes away.

## What just happened

- **Compose is a description, not a script.** One file says what
  the stack is; `up`/`down` make reality match it. If you can
  describe it, you can rebuild it — which is the whole point of
  the capstone.
- **`depends_on` with `service_healthy` is a startup order, not a
  guarantee.** It waits until Postgres answers `pg_isready`, then
  starts the app. Without it, the app would crash-loop on a slow
  machine while Postgres was still starting.
- **`down` removes containers, not volumes.** Named volumes
  survive `down`, `restart`, and `stop`. Only `down -v` removes
  them — and that is a deliberate, destructive act. Lab 03 shows
  you what it costs.
- **The internal network is DNS.** Services reach each other by
  service name (`postgres`, `notes`, `uptime-kuma`) — no IPs, no
  hosts file, no port publishing between them.

## Troubleshooting

- `docker compose config` fails with `mapping values are not
  allowed` — a YAML indentation error. Compose files are YAML;
  two spaces per level, no tabs.
- A service shows `restarting` forever — read its logs:
  `docker compose logs <service> --tail 40`. The notes app
  failing to reach Postgres is the usual cause; check
  `DATABASE_URL` against the Postgres user/password/database.
- `curl` to `notes.localhost` returns `502 Bad Gateway` — Caddy
  is up but the notes app is not answering yet. Wait for the
  healthcheck, then retry.
- `docker compose ps` shows a service `exited` — `docker compose
  logs` tells you why. A container that exits immediately is
  usually a missing environment variable (see Lab 01).

## Check your work

- [ ] You can explain, in your own words, what each service in `docker-compose.yml` does
- [ ] `docker compose config -q` passes
- [ ] `docker compose ps` shows four containers, all `running`
- [ ] Notes and Kuma both answer through the proxy
- [ ] Ports 8000 and 3001 answer nothing directly on the host
- [ ] A note created through the proxy survives `docker compose restart notes`
- [ ] `docker compose down` + `docker compose up -d` brings the stack back, data intact
