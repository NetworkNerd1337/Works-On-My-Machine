#!/bin/bash
# Works On My Machine — back up the whole homelab.
#
# What goes in the archive:
#   - docker-compose.yml, Caddyfile, .env (the config — without the
#     database password in .env, a restore cannot log in to Postgres)
#   - a tarball of each named volume: pgdata, kuma-data, caddy-data
#     (caddy-data holds Caddy's local CA, so a restored stack keeps
#     the same certificates your browser already trusts)
#   - manifest.txt: when it was made, and which images the stack runs
#
# The stack is stopped while the volumes are copied. A live Postgres
# volume copied mid-write is not a backup, it is a wish. The script
# brings the stack back up when it is done.
#
# Usage: bash tools/backup.sh
# Output: backups/homelab-YYYYMMDD-HHMMSS.tar.gz
set -euo pipefail

cd "$(dirname "$0")/.." || exit 1

BACKUP_DIR="${BACKUP_DIR:-backups}"
STAMP="$(date +%Y%m%d-%H%M%S)"
ARCHIVE="$BACKUP_DIR/homelab-$STAMP.tar.gz"
VOLUMES=(pgdata kuma-data caddy-data)

mkdir -p "$BACKUP_DIR"

echo "Stopping the stack so the backup is consistent..."
docker compose down

VOL_TMP="$(mktemp -d)"
trap 'rm -rf "$VOL_TMP"' EXIT

for vol in "${VOLUMES[@]}"; do
  # Compose names volumes <project>_<volume> — underscore, not
  # hyphen. This file pins `name: homelab`, so the real volumes are
  # homelab_pgdata, homelab_kuma-data, homelab_caddy-data. A hyphen
  # here silently backs up an empty volume instead of failing.
  echo "Archiving volume homelab_$vol..."
  # A missing volume (backup before the first `up`) backs up as
  # empty instead of aborting the script mid-run with the stack down.
  docker volume create "homelab_$vol" >/dev/null 2>&1 || true
  docker run --rm \
    -v "homelab_$vol:/data:ro" \
    -v "$VOL_TMP:/backup" \
    alpine:3.21 tar czf "/backup/$vol.tar.gz" -C /data .
done

{
  echo "homelab backup $STAMP"
  echo "created: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "images:"
  docker compose config --images | sed 's/^/  /'
} > manifest.txt

echo "Packing $ARCHIVE..."
tar czf "$ARCHIVE" docker-compose.yml Caddyfile .env manifest.txt \
  -C "$VOL_TMP" pgdata.tar.gz kuma-data.tar.gz caddy-data.tar.gz
rm -f manifest.txt

echo "Bringing the stack back up..."
docker compose up -d

echo "Backup complete: $ARCHIVE ($(du -h "$ARCHIVE" | cut -f1))"
echo "Test it before you need it: bash tools/restore.sh $ARCHIVE"
