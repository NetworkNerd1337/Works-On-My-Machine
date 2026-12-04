# Lab 03 — Volumes & Data

A container's filesystem is disposable by design. Everything you
care about lives somewhere else — and this lab is about knowing
exactly where, and what happens when that somewhere goes away.

## Steps

1. **Find where the data lives:** `docker volume inspect
   homelab_pgdata`. The volume is the unit you manage; the files
   inside it are Postgres's business.
2. **Prove a named volume survives `down`:** create a note,
   `docker compose down`, `up -d` — the note is still there.
3. **Prove `down -v` destroys it:** back up first
   (`bash tools/backup.sh`), then `docker compose down -v` and
   bring the stack up. The note is gone. `-v` is three characters
   and a whole database.
4. **A bind mount is for files you edit:** the Caddyfile is a
   bind mount because you edit it by hand. Config you own lives
   in a bind mount; data the app owns lives in a named volume.
   Mixing those two up is the most common self-hosting mistake.
5. **Bring the note back:** `restore.sh` from the backup you
   made in step 3. The note is back — you just proved the backup
   works.

## Named volume vs bind mount

| | Named volume | Bind mount |
| --- | --- | --- |
| What it is | Docker-managed storage, named in the Compose file | A path on your laptop, mounted into the container |
| Who owns the files | The container | You |
| Survives `down` | Yes | Yes |
| Survives `down -v` | **No** | Yes |
| Backed up by `backup.sh` | Yes, as a tarball per volume | Yes, as a file in the archive |
| Use it for | Databases, app data | Config files you edit |

The full lab is in [labs/03-volumes-data/README.md](https://github.com/NetworkNerd1337/Works-On-My-Machine/blob/main/labs/03-volumes-data/README.md).

Next: [Lab 04 — Networking & Reverse Proxy](Lab-04-Networking-and-Reverse-Proxy)
