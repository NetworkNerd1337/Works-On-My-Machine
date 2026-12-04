# Lab 06 — Backups & disaster recovery

Everything before this lab assumed the stack would keep working.
This lab assumes it will not. A backup you have never restored
is not a backup — it is a file you hope is useful. Today you
restore it, on purpose, before you need it.

## What you will do

1. Make a backup with `tools/backup.sh` and read what is in it.
2. Destroy the stack — volumes and all — and restore from the backup.
3. Prove every note survived.
4. Learn what a backup does not cover, and write down your schedule.

## Steps

### 1. Make a backup and read it

First, put something worth losing in the database:

```bash
curl --resolve notes.localhost:443:127.0.0.1 -k -X POST https://notes.localhost/api/notes \
  -H 'Content-Type: application/json' \
  -d '{"body": "lab 06 note — must survive"}'
```

(If you skipped Lab 04, use plain `http://` with `--resolve
:80` — the same applies to every command in this lab.)

Now back it up:

```bash
bash tools/backup.sh
ls -lh backups/
```

Expected: a file like `backups/homelab-20261204-093000.tar.gz`.
Look inside it before you trust it:

```bash
tar tzf "$(ls -t backups/homelab-*.tar.gz | head -1)"
```

Expected contents:

```
docker-compose.yml
Caddyfile
.env
manifest.txt
pgdata.tar.gz
kuma-data.tar.gz
caddy-data.tar.gz
```

The config files, the database password (`.env`), a manifest
saying when the backup was made and which images the stack runs,
and one tarball per named volume. The `caddy-data` tarball holds
Caddy's local CA — restoring it means the restored stack serves
the same certificates your browser already trusts, so you do not
have to install the root CA again.

### 2. Destroy the stack and restore it

```bash
docker compose down -v
docker volume ls
```

Expected: no `homelab_*` volumes. The database, the Kuma data,
the Caddy data — all gone. This is the disaster, simulated on
your own terms.

Restore from the newest backup:

```bash
RESTORE_FORCE=1 bash tools/restore.sh "$(ls -t backups/homelab-*.tar.gz | head -1)"
```

The script restores the config files first, removes whatever
state is left, recreates the volumes from the archive, and
brings the stack back up. Wait for it to become healthy, then
prove it:

```bash
bash labs/capstone/verify.sh
```

Expected: all eight checks pass. Then the note:

```bash
curl --resolve notes.localhost:443:127.0.0.1 -k https://notes.localhost/api/notes
```

Expected: the "lab 06 note — must survive" is listed. The
backup worked — and now you know it works, because you watched
it work, instead of discovering otherwise on the day the disk
died.

### 3. What a backup does not cover

A backup restores *this stack, on this machine, from this file*.
It does not cover:

- **The backup file itself.** It lives in `backups/` on the same
  disk as the stack. A dead disk takes the backup with it. Copy
  the archive somewhere else — a USB stick, another machine, an
  external drive — and test restoring from *that* copy at least
  once.
- **The images.** The manifest lists them, but the archive does
  not contain them. A restore re-pulls them from the registry,
  which needs the internet and the tags to still exist. Pinned
  tags (Lab 05) are what make that reliable.
- **Time.** A backup is a photograph, not a live replica. Notes
  created after the backup are not in it. That is why a backup
  needs a schedule, not just a script.

### 4. Write down your schedule

Put a reminder in your calendar, or a cron job on the machine
that runs the stack. A weekly backup is the honest minimum for
a homelab you actually use; daily is better, and the script
takes under a minute. While you are at it, decide where the
second copy lives — the 3-2-1 rule, in homelab form: three
copies of the data, on two different kinds of storage, one of
them off the machine.

## What just happened

- **The stack stops during a backup for a reason.** A live
  Postgres volume copied mid-write can restore into a database
  that will not start. `backup.sh` runs `docker compose down`
  first, copies quiet volumes, then brings the stack back up.
  The downtime is seconds; the consistency is the point.
- **A restore is a wipe with a plan.** `restore.sh` destroys
  the current state on purpose (`down -v`), because restoring
  into a half-alive stack is how you get two databases arguing
  about which one is real.
- **The config files are part of the backup.** `docker-compose.yml`,
  `Caddyfile`, and `.env` are in the archive because a database
  without the password, or a stack without its proxy config, is
  not restorable.
- **The test is the backup.** `verify.sh` passing after a
  restore is the only evidence that matters. A backup you have
  never restored is a hope, not a plan.

## Troubleshooting

- `restore.sh` asks for confirmation and you are scripting it —
  set `RESTORE_FORCE=1`. The prompt exists so a human does not
  wipe their stack by accident.
- `verify.sh` fails on the notes check after a restore — the
  stack is still starting. Postgres takes a few seconds; poll
  `verify.sh` again instead of changing anything.
- The note is missing after a restore — the backup was taken
  before the note was created. Backups are photographs: check
  the archive's timestamp with `ls -l backups/` and take a fresh
  one.
- `tar: ... Cannot open` during a backup — the volume name in
  the script must match the Compose project name. Both say
  `homelab`, because the Compose file sets `name: homelab`.

## Check your work

- [ ] A backup archive exists in `backups/` and `tar tzf` shows all seven entries
- [ ] After `docker compose down -v`, no `homelab_*` volumes remain
- [ ] After `restore.sh`, `bash labs/capstone/verify.sh` passes 8/8
- [ ] The "lab 06 note — must survive" is listed after the restore
- [ ] You can say where the second copy of the backup lives (or will live)
- [ ] You have a backup schedule written down — weekly at minimum
