# The Reference Environment

One Docker Compose stack, `homelab`, that grows lab by lab. The
demo app is notes, a tiny Flask app with a Postgres backend —
small enough that Docker is the hard part, real enough that
volumes, networking, and the proxy all have something genuine
to serve.

## The stack

| Service | Image | Role |
| --- | --- | --- |
| caddy | caddy:2.11.9 | Reverse proxy — one hostname per service, local HTTPS |
| notes | built from `app/` | The notes app (Flask + gunicorn) |
| postgres | postgres:18.7 | The app's database |
| uptime-kuma | louislam/uptime-kuma:2.5.13 | Status monitoring — the "is it up?" dashboard |

```mermaid
flowchart LR
    Browser([Your browser]) -->|notes.localhost| Caddy[Caddy :80/:443]
    Browser -->|kuma.localhost| Caddy
    Caddy --> Notes[notes :8000]
    Caddy --> Kuma[uptime-kuma :3001]
    Notes --> Postgres[(postgres :5432)]
    classDef dark fill:#1A1A1A,stroke:#C9A86A,color:#F5F1E8
    classDef green fill:#1A1A1A,stroke:#4ADE80,color:#F5F1E8
    classDef blue fill:#1A1A1A,stroke:#38BDF8,color:#F5F1E8
    class Browser dark
    class Caddy green
    class Notes,Postgres,Kuma blue
```

## The rules of this stack

- **Only Caddy publishes ports.** 80 and 443, localhost only.
  The notes app, Postgres, and Uptime Kuma are only reachable
  through the proxy, on the internal Compose network.
- **Services find each other by name.** The app connects to
  `postgres`, Caddy proxies to `notes` and `uptime-kuma`. No IP
  addresses anywhere.
- **Data lives in named volumes.** `pgdata` (the database),
  `kuma-data` (monitors and history), `caddy-data` (certificates
  and state). Config you edit by hand lives in a bind mount:
  the `Caddyfile`.
- **Backups are a script, not a service.** `tools/backup.sh`
  tars the volumes and the config files into one archive;
  `tools/restore.sh` puts them back. Lab 06 is the restore.

## How the labs grow the stack

| Lab | What changes in the stack |
| --- | --- |
| 00 | The stack starts: four containers, plain HTTP |
| 01 | Nothing — you run the app image on its own, outside Compose |
| 02 | You learn the Compose lifecycle on the same stack |
| 03 | You learn where the data lives — and destroy it on purpose |
| 04 | The Caddyfile swaps to HTTPS; the root CA goes into your OS trust store |
| 05 | A config change recreates the app; an image update recreates Caddy |
| 06 | The backup script runs, and a restore proves it works |
| Capstone | The whole stack moves to a "new machine" from one backup file |

Next: [Lab 00 — Setup](Lab-00-Setup)
