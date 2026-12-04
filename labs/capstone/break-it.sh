#!/bin/bash
# Works On My Machine — capstone break-it.
#
# The story: your server died. The disk is gone, the laptop is a
# different machine, and all you have is the backup file in
# backups/. This script simulates that: it destroys the running
# stack AND the local config files, and moves the configs aside
# (to /tmp/capstone-broken — nothing is deleted that the backup
# cannot put back).
#
# After this, labs/capstone/verify.sh must FAIL. That is the point:
# the verifier has to be able to tell a dead homelab from a live one.
set -euo pipefail

cd "$(dirname "$0")/../.." || exit 1

if ! ls backups/homelab-*.tar.gz >/dev/null 2>&1; then
  echo "ERROR: no backup in backups/ — make one first:" >&2
  echo "  bash tools/backup.sh" >&2
  exit 1
fi

echo "The server died. Destroying the running stack..."
docker compose down -v

mkdir -p /tmp/capstone-broken
echo "Removing the local config files (the backup has the only copies)..."
mv docker-compose.yml Caddyfile .env /tmp/capstone-broken/

echo "Done. The homelab is gone. Prove it: bash labs/capstone/verify.sh"
echo "Then fix it: bash labs/capstone/fix-it.sh"
