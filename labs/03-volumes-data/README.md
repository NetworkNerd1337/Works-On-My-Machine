# Lab 03 — Volumes & data

A container's filesystem is disposable by design. Everything you
care about lives somewhere else — and this lab is about knowing
exactly where, and what happens when that somewhere goes away.

## What you will do

1. Find where the notes data actually lives.
2. Prove a named volume survives `docker compose down`.
3. Prove `docker compose down -v` destroys it — and feel the cost.
4. Use a bind mount for the one file you edit by hand.
5. Back the data up and bring it back.

## Steps

### 1. Where does the data live?

```bash
docker volume ls
docker volume inspect homelab-pgdata
```

Expected: a volume named `homelab-pgdata`, with a `Mountpoint`
under Docker's data directory (on Docker Desktop, inside the VM).
That directory is not yours to edit — Docker owns it. The volume
is the unit you manage; the files inside it are Postgres's business.

Create a note you will track through the whole lab:

```bash
curl --resolve notes.localhost:80:127.0.0.1 -X POST http://notes.localhost/api/notes \
  -H 'Content-Type: application/json' \
  -d '{"body": "volume test note"}'
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/api/notes
```

### 2. A named volume survives `down`

```bash
docker compose down
docker compose up -d
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/api/notes
```

Expected: the note is still there. `down` removed the
containers; the `pgdata` volume stayed. This is the normal case,
and the reason named volumes are the default for databases.

### 3. `down -v` destroys it

Back the data up first — you will want it back in step 5:

```bash
bash tools/backup.sh
```

Now destroy everything, on purpose:

```bash
docker compose down -v
docker volume ls
docker compose up -d
sleep 5
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/api/notes
```

Expected: an empty list. The note is gone. The containers are
brand new, Postgres initialized an empty database, and nothing in
the stack remembers the note ever existed. `-v` is three
characters and a whole database. This is the mistake Lab 06
exists to make survivable.

### 4. A bind mount is for files you edit

The Caddyfile is the opposite of the database: a file you edit by
hand, in your editor, in the repo. That is why it is a bind mount
in the Compose file, not a volume:

```yaml
volumes:
  - ./Caddyfile:/etc/caddy/Caddyfile:ro
```

The left side is a path on your laptop; the right side is a path
in the container; `:ro` means the container can read it but never
change it. Edit it and reload Caddy — no rebuild, no restart of
the other services:

```bash
docker compose exec caddy caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
```

Expected: `Valid configuration`. (You will actually change the
Caddyfile in Lab 04. For now, notice the shape: config you own
lives in a bind mount; data the app owns lives in a named volume.
Mixing those two up is the most common self-hosting mistake.)

### 5. Bring the note back

```bash
ls -t backups/homelab-*.tar.gz | head -1
RESTORE_FORCE=1 bash tools/restore.sh "$(ls -t backups/homelab-*.tar.gz | head -1)"
curl --resolve notes.localhost:80:127.0.0.1 http://notes.localhost/api/notes
```

Expected: the volume test note is back. The restore recreated
the volumes from the backup archive and brought the stack up.
You just proved the backup works — which is the entire point of
Lab 06, and the reason the restore is a script you run, not a
paragraph you trust.

## Named volume vs bind mount

| | Named volume | Bind mount |
| --- | --- | --- |
| What it is | Docker-managed storage, named in the Compose file | A path on your laptop, mounted into the container |
| Who owns the files | The container (Postgres owns `pgdata`) | You (you edit `Caddyfile` in your editor) |
| Survives `docker compose down` | Yes | Yes — it is just a file on your laptop |
| Survives `docker compose down -v` | **No** | Yes |
| Backed up by `tools/backup.sh` | Yes, as a tarball per volume | Yes, as a file in the archive |
| Use it for | Databases, app data, anything the app writes | Config files you edit, certificates you manage |

## Troubleshooting

- `docker volume inspect` says `no such volume` — the project
  name matters. This stack sets `name: homelab` in the Compose
  file, so volumes are `homelab-pgdata`. If you run Compose from
  another directory without the file, the project name changes.
- The note is gone after plain `docker compose down` — that
  should not happen. Check that `pgdata` is still listed by
  `docker volume ls`; if it is, something else removed it (a
  `down -v` in your history, or a `docker volume prune`).
- `restore.sh` asks for confirmation and you are scripting it —
  set `RESTORE_FORCE=1`. The prompt exists so a human does not
  wipe their stack by accident.
- `tar: ... Cannot open: No such file or directory` in a backup
  — the volume name in the script must match the Compose project
  name. Both say `homelab`.

## Check your work

- [ ] `docker volume inspect homelab-pgdata` shows a mountpoint
- [ ] The volume test note survives `docker compose down` + `up -d`
- [ ] The note is gone after `docker compose down -v` + `up -d`
- [ ] You can explain why the Caddyfile is a bind mount and `pgdata` is a named volume
- [ ] A backup archive exists in `backups/`
- [ ] After `restore.sh`, the volume test note is back
