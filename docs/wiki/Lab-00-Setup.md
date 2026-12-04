# Lab 00 — Setup

Get Docker running, prove your machine is ready, and start the
homelab for the first time. Everything after this lab assumes this
one is green.

## Steps

1. **Install Docker** — Docker Desktop on macOS/Windows, Docker
   Engine on Linux. Prove it with `docker run hello-world`.
2. **Clone the repo and run the environment check:**
   `bash tools/check-env.sh` runs ten checks — the `docker` CLI,
   the Compose plugin, the daemon answering, `curl`, `python3`,
   `git`, ports 80 and 443 free, 2 GB of free disk, a `.env` file,
   and the stack files present. The `.env` check fails until step 3.
3. **Create your `.env` file:** `cp .env.example .env`, then change
   `POSTGRES_PASSWORD`. `.env` is gitignored — it holds a password.
4. **Start the stack:** `docker compose up -d --build`. Then prove
   the notes app answers through the proxy:
   `curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/health`
   should return `{"status": "ok", "version": "1.0.0"}`.
5. **Make the hostnames work in your browser:** add
   `127.0.0.1 notes.localhost kuma.localhost` to your hosts file,
   then open http://notes.localhost.

## The stack, in one table

| Container | What it is |
| --- | --- |
| `homelab-caddy` | The reverse proxy. The only container with ports on your laptop. |
| `homelab-notes` | The notes app. No published port — only Caddy can reach it. |
| `homelab-postgres` | Postgres 18. No published port — only the notes app can reach it. |
| `homelab-kuma` | Uptime Kuma. No published port — only Caddy can reach it. |

Caddy routes by hostname: `notes.localhost` goes to the notes app,
`kuma.localhost` goes to Uptime Kuma. One door, many rooms behind it.

The full lab — with troubleshooting for every failure you are
likely to hit — is in [labs/00-setup/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/00-setup/README.md).

Next: [Lab 01 — Your First Container](Lab-01-Your-First-Container)
