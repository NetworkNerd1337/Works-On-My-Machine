# Lab 00 — Setup

Get Docker running, prove your machine is ready, and start the
homelab for the first time. Everything after this lab assumes this
one is green.

## What you will do

1. Install Docker (Desktop on macOS/Windows, Engine on Linux).
2. Run the environment check — ten checks, all must pass.
3. Create your `.env` file.
4. Start the stack and prove the notes app answers.

## Steps

### 1. Install Docker

- **macOS / Windows:** install Docker Desktop from docker.com and
  start it. Wait for the whale icon to say the engine is running.
- **Linux:** install Docker Engine from your distribution's docs,
  then add your user to the `docker` group so you do not need `sudo`
  for every command. Log out and back in after adding the group.

Prove it:

```bash
docker run hello-world
```

You should see `Hello from Docker!` — the engine pulled an image,
ran it, and the container printed and exited.

### 2. Clone the repo and run the environment check

```bash
git clone https://github.com/NetworkNerd1337/Works-On-My-Machine.git
cd Works-On-My-Machine
bash tools/check-env.sh
```

The script runs ten checks: the `docker` CLI, the Compose plugin,
the daemon answering, `curl`, `python3`, `git`, ports 80 and 443
free on 127.0.0.1, 2 GB of free disk, a `.env` file, and the stack
files present. The `.env` check will fail right now — that is
expected, step 3 fixes it.

### 3. Create your .env file

```bash
cp .env.example .env
```

Open `.env` and change `POSTGRES_PASSWORD`. The default
(`notes-secret`) is a lab default, not a password. `.env` is
gitignored on purpose — it holds a password, so it never goes
into git. It IS included in `tools/backup.sh`, because a backup
without the database password is a backup you cannot restore from.

### 4. Start the stack

```bash
docker compose up -d --build
```

The first run downloads the Caddy, Postgres, and Uptime Kuma
images and builds the notes app image. It takes a minute or two.
Then prove the notes app answers through the proxy:

```bash
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/health
```

Expected output:

```json
{"status": "ok", "version": "1.0.0"}
```

And Uptime Kuma:

```bash
curl --resolve kuma.localhost:80:127.0.0.1 http://kuma.localhost/ -o /dev/null -w "%{http_code}\n"
```

Expected: `200`.

### 5. Make the hostnames work in your browser (optional, recommended)

`--resolve` tells curl where the hostname lives. Your browser
cannot do that, so add both hostnames to your hosts file:

```
127.0.0.1 notes.localhost kuma.localhost
```

- macOS / Linux: `/etc/hosts` (needs sudo).
- Windows: `C:\Windows\System32\drivers\etc\hosts` (open Notepad as
  Administrator).

Then open http://notes.localhost in your browser. You should see
the notes page.

## What just happened

`docker compose up -d --build` started four containers on one
internal network:

| Container | What it is |
| --- | --- |
| `homelab-caddy` | The reverse proxy. The only container with ports on your laptop (80 and 443, localhost only). |
| `homelab-notes` | The notes app (Flask + gunicorn). No published port — only Caddy can reach it. |
| `homelab-postgres` | Postgres 18. No published port — only the notes app can reach it. |
| `homelab-kuma` | Uptime Kuma. No published port — only Caddy can reach it. |

Caddy routes by hostname: `notes.localhost` goes to the notes app,
`kuma.localhost` goes to Uptime Kuma. That is the whole trick of a
reverse proxy — one door, many rooms behind it.

## Troubleshooting

- `docker: command not found` — Docker is not installed, or your
  shell has not picked up the new PATH. Restart your terminal.
- `Cannot connect to the Docker daemon` — Docker Desktop is not
  running, or on Linux your user is not in the `docker` group yet.
- `check-env.sh` fails on ports 80/443 — something is already
  listening there (another web server, or a previous Caddy). Stop
  it, or stop the other stack first.
- `curl` returns `Could not resolve host: notes.localhost` — you
  forgot `--resolve` (or the hosts-file entry). Curl does not know
  `notes.localhost` is your laptop until you tell it.
- The health check returns `{"status": "degraded"}` — the notes app
  is up but Postgres is not ready yet. Wait a few seconds and try
  again; the app's startup waits up to 60 seconds for Postgres.

## Check your work

- [ ] `docker run hello-world` prints `Hello from Docker!`
- [ ] `bash tools/check-env.sh` reports 10/10 checks passed
- [ ] `.env` exists and `POSTGRES_PASSWORD` is not the default
- [ ] `docker compose ps` shows four containers, all `running`
- [ ] `curl http://notes.localhost/health` (with `--resolve`) returns `{"status": "ok"}`
- [ ] `curl http://kuma.localhost/` (with `--resolve`) returns 200
- [ ] http://notes.localhost opens in your browser
