# Lab 05 — Updates & maintenance

A homelab is not finished when it starts. It is finished when it
survives the boring parts: an image update, a config change, a
container that died at 3 a.m., and logs that never stop growing.

## What you will do

1. Change the app's version through configuration — no rebuild.
2. Update an image the right way: pull, recreate, verify.
3. Prove the restart policy brings a dead container back.
4. Prove log rotation is actually configured.
5. Clean up safely with `docker system prune`.

## Steps

### 1. Change the version without rebuilding

The notes app reports its version from the `APP_VERSION`
environment variable, which Compose reads from `.env`:

```bash
curl --resolve notes.localhost:443:127.0.0.1 -k https://notes.localhost/health
```

Expected: `{"status": "ok", "version": "1.0.0"}`. (After Lab 04
the proxy is HTTPS — use `-k` unless your browser trust store
covers curl, and `--resolve :443`. If you skipped Lab 04, use
plain `http://` with `--resolve :80`.)

Now change the version:

```bash
sed -i 's/^APP_VERSION=.*/APP_VERSION=1.1.0/' .env
docker compose up -d notes
curl --resolve notes.localhost:443:127.0.0.1 -k https://notes.localhost/health
```

Expected: `{"status": "ok", "version": "1.1.0"}`. Compose saw
the environment change and recreated the container — no image
rebuild, because the image never changed. The image is the code;
the environment is the configuration; changing the configuration
recreates the container, not the image.

Put it back:

```bash
sed -i 's/^APP_VERSION=.*/APP_VERSION=1.0.0/' .env
docker compose up -d notes
```

### 2. Update an image: pull, recreate, verify

Check what is outdated. There is no `docker compose outdated`,
so look at what you have and what is current:

```bash
docker compose images
docker compose pull caddy
```

`pull` downloads the newest image matching the tag. The tag in
the Compose file is `caddy:2.11.9` — a pinned version — so
`pull` only re-downloads that exact version. To actually move to
a newer Caddy, you edit the tag in the Compose file first, then
pull, then recreate:

```bash
docker compose up -d caddy
docker compose ps
```

Recreating a container is the update. There is no "upgrade in
place" for containers: you stop the old one and start a new one
from the new image, with the same volumes and the same config.
That is why pinning versions matters — `caddy:2.11.9` updates
when you decide it does, not when the registry changes under you.

Verify after every update, the same way every time:

```bash
bash labs/capstone/verify.sh
```

Eight checks. If any of them fails, the update is not done.

### 3. Prove the restart policy works

Every service in the Compose file has `restart: unless-stopped`.
Crash the notes container and watch what happens — from *inside*
the container, so Docker sees a crash rather than a deliberate
stop:

```bash
docker exec homelab-notes sh -c 'kill -9 1'
sleep 3
docker compose ps
curl --resolve notes.localhost:443:127.0.0.1 -k https://notes.localhost/health
```

Expected: the notes container is `running` again, and the health
endpoint answers. Docker restarted it because the policy says
so. `unless-stopped` means "always restart, unless a human
deliberately stopped it" — which is what you want on a machine
that reboots at 3 a.m. for updates.

The distinction matters: `docker kill homelab-notes` does the
same thing from the *outside*, and Docker treats that as you
deliberately stopping it — the policy does not fire, and the
container stays stopped (`docker compose ps` shows
`Exited (137)` and the restart count stays at 0). A process
dying by itself is a crash, and that is what the policy is for.
If you try the outside kill, bring the container back with
`docker compose up -d notes` before moving on. The other
policies: `no` (never restart), `on-failure` (only on a
non-zero exit), `always` (restart even after a deliberate
stop — surprising after a reboot, which is why this stack does
not use it).

### 4. Prove log rotation is configured

```bash
docker inspect homelab-notes --format '{{json .HostConfig.LogConfig}}'
docker compose logs notes --tail 5
```

Expected: `LogConfig` shows `Type: json-file`, `MaxSize: 10m`,
`MaxFile: 3` — each container keeps at most three 10 MB log
files. Without that, `json-file` logging grows forever, and a
chatty container fills your disk in a month. Disk-full is Lab 06
and the capstone's problem too; this is the cheap prevention.

### 5. Clean up safely

```bash
docker images
docker system df
docker system prune -f
docker system df
```

`prune` removes stopped containers, unused networks, and
dangling images — the leftovers of every experiment you ran.
Read the output before you confirm: it tells you exactly what
it is about to delete. Two things `prune` does NOT touch:
named volumes (your data) and images that a container still
references. If you ever need those gone, the flags are
`--volumes` and `-a` — and you should only use them when you
can say out loud what you are deleting and why.

## What just happened

- **Configuration changes recreate containers; image changes
  rebuild them.** `docker compose up -d` after an `.env` edit
  recreates the container from the same image. An image update
  is `pull` + `up -d`. Neither touches the volumes.
- **Pinned tags are a decision, not a default.** `caddy:2.11.9`
  means you update when you choose to. `caddy:latest` means the
  registry updates you whenever you pull.
- **Restart policies are the 3 a.m. plan.** `unless-stopped` is
  the homelab default: the stack comes back after a reboot
  without anyone touching it.
- **Logs are disk usage.** Ten megabytes times three files is a
  budget, not a hope. Check `docker system df` monthly.

## Troubleshooting

- `up -d notes` did not pick up the new version — Compose only
  recreates a container when its configuration changed. If you
  edited `.env` but the service does not use that variable,
  nothing happens. The notes service reads `APP_VERSION`, so it
  does.
- The health endpoint still shows the old version after a
  recreate — you are looking at a cached response, or the old
  container is still running. `docker compose ps` shows the
  container's age; a fresh one is seconds old.
- `docker kill` left the container stopped instead of restarting
  it — that is Docker working as designed, not a bug: an explicit
  kill is treated as a deliberate stop, so the restart policy does
  not fire. Crash it from the inside instead
  (`docker exec homelab-notes sh -c 'kill -9 1'`) and watch it
  come back. Bring a killed container back with
  `docker compose up -d notes`.
- `prune` freed almost nothing — that means the stack is tidy
  already. `docker system df` shows where the space actually is.

## Check your work

- [ ] Changing `APP_VERSION` in `.env` and running `up -d notes` changes the version in `/health`
- [ ] `docker compose pull` + `up -d` recreates a service from the pulled image
- [ ] `bash labs/capstone/verify.sh` passes after the update
- [ ] Crashing the notes app from inside its container (`docker exec homelab-notes sh -c 'kill -9 1'`) results in a running container a few seconds later
- [ ] `docker inspect` shows `MaxSize: 10m, MaxFile: 3` on the notes container
- [ ] `docker system prune` runs and you can say what it removed
