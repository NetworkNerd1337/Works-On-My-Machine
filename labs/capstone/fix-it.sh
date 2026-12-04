#!/bin/bash
# Works On My Machine — capstone fix-it.
#
# The other half of the capstone: restore the homelab from the
# newest backup in backups/ and bring it back up. One command —
# that is the whole point of having a restore script you have
# already tested in Lab 06.
set -euo pipefail

cd "$(dirname "$0")/../.." || exit 1

LATEST="$(ls -t backups/homelab-*.tar.gz | head -1)"
echo "Restoring from $LATEST..."
RESTORE_FORCE=1 bash tools/restore.sh "$LATEST"

echo "Prove it: bash labs/capstone/verify.sh"
