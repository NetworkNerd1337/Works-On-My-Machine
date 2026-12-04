# Verification

How this series was verified, what could not be verified here,
and every bug found and fixed during the build.

## Pinned versions — verified live

Checked against the Docker Hub API and PyPI on 2026-12-04
(build day), before writing them in:

| Pin | Verified |
| --- | --- |
| caddy:2.11.9 | Docker Hub tag exists (pushed 2026-11-05) |
| postgres:18.7 | Docker Hub tag exists |
| louislam/uptime-kuma:2.5.13 | Docker Hub tag exists (released 2026-12-01) |
| alpine:3.21 | Docker Hub tag exists (used by backup/restore for volume tars) |
| python:3.13-slim | Docker Hub tag exists (app base image) |
| flask==3.1.3 | PyPI latest |
| psycopg[binary]==3.3.9 | PyPI latest |
| gunicorn==27.0.1 | PyPI latest |
| pytest==9.2.0, pyyaml==6.0.4 | PyPI (established CI pins) |
| actions/checkout v7.0.1, setup-python v7.1.0 | Established CI pins |

## Verified live (in this environment)

- **pytest: 15 passed** in a fresh venv (`$HOME/wm-venv`),
  run with `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`.
- **ShellCheck clean** (`--severity=warning`) on all 7 shell
  scripts — as verified at build time. CI's newer ShellCheck
  later caught SC2319 in verify.sh anyway; see bug 11.
- **All 3 YAML files parse**, including `.github/workflows/`
  explicitly (Python `**` globs skip hidden directories).
- **`docker compose config -q` validates** (local Compose CLI
  2.40.3; config rendering needs no daemon).
- **check-env.sh: 8/10 locally, with exactly the two expected
  failures** — no Docker daemon on this VM, and no `.env` file
  in the tree. Every other check passed. That is a real negative
  test: the script fails on the things that are actually wrong
  and passes on the things that are right.
- **verify.sh: 1/8 PASS on a dead stack, exit 1.** With no
  daemon, no containers, and no backup, only the
  config-validation check passes (it is a file check, and the
  file is valid). The other seven fail, including the
  "no unhealthy containers" check — see bug #1.
