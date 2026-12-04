# Troubleshooting

Organized by the error you see. If the error is not here, run
`bash tools/check-env.sh` first — it tells you which half of
the problem is yours.

## Docker

- **`docker: command not found`** — Docker is not installed, or
  your shell has not picked up the new PATH. Restart your
  terminal.
- **`Cannot connect to the Docker daemon`** — Docker Desktop is
  not running, or on Linux your user is not in the `docker`
  group yet. Log out and back in after adding the group.
- **`docker compose` fails with a YAML error** — Compose files
  are YAML: two spaces per level, no tabs. `docker compose
  config -q` is the fastest way to find the bad line.

## The stack will not start

- **A service shows `restarting` forever** — read its logs:
  `docker compose logs <service> --tail 40`. The notes app
  failing to reach Postgres is the usual cause; check
  `DATABASE_URL` against the Postgres user, password, and
  database in `.env`.
- **`502 Bad Gateway` from Caddy** — Caddy is up but the notes
  app is not answering yet. Wait for the healthcheck, then
  retry.
- **The health check returns `{"status": "degraded"}`** — the
  notes app is up but Postgres is not ready. Wait a few
  seconds; the app waits up to 60 seconds for Postgres.
- **A container exits immediately** — usually a missing
  environment variable. `docker compose logs` shows the error;
  the notes app prints a clear message when `DATABASE_URL` is
  missing.

## Networking

- **`Could not resolve host: notes.localhost`** — curl does not
  know `notes.localhost` is your laptop until you tell it: use
  `--resolve notes.localhost:80:127.0.0.1`, or add the hostnames
  to your hosts file (Lab 00, step 5).
- **`curl: (60) SSL certificate problem`** — the Caddy root CA
  is not installed in the right trust store (on macOS, the
  System keychain, not only login). `curl -v` shows the issuer.
- **The browser still warns after installing the CA** —
  browsers cache certificate decisions. Restart the browser, or
  use a private window.
- **A port is already in use** — something else listens on 80
  or 443. Stop it, or stop the other stack first.

## Data

- **A note is gone after `docker compose down`** — that should
  not happen. Check that `homelab-pgdata` is still listed by
  `docker volume ls`. If it is not, something ran `down -v` or
  `docker volume prune`.
- **A note is missing after a restore** — the backup was taken
  before the note was created. Backups are photographs: check
  the archive's timestamp and take a fresh one.
- **`restore.sh` asks for confirmation** — set
  `RESTORE_FORCE=1` when scripting it. The prompt exists so a
  human does not wipe their stack by accident.

Next: [Contributing](Contributing)
