# Lab 05 — Updates & Maintenance

A homelab is not finished when it starts. It is finished when it
survives the boring parts: an image update, a config change, a
container that died at 3 a.m., and logs that never stop growing.

## Steps

1. **Change the version without rebuilding:** the notes app
   reports its version from the `APP_VERSION` environment
   variable, which Compose reads from `.env`. Edit `.env`,
   run `docker compose up -d notes`, and the health endpoint
   shows the new version. Compose saw the environment change
   and recreated the container — no image rebuild, because the
   image never changed. The image is the code; the environment
   is the configuration.
2. **Update an image: pull, recreate, verify.** `docker compose
   pull` downloads the newest image matching the tag. The tag in
   the Compose file is pinned (`caddy:2.11.9`), so pulling only
   re-downloads that exact version — to move to a newer Caddy,
   you edit the tag first, then pull, then recreate with
   `docker compose up -d`. Verify after every update with
   `bash labs/capstone/verify.sh`.
3. **Prove the restart policy works:** crash the notes app from
   inside its own container — `docker exec homelab-notes
   sh -c 'kill -9 1'` — and watch Docker restart it. Every service
   has `restart: unless-stopped` — always restart, unless a human
   deliberately stopped it. That is the 3 a.m. plan. Note the
   distinction: `docker kill` from the outside is treated as a
   deliberate stop, so the policy does not fire; a crash from the
   inside is what the policy is for.
4. **Prove log rotation is configured:** `docker inspect` shows
   `MaxSize: 10m, MaxFile: 3` — each container keeps at most
   three 10 MB log files. Without that, logs grow forever and a
   chatty container fills your disk in a month.
5. **Clean up safely:** `docker system prune` removes stopped
   containers, unused networks, and dangling images. Read the
   output before you confirm. It does not touch named volumes or
   images a container still references.

## The lesson

- **Configuration changes recreate containers; image changes
  rebuild them.** Neither touches the volumes.
- **Pinned tags are a decision, not a default.**
  `caddy:2.11.9` means you update when you choose to.
  `caddy:latest` means the registry updates you whenever you pull.
- **Restart policies are the 3 a.m. plan.** `unless-stopped` is
  the homelab default: the stack comes back after a reboot
  without anyone touching it.
- **Logs are disk usage.** Ten megabytes times three files is a
  budget, not a hope.

The full lab is in [labs/05-updates-maintenance/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/05-updates-maintenance/README.md).

Next: [Lab 06 — Backups & Disaster Recovery](Lab-06-Backups-and-Disaster-Recovery)