- **The notes app serves without a database** (pytest, Flask
  test client): `/` renders with the "No database configured"
  banner, `/health` answers 503, `POST /api/notes` answers 503.
  The entrypoint script — not the module — is what refuses to
  start without `DATABASE_URL` (Lab 01's whole point).
- **The Lab 05 version-parsing one-liner works** against sample
  JSON (`{"status": "ok", "version": "1.1.0"}` → `1.1.0`).
- **grep clean** for placeholders and attribution strings
  outside the test files' own forbidden-word lists.
- **No `__pycache__` / `*.pyc` / `.pytest_cache`** left in the
  tree.

## Could NOT be verified here

- **`docker compose up` never ran here** — there is no Docker
  daemon on this VM. CI carries all live drills: the stack
  coming up healthy, the Lab 01 container run, the volume
  backup/restore round-trips, the HTTPS proxy, the config-change
  recreate, and the capstone verify-fails/passes cycle.
- **The notes app against a real Postgres.** Only the no-DB
  behavior was tested locally. The create/list/delete
  round-trip through the proxy is covered by CI's Lab 02, 03,
  and 06 drills.
- **Caddyfile syntax.** No `caddy` binary exists here. Lab 03
  runs `caddy validate` inside the container, and CI's Lab 04
  drill reloads the HTTPS Caddyfile — a bad file fails the
  drill, not the learner's afternoon.
- **The Lab 04 root-CA install steps.** They are operating-
  system specific (macOS Keychain, Windows cert store, Linux
  update-ca-certificates) and run on the learner's machine.
- **Uptime Kuma's first-run behavior.** CI only asserts the
  proxy returns 200 for the kuma hostname; the first-run setup
  screen is a learner step, not a drill.

## Bugs found and fixed during the build

1. **verify.sh check 8 passed vacuously on a dead stack.**
   "No unhealthy or starting containers" was true when there
   were no containers at all — the verifier reported 2/8 PASS
   on a stack that did not exist. Fixed with a `TOTAL > 0`
   guard: a stack with zero containers is not a healthy stack.
   Found by running verify.sh with no daemon.
2. **verify.sh had 9 check invocations for 8 logical checks.**
   The note round-trip called `check` in both the if-branch and
   the else-branch, so the "exactly 8 checks" test failed.
   Fixed by computing a `ROUNDTRIP` flag and a single check call.
3. **The verify-check counter test was wrong.** It only matched
   `check "$?"` and missed `check 1`. Fixed the regex to count
   all `^check ` lines. (A test bug, not a repo bug — recorded
   because the test is part of the deliverable.)
4. **Caddyfile.https's own comment tripped the HTTPS test.**
   The header comment contained the literal string `http://`
   ("no http:// prefix"), failing the "HTTPS Caddyfile must not
   say http://" assertion. Reworded the comment.
5. **CONTRIBUTING.md contained the forbidden words it bans.**
   The "No placeholders" rule literally listed two of the
   forbidden strings — in both the root file and the wiki page —
   tripping the forbidden-strings test. Reworded to "unfinished
   markers" and "filler text".
6. **Lab 01's troubleshooting port tripped the port test.**
   The "pick another host port" example used
   `127.0.0.1:8001`, which the published-ports test did not
   allow outside the Compose file. Extended the Lab 01
   exception to 8000/8001.
7. **backup.sh aborted mid-run if run before the first `up`.**
   `docker run -v` fails for a missing volume, and `set -e`
   killed the script with the stack left down. Added a
   `docker volume create` guard so a missing volume backs up
   as empty instead of stranding the learner.
8. **ShellCheck SC2164 in five scripts.** Bare `cd` without
   `|| exit` in backup.sh, restore.sh, break-it.sh, fix-it.sh,
   and verify.sh. Fixed in all five.
9. **Lab 02 and Lab 04 used `127.0.0.1:PORT` literals for
   closed-port probes** (`http://127.0.0.1:8000/health`),
   tripping the published-ports test. Changed to
   `http://localhost:8000` — same meaning, no literal.
10. **The capstone test tripped on verify.sh's own comments.**
    The header comment named the break/fix scripts, failing the
    assertion that verify.sh does not reference them. Reworded
    the comment.
11. **ShellCheck SC2319 in verify.sh (found by CI, first run).**
    `check "$?"` after a `[ ... ]` test: `$?` there refers to a
    condition, not a command. Fixed by computing a `STATUS`
    variable (`STATUS=1; [ ... ] && STATUS=0`) and passing that
    to `check`. The first fix attempt (an if/else with two
    `check` calls) broke the "exactly 8 checks" test, which
    counts `^check ` lines — the STATUS form keeps one call.
    Local ShellCheck had passed the file; the runner's newer
    version flags it.
12. **Postgres 18+ refuses a volume at /var/lib/postgresql/data
    (found by CI, second run — a real stack bug).** The 18+
    image stores data in a major-version-specific directory
    under `/var/lib/postgresql`, and its entrypoint errors out
    when the old path is mounted ("there appears to be
    PostgreSQL data in /var/lib/postgresql/data (unused
    mount/volume)"). The container restarted in a loop and the
    `service_healthy` dependency never became healthy — the
    stack failed to come up half a second after starting. Fixed
    by mounting `pgdata` at `/var/lib/postgresql`, exactly as
    the image's own error message prescribes. Only the Compose
    file changed: every lab, script, and test references the
    volume by name, not by mount path. Why the SELECT series
    never hit this: its Postgres ran as an ephemeral CI service
    container with no volume mount at all.
13. **Backup/restore used the wrong volume names — hyphen instead
    of Compose's underscore (found by CI, Lab 03 drill).**
    Both scripts addressed the volumes as `homelab-$vol`
    (`homelab-pgdata`, `homelab-kuma-data`, `homelab-caddy-data`),
    but Compose names volumes `<project>_<volume>`:
    `homelab_pgdata`, `homelab_kuma-data`, `homelab_caddy-data`.
    The backup therefore tarred empty volumes it had just created
    (bug 7's `docker volume create` guard, meant for
    backup-before-first-up, masked the failure completely), and
    the restore put the empty tarballs back into volumes the
    stack never reads — while `down -v` had destroyed the real
    data. The Lab 03 drill caught it: the note survived `down`,
    was correctly gone after `down -v`, and was still gone after
    the restore. Fixed in backup.sh, restore.sh, verify.sh
    (which also inspected `homelab-pgdata`), the Lab 03 README,
    and three wiki pages; the Lab 06 drill's volume filter was
    widened from `name=homelab-` to `name=homelab` so it matches
    the real names. A regression test now asserts the underscore
    separator in both scripts and in verify.sh.
14. **Both Caddyfiles disabled the admin API, so `caddy reload`
    could not work (found by CI, Lab 04 drill).** Each file had
    a global `{ admin off }` block, which turns off the admin
    endpoint on localhost:2019 — the exact endpoint `caddy
    reload` posts the new config to. The drill failed with
    "dial tcp [::1]:2019: connect: connection refused". Fixed
    by removing `admin off` from both Caddyfiles. The admin API
    is loopback-only inside the container and is never published
    to the host, so leaving it on is the safe default — and the
    files now say so in a comment, because a learner copying a
    hardening tip would otherwise reintroduce the same break.
15. **The Lab 06 drill hid its own failure point — and the
    culprit was the POST, not the backup (found by CI, Lab 06
    drill, two runs).** The drill POSTed the note with `curl -ksS`
    — no `-f`, output discarded — so a failed POST exited 0 and
    the drill backed up a database that never had the note, then
    failed at the final grep with no evidence of where the note
    went. The backup (6.3 MB, real data) and the restore both
    completed, and the health poll passed, so the machinery was
    never the problem. Adding `-f` and printing the response
    exposed it in the next run: **the POST returned HTTP 502
    from Caddy, 6ms after a health check returned 200.** Cause:
    the previous drill ends with `docker kill` + restart, and
    the first request after it can catch Caddy with a dead pooled
    connection to the old container — Go retries a failed GET on
    a fresh connection but never retries a POST. The earlier
    run's failure is consistent with the same cause (its POST
    had no `-f`, so a 502 there was invisible). The retry did not
    fix it: the next run 502'd on all five attempts over 10s, and
    the container dump showed why the retry could not help — the
    notes container was gone from `docker compose ps` entirely,
    and Caddy's log showed the failure changing from `connection
    refused` on 172.18.0.4:8000 to `lookup notes on 127.0.0.11:53:
    server misbehaving`, i.e. the name stopped resolving. The
    same Caddy log exposed a second, older bug: **Lab 05's kill
    poll has no `-f`, so it breaks on a 502** — its two GETs
    during the poll both returned 502, yet the drill "passed"
    without the app ever serving a 200 after the kill. The Lab 04
    poll and the Lab 06 restore poll had the same latent flaw.
    Fixed: `-f` on all five health curls (Lab 04 poll + check,
    Lab 05 kill poll + check, Lab 06 restore poll); a readiness
    gate in Lab 06 that waits for a real 200 before the POST;
    and a failure dump that shows `docker ps -a` plus `docker
    inspect` (status, exit code, OOM flag, restart count) so the
    next run can tell a crashed container from a removed one from
    a DNS failure. Also fixed a cosmetic bug in the same drill:
    `tar tzf | grep -q` closes the pipe early, so tar died
    with "stdout: write error" in the log (harmless without
    pipefail, but noisy) — the `-q` is dropped so grep consumes
    the whole listing.
16. **Lab 05's kill poll passed on a 502 — and the app genuinely
    does not recover after `docker kill` in CI (found by CI, Lab 05
    drill).** The `-f` fix moved the failure upstream: Lab 05 now
    fails instead of passing on a 502, and its poll saw 60s of
    502s after the kill — the app never served a 200 again. In
    the previous run it did restart (gunicorn logged a clean
    start 4s after the kill) and then vanished within ~2s: gone
    from `docker compose ps`, and Caddy's log changed from
    `connection refused` on 172.18.0.4:8000 to `lookup notes on
    127.0.0.11:53: server misbehaving`. Ruled out: schema.sql is
    `CREATE TABLE IF NOT EXISTS` (idempotent), the entrypoint is
    a clean wait-for-db-then-gunicorn, and the version polls prove
    the app serves 200s fine after `up -d notes` recreations —
    so it is specific to the kill + same-container restart path.
    The container's post-kill state is still unknown (`docker
    compose ps` may hide stopped containers, and the earlier dump
    had no `inspect`), so Lab 05 now dumps `docker ps -a` plus
    `docker inspect` (status, exit code, OOM flag, restart count)
    and the notes/Postgres/Caddy logs when recovery fails. If the
    next run shows the container exited or OOM-killed, the fix
    belongs in the stack; if it shows the container running but
    unreachable, the fix belongs in Caddy/DNS.
17. **`docker kill` does not trigger the restart policy (found
    by CI, Lab 05 drill — the lab's own premise was wrong).**
    The drill killed the notes container and waited 60s: the app
    never served a 200 again. The failure dump showed why:
    `status=exited exit=137 oom=false restarts=0` — Docker
    treats an explicit kill as a deliberate stop, so the policy
    stays quiet and the container stays stopped. (An independent
    measured source agrees: `docker kill` under `unless-stopped`
    leaves `status=exited code=137 restarts=0`.) The earlier
    runs' "the app came back, then vanished" readings were the
    same phenomenon seen through a poll that accepted a 502 as
    "up" (bug 15's `-f` fix exposed it). The fix is to crash the
    process from *inside* the container —
    `docker exec homelab-notes sh -c 'kill -9 1'` (the `sh -c`
    form, because `kill` is a shell builtin and the slim image
    may not ship it as a binary) — which the daemon sees as an
    unexpected exit and restarts. Lab 05's README, checklist,
    troubleshooting, and wiki now teach the distinction, and the
    drill uses the in-container crash.
18. **verify.sh referenced an undefined `$MARK` — `set -u`
    killed the whole verifier at check 5 (found by CI, capstone
    drill — the first time the capstone ever ran).** Check 5 posts
    a note with body `$MARK` and greps the list for it, but no
    line in the script ever defined MARK — the builder's check
    collapse (bug 2) introduced the variable without a
    definition. With `set -u`, the first reference is fatal:
    `labs/capstone/verify.sh: line 71: MARK: unbound variable`,
    the script exits 1 after checks 1–4 pass, and the drill's
    baseline poll never settles. The fix defines
    `MARK="verify-$(date +%s)"` at the top, so the round-trip
    proves a fresh note was created and read back, not an old
    one. (The drill's baseline poll masked the cause by repeating
    the same 4 PASSes + error 60 times — the error line was the
    diagnosis, not the repetition.)

## Known limitations (by design, not bugs)

- **The Lab 01 drill's direct port (8000) is the only
  non-Compose port in the docs.** It is real — `docker run -p`
  publishes it — and the port test allows it only in Lab 01.
- **backup.sh stops the stack.** A live Postgres volume copied
  mid-write is not a backup. The downtime is seconds; the
  consistency is the point. The script brings the stack back up.
- **restore.sh destroys the current stack on purpose.**
  Restoring into a half-alive stack is how you get two
  databases arguing about which one is real. The confirmation
  prompt (skipped with `RESTORE_FORCE=1` in CI) exists so a
  human does not wipe their stack by accident.
- **CI is the only live test of the stack.** Everything Docker
  in this repo — the drills, the backup/restore round-trips,
  the HTTPS reload — runs in the GitHub runner, not here.
