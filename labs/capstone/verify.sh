#!/bin/bash
# Works On My Machine — capstone verifier.
#
# Eight checks that the whole homelab is actually working. Exits 0
# only if every check passes. Used by the capstone (the break script
# must make it fail, the fix script must make it pass) and by Lab 06
# after a restore. Run it any time you want the truth about your stack.
#
# Usage: bash labs/capstone/verify.sh [project-dir]
# The proxy may be HTTP (Labs 00–03) or HTTPS (Lab 04 onward) —
# the probes try HTTPS first, then HTTP.
set -u

cd "${1:-.}" || exit 1

FAIL=0

# Unique marker for the round-trip note, so check 5 proves a fresh
# note was created and read back — not an old one left over from an
# earlier run. (It must be defined: the script runs with `set -u`,
# and an undefined MARK killed the whole verifier at check 5.)
MARK="verify-$(date +%s)"

check() {
  if [ "$1" = "0" ]; then
    echo "PASS: $2"
  else
    echo "FAIL: $2"
    FAIL=1
  fi
}

# Probe a hostname through Caddy. HTTPS first (Lab 04 onward),
# plain HTTP second (Labs 00–03). -k because the Lab 04 CA is
# local; --resolve because /etc/hosts is a learner step, not a
# requirement for the script.
probe() {
  local host="$1" path="$2" port
  for scheme in https http; do
    if [ "$scheme" = "https" ]; then
      port=443
    else
      port=80
    fi
    code=$(curl -ksS --max-time 5 -o /dev/null -w "%{http_code}" \
      --resolve "$host:$port:127.0.0.1" "$scheme://$host$path" 2>/dev/null) || continue
    case "$code" in
      200|302) return 0 ;;
    esac
  done
  return 1
}

# 1. The Compose file validates (catches a bad edit before anything runs).
docker compose config -q 2>/dev/null
check "$?" "docker compose config validates"

# 2. All four services are running.
RUNNING=$(docker compose ps --format '{{.State}}' 2>/dev/null | grep -c '^running$' || true)
STATUS=1
[ "$RUNNING" = "4" ] && STATUS=0
check "$STATUS" "all 4 services running (found $RUNNING)"

# 3. The notes app answers through the proxy.
probe notes.localhost /health
check "$?" "notes answers through the proxy"

# 4. Uptime Kuma answers through the proxy.
probe kuma.localhost /
check "$?" "uptime kuma answers through the proxy"

# 5. A note round-trips through the proxy (create it, read it back).
ROUNDTRIP=1
if probe notes.localhost /health; then
  for scheme in https http; do
    if [ "$scheme" = "https" ]; then port=443; else port=80; fi
    curl -ksS --max-time 5 --resolve "notes.localhost:$port:127.0.0.1" \
      -X POST "$scheme://notes.localhost/api/notes" \
      -H 'Content-Type: application/json' \
      -d "{\"body\": \"$MARK\"}" >/dev/null 2>&1 && break
  done
  NOTES=""
  for scheme in https http; do
    if [ "$scheme" = "https" ]; then port=443; else port=80; fi
    NOTES=$(curl -ksS --max-time 5 --resolve "notes.localhost:$port:127.0.0.1" \
      "$scheme://notes.localhost/api/notes" 2>/dev/null) && break
  done
  echo "$NOTES" | grep -q "$MARK" && ROUNDTRIP=0
fi
check "$ROUNDTRIP" "a note round-trips through the proxy"

# 6. A backup file exists (a homelab with no backup is a hope, not a plan).
ls backups/homelab-*.tar.gz >/dev/null 2>&1
check "$?" "a backup file exists in backups/"

# 7. The database volume exists.
docker volume inspect homelab_pgdata >/dev/null 2>&1
check "$?" "pgdata volume exists"

# 8. No container is unhealthy or stuck starting. The TOTAL
# guard matters: on a dead stack there are no containers at all,
# and "no unhealthy containers" would pass vacuously. A stack
# with zero containers is not a healthy stack.
TOTAL=$(docker compose ps --format '{{.State}}' 2>/dev/null | wc -l)
UNHEALTHY=$(docker compose ps --format '{{.Health}}' 2>/dev/null \
  | grep -ci 'unhealthy\|starting' || true)
[ "$TOTAL" -gt 0 ] && [ "$UNHEALTHY" = "0" ]
check "$?" "no unhealthy or starting containers"

exit "$FAIL"
