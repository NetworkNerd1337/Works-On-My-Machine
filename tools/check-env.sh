#!/bin/bash
# Works On My Machine — environment check.
# Ten checks, each PASS or FAIL. Run it before Lab 00 and any time
# the stack misbehaves: it tells you which half of the problem is
# yours (Docker, ports, disk, config) before you start debugging.
set -u

PASS=0
FAIL=0

check() {
  local name="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "PASS: $name"
    PASS=$((PASS + 1))
  else
    echo "FAIL: $name"
    FAIL=$((FAIL + 1))
  fi
}

# 1. The docker CLI is installed.
check "docker CLI is installed" command -v docker

# 2. The Compose plugin is installed (docker compose, not docker-compose).
check "docker compose plugin is installed" docker compose version

# 3. The Docker daemon answers.
check "docker daemon is reachable" docker info

# 4. curl is installed (every lab uses it to probe services).
check "curl is installed" command -v curl

# 5. python3 is installed (backup/restore helpers and scripts use it).
check "python3 is installed" command -v python3

# 6. git is installed (you clone this repo with it).
check "git is installed" command -v git

# 7. Ports 80 and 443 are free on 127.0.0.1 — Caddy needs both.
check "ports 80 and 443 are free" python3 -c "
import socket
for port in (80, 443):
    s = socket.socket()
    try:
        s.bind(('127.0.0.1', port))
    except OSError:
        raise SystemExit(1)
    finally:
        s.close()
"

# 8. At least 2 GB free where the repo lives (images + volumes add up).
check "at least 2 GB disk free" python3 -c "
import os, sys
free = os.statvfs('.').f_bavail * os.statvfs('.').f_frsize
sys.exit(0 if free >= 2 * 1024 ** 3 else 1)
"

# 9. .env exists — copy it from .env.example first (Lab 00 step 1).
check ".env exists (cp .env.example .env if not)" test -f .env

# 10. The stack files are here.
check "docker-compose.yml and Caddyfile are present" test -f docker-compose.yml -a -f Caddyfile

echo
echo "$PASS/10 checks passed."
if [ "$FAIL" -gt 0 ]; then
  echo "$FAIL check(s) failed — fix them, then re-run this script."
  exit 1
fi
