# Works On My Machine

A learning lab for self-hosting with Docker — taking an app that
"works on my machine" and turning it into a homelab that survives
reboots, updates, a full disk, and a move to a new machine.

> Your app runs on your laptop. Your database lives in a container
> you cannot find. Your reverse proxy speaks HTTP. Your backup is a
> file you have never restored. This series fixes all four — and
> leaves you with a stack you actually keep using.

[![Labs](https://img.shields.io/badge/labs-8-brightgreen)](https://github.com/NetworkNerd1337/Works-On-My-Machine)
[![Cost](https://img.shields.io/badge/cost-%240-blue)](https://github.com/NetworkNerd1337/Works-On-My-Machine)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![CI](https://github.com/NetworkNerd1337/Works-On-My-Machine/actions/workflows/ci.yml/badge.svg)](https://github.com/NetworkNerd1337/Works-On-My-Machine/actions/workflows/ci.yml)

## Who this is for

Novice to intermediate learners. You have used Docker — run a
container, maybe written a Compose file — and you want to
self-host something real instead of collecting half-finished
tutorials. No Kubernetes, no cloud account, no domain name:
everything runs on your laptop for $0.

## The reference environment

One Docker Compose stack, `homelab`, that grows lab by lab. The
demo app is notes, a tiny Flask app with a Postgres backend —
small enough that Docker is the hard part, real enough that
volumes, networking, and the proxy all have something genuine
to serve.

| Service | Image | Role |
| --- | --- | --- |
| caddy | caddy:2.11.9 | Reverse proxy — one hostname per service, local HTTPS |
| notes | built from `app/` | The notes app (Flask + gunicorn) |
| postgres | postgres:18.7 | The app's database |
| uptime-kuma | louislam/uptime-kuma:2.5.13 | Status monitoring — the "is it up?" dashboard |

Backups are a script, not a service: `tools/backup.sh` tars the
volumes and the config files into one archive, and
`tools/restore.sh` puts them back. Lab 06 is the restore, and the
rule is stated in the lab: an untested backup is not a backup.

## The labs

| Lab | Title | What you learn |
| --- | --- | --- |
| [00](labs/00-setup) | Setup | Docker, the 10-point environment check, first `docker compose up` |
| [01](labs/01-first-container) | Your first container | Run, exec, logs, stop/remove — and why the image fails without its environment |
| [02](labs/02-compose) | Compose | The multi-service stack: networks, healthchecks, the `up`/`down` lifecycle |
| [03](labs/03-volumes-data) | Volumes & data | Named volumes vs bind mounts, and what `down -v` really costs |
| [04](labs/04-reverse-proxy) | Networking & reverse proxy | Caddy, one hostname per service, local HTTPS, the proxy as the only door |
| [05](labs/05-updates-maintenance) | Updates & maintenance | Config changes, image updates, restart policies, log rotation, safe cleanup |
| [06](labs/06-backups-recovery) | Backups & disaster recovery | The backup script, the restore, and what a backup does not cover |
| [Capstone](labs/capstone) | The server moved | Migrate the whole stack to a "new machine" from one backup file |

## How to use this repo

Start at Lab 00 and go in order — each lab builds on the stack
the previous one left behind. Every lab README has steps with
expected output, a "What just happened" section, troubleshooting
for the failures you will actually hit, and a "Check your work"
list. The wiki (same content, easier to read) is published from
`docs/wiki/` on every push.

## Verification

CI runs the real drills: every lab's key claim is checked
against a live stack in the runner — a container runs and
answers, the stack comes up healthy, a volume backup/restore
round-trips the notes, the proxy answers per hostname, an update
recreates the app, a restore to a fresh state works, and the
capstone verifier fails on the broken stack and passes on the
fixed one. See [VERIFICATION.md](VERIFICATION.md) for what was
verified, what could not be verified here, and every bug found
during the build.

## Why this is free and not for sale

The whole series is $0 and runs on a laptop. Docker, Caddy,
Postgres, and Uptime Kuma are free, and there is nothing to buy.
The labs are here to teach, not to sell.
