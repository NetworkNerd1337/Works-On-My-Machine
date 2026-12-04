# Lab 06 — Backups & Disaster Recovery

Everything before this lab assumed the stack would keep working.
This lab assumes it will not. A backup you have never restored
is not a backup — it is a file you hope is useful. Today you
restore it, on purpose, before you need it.

## Steps

1. **Make a backup and read it:** `bash tools/backup.sh`
   produces `backups/homelab-....tar.gz`. Look inside it with
   `tar tzf` before you trust it: the config files, the database
   password (`.env`), a manifest, and one tarball per named
   volume. The `caddy-data` tarball holds Caddy's local CA, so a
   restored stack serves the same certificates your browser
   already trusts.
2. **Destroy the stack and restore it:** `docker compose down -v`
   removes the volumes — the database, the Kuma data, the Caddy
   data, all gone. Then `restore.sh` from the newest backup
   recreates the volumes and brings the stack up. Run
   `bash labs/capstone/verify.sh`: all eight checks pass, and
   the note you created before the backup is still listed.
3. **What a backup does not cover:** the backup file itself (it
   lives on the same disk as the stack — copy it somewhere else),
   the images (the manifest lists them; a restore re-pulls them),
   and time (notes created after the backup are not in it).
4. **Write down your schedule:** weekly at minimum, daily is
   better, and the script takes under a minute. Decide where the
   second copy lives — three copies, two kinds of storage, one
   off the machine.

## The lesson

- **The stack stops during a backup for a reason.** A live
  Postgres volume copied mid-write can restore into a database
  that will not start. The script stops the stack, copies quiet
  volumes, then brings it back up.
- **A restore is a wipe with a plan.** `restore.sh` destroys
  the current state on purpose, because restoring into a
  half-alive stack is how you get two databases arguing about
  which one is real.
- **The config files are part of the backup.** A database
  without the password, or a stack without its proxy config, is
  not restorable.
- **The test is the backup.** `verify.sh` passing after a
  restore is the only evidence that matters.

The full lab is in [labs/06-backups-recovery/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/06-backups-recovery/README.md).

Next: [Capstone — The Server Moved](Capstone)
