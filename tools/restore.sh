#!/bin/bash
# Works On My Machine — restore the homelab from a backup archive.
#
# This is the script Lab 06 and the capstone are built around. It
# restores the config files (docker-compose.yml, Caddyfile, .env)
# first, then destroys whatever state is currently here
# (docker compose down -v), recreates the named volumes from the
# archive, and brings the stack back up.
#
# A restore wipes the current stack on purpose — that is what a
# restore is. Set RESTORE_FORCE=1 to skip the confirmation prompt
# (CI does this).
#
# Usage: RESTORE_FORCE=1 bash tools/restore.sh backups/homelab-....tar.gz
set -euo pipefail

ARCHIVE="${1:?Usage: restore.sh <backups/homelab-YYYYMMDD-HHMMSS.tar.gz>}"
[ -f "$ARCHIVE" ] || { echo "ERROR: no such file: $ARCHIVE" >&2; exit 1; }

cd "$(dirname "$0")/.." || exit 1

if [ "${RESTORE_FORCE:-0}" != "1" ]; then
  echo "This will DESTROY the current stack (containers and volumes)"
  echo "and replace it with the contents of $ARCHIVE."
  read -r -p "Continue? [y/N] " answer
  case "$answer" in
    y|Y|yes|YES) ;;
    *) echo "Restore cancelled."; exit 1 ;;
  esac
fi

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

echo "Extracting $ARCHIVE..."
tar xzf "$ARCHIVE" -C "$WORK"

echo "Restoring config files..."
cp "$WORK/docker-compose.yml" "$WORK/Caddyfile" .
[ -f "$WORK/.env" ] && cp "$WORK/.env" .

echo "Removing current stack state..."
docker compose down -v || true

for vol in pgdata kuma-data caddy-data; do
  # Compose names volumes <project>_<volume> — underscore, not
  # hyphen (see backup.sh). A hyphen here restores into a volume
  # the stack never reads.
  echo "Restoring volume homelab_$vol..."
  docker volume create "homelab_$vol" >/dev/null || true
  docker run --rm -v "homelab_$vol:/data" alpine:3.21 \
    sh -c "find /data -mindepth 1 -delete"
  docker run --rm -v "homelab_$vol:/data" -v "$WORK:/backup" alpine:3.21 \
    tar xzf "/backup/$vol.tar.gz" -C /data
done

echo "Bringing the stack back up..."
docker compose up -d

echo "Restore complete. Prove it: bash labs/capstone/verify.sh"
