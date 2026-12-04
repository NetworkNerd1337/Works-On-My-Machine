# Capstone — The server moved

You have a homelab that works, a backup script you have tested,
and a verifier that tells the truth. Now the server dies, and
all you have is the backup file. Move the whole stack to a "new
machine" — this laptop, wiped clean — and prove every service
answers.

## The scenario

Your server is gone. The disk died, the laptop is a different
machine, the cloud bill came due — pick the story you like. What
survives is one file: the newest backup in `backups/`. Everything
else has to be rebuilt from it.

## What you will do

1. Take a fresh backup (the one in `backups/` might be old).
2. Destroy the stack and the local config files with
   `labs/capstone/break-it.sh`.
3. Prove the verifier fails on the dead homelab.
4. Restore it with `labs/capstone/fix-it.sh`.
5. Prove the verifier passes — and write up the incident.

## Steps

### 1. Back up first

```bash
bash tools/backup.sh
ls -lh backups/
```

If there is no backup, `break-it.sh` will refuse to run — it
checks, because destroying a stack with no backup is not a lab,
it is data loss.

### 2. Break it

```bash
bash labs/capstone/break-it.sh
```

This stops the stack, removes the volumes (`down -v`), and
moves `docker-compose.yml`, `Caddyfile`, and `.env` aside to
`/tmp/capstone-broken/`. Nothing is deleted that the backup
cannot put back — but from the stack's point of view, the server
is dead.

### 3. Prove the verifier fails

```bash
bash labs/capstone/verify.sh
```

Expected: failures. The Compose file is gone, so the config
check fails; no containers are running; nothing answers through
the proxy; the note round-trip fails. A verifier that passes on
a dead stack is worse than no verifier — it tells you everything
is fine while nothing is. This one tells the truth.

Read the failures. Each one names a real thing that is missing.
That is what a good check looks like.

### 4. Fix it

```bash
bash labs/capstone/fix-it.sh
```

One command: it finds the newest backup and runs `restore.sh`,
which restores the config files, recreates the volumes, and
brings the stack up. Then prove it:

```bash
bash labs/capstone/verify.sh
```

Expected: all eight checks pass. If one fails, read it before
you touch anything — the failure names the thing that is still
broken, and the fix is usually "wait for Postgres" or "the
backup was older than the note you are looking for".

### 5. Write it up

Copy `labs/capstone/incident-report-template.md` and fill it in:
what happened, the timeline (backup time, break time, restore
time, green time), what the backup contained and what it did
not, what surprised you, and what you would change next time.
A migration you cannot describe is a migration you cannot
repeat — and the next one will be at 3 a.m.

## What just happened

- **The backup was the whole plan.** There was no second
  machine, no failover, no heroics — one archive file, one
  restore script, one verifier. That is the entire disaster
  recovery plan for this homelab, and it worked because you
  tested it in Lab 06 before you needed it.
- **The verifier is the definition of "done".** Eight checks,
  all passing, is what "the server moved and everything works"
  means. Not "it looks fine", not "the containers are up" —
  the notes app answers through the proxy, a note round-trips,
  a backup exists, the volumes exist, nothing is unhealthy.
- **The config files were in the backup for a reason.** The
  restore put back `docker-compose.yml`, `Caddyfile`, and `.env`
  before it touched the volumes. A database without its password
  or a proxy without its config is not a restored stack.

## Check your work

- [ ] A fresh backup exists in `backups/` before you break anything
- [ ] `bash labs/capstone/verify.sh` FAILS after `break-it.sh`
- [ ] `bash labs/capstone/verify.sh` PASSES 8/8 after `fix-it.sh`
- [ ] A note created before the break is still listed after the fix
- [ ] Uptime Kuma answers through the proxy after the fix
- [ ] The incident report is filled in — timeline, surprises, and one change for next time
