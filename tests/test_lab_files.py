"""Structure checks for the lab tree: every lab has a README
with a Check-your-work list, every script has a shebang and
passes bash -n, every config parses, the Compose file names
the whole stack, the Caddyfiles route the right hostnames, the
notes app serves without a database, and the tree is clean of
placeholders and attribution."""
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LABS = sorted((ROOT / "labs").iterdir())
FORBIDDEN = ["TODO", "FIXME", "XXX", "lorem ipsum"]
# Assembled from parts so this file itself does not contain the
# literal strings it is checking for.
ATTRIBUTION = ["Built by " + "Muse", "Co-authored-by", "Muse"]


def _compose():
    return yaml.safe_load((ROOT / "docker-compose.yml").read_text())


def _published_ports():
    ports = set()
    for service in _compose()["services"].values():
        for mapping in service.get("ports", []):
            host = str(mapping).split(":")[1]
            ports.add(int(host))
    return ports


def test_every_lab_has_a_readme_with_check_your_work():
    for lab in LABS:
        readme = lab / "README.md"
        assert readme.is_file(), f"{lab.name} has no README.md"
        assert "Check your work" in readme.read_text(), (
            f"{lab.name}/README.md has no 'Check your work' section"
        )


def test_shell_scripts_have_shebangs_and_parse():
    scripts = [p for p in ROOT.rglob("*.sh") if ".git" not in p.parts]
    assert scripts, "no shell scripts found"
    for script in scripts:
        first = script.read_text().splitlines()[0]
        assert first.startswith("#!"), f"{script} has no shebang"
        result = subprocess.run(
            ["bash", "-n", str(script)], capture_output=True, text=True
        )
        assert result.returncode == 0, (
            f"bash -n failed for {script}: {result.stderr}"
        )


def test_python_compiles():
    files = [
        p
        for p in ROOT.rglob("*.py")
        if ".git" not in p.parts and "tests" not in p.parts
    ]
    assert files, "no Python files found"
    for path in files:
        # In-memory compile on purpose: `python -m py_compile`
        # writes a .pyc into the tree, and this repo must
        # stay free of __pycache__.
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


def test_notes_app_serves_without_a_database():
    # The app imports cleanly with no DATABASE_URL set: the
    # index renders with a banner and /health answers 503.
    # The entrypoint script — not the module — is what refuses
    # to start without a database (Lab 01's whole point).
    sys.path.insert(0, str(ROOT / "app"))
    import os

    os.environ.pop("DATABASE_URL", None)
    from app import create_app

    client = create_app().test_client()
    assert client.get("/").status_code == 200
    assert b"No database configured" in client.get("/").data
    resp = client.get("/health")
    assert resp.status_code == 503
    assert resp.get_json()["status"] == "degraded"
    resp = client.post("/api/notes", json={"body": "x"})
    assert resp.status_code == 503


def test_compose_file_names_the_whole_stack():
    compose = _compose()
    assert compose.get("name") == "homelab", (
        "compose project name must be homelab — the backup and "
        "restore scripts address volumes by that name"
    )
    services = compose["services"]
    for name in ("caddy", "notes", "postgres", "uptime-kuma"):
        assert name in services, f"compose is missing service {name}"
    assert "caddy:2.11.9" in services["caddy"]["image"]
    assert "postgres:18.7" in services["postgres"]["image"]
    assert "uptime-kuma:2.5.13" in services["uptime-kuma"]["image"]
    # Only the proxy publishes ports, and only on localhost.
    published = {
        name: service.get("ports", [])
        for name, service in services.items()
    }
    assert published["caddy"], "caddy publishes no ports"
    for name, mappings in published.items():
        for mapping in mappings:
            assert str(mapping).startswith("127.0.0.1:"), (
                f"published port is not localhost-only: {mapping}"
            )
    assert not published["notes"], "notes must not publish a port"
    assert not published["postgres"], "postgres must not publish a port"
    assert not published["uptime-kuma"], "kuma must not publish a port"
    # Restart policy and log rotation on every service.
    for name, service in services.items():
        assert service.get("restart") == "unless-stopped", (
            f"{name} has no unless-stopped restart policy"
        )
        logging = service.get("logging", {})
        assert logging.get("driver") == "json-file", (
            f"{name} has no json-file log driver"
        )
        options = logging.get("options", {})
        assert options.get("max-size") == "10m", (
            f"{name} has no 10m log max-size"
        )
        assert options.get("max-file") == "3", (
            f"{name} has no 3-file log rotation"
        )
    # The database is a named volume, the Caddyfile a bind mount.
    assert "pgdata" in compose["volumes"]
    assert "kuma-data" in compose["volumes"]
    assert "caddy-data" in compose["volumes"]
    caddy_volumes = services["caddy"]["volumes"]
    assert any(str(v).startswith("./Caddyfile:") for v in caddy_volumes), (
        "Caddyfile is not a bind mount"
    )
    # Postgres must be healthy before the app starts.
    assert services["notes"]["depends_on"]["postgres"]["condition"] == (
        "service_healthy"
    )
    assert "pg_isready" in str(services["postgres"]["healthcheck"]["test"])


def test_caddyfiles_route_both_hostnames():
    base = (ROOT / "Caddyfile").read_text()
    assert "notes.localhost" in base
    assert "kuma.localhost" in base
    assert "reverse_proxy notes:8000" in base
    assert "reverse_proxy uptime-kuma:3001" in base
    assert base.count("http://") == 2, (
        "base Caddyfile must be plain HTTP (Lab 04 swaps in HTTPS)"
    )
    https = (ROOT / "labs" / "04-reverse-proxy" / "Caddyfile.https").read_text()
    assert "notes.localhost" in https
    assert "kuma.localhost" in https
    assert "reverse_proxy notes:8000" in https
    assert "reverse_proxy uptime-kuma:3001" in https
    assert "http://" not in https, "HTTPS Caddyfile must not say http://"


def test_check_env_has_exactly_ten_checks():
    text = (ROOT / "tools" / "check-env.sh").read_text()
    calls = re.findall(r'^check "', text, re.MULTILINE)
    assert len(calls) == 10, f"check-env.sh has {len(calls)} checks, not 10"


def test_backup_and_restore_name_the_same_volumes():
    backup = (ROOT / "tools" / "backup.sh").read_text()
    restore = (ROOT / "tools" / "restore.sh").read_text()
    for vol in ("pgdata", "kuma-data", "caddy-data"):
        assert vol in backup, f"backup.sh never mentions {vol}"
        assert vol in restore, f"restore.sh never mentions {vol}"
    assert "alpine:3.21" in backup
    assert "alpine:3.21" in restore
    assert "docker compose down" in backup, (
        "backup.sh must stop the stack before copying volumes"
    )
    assert "docker compose up -d" in restore
    # Regression test for the CI Lab 03 failure: Compose names
    # volumes <project>_<volume> — underscore, not hyphen. The
    # scripts once used `homelab-$vol`, which silently backed up
    # (and restored) empty volumes the stack never reads, because
    # the volume-create guard creates whatever name it is given.
    for script in (backup, restore):
        assert "homelab_$vol" in script, (
            "volume names must use Compose's underscore separator"
        )
    for bad in ("homelab-pgdata", "homelab-kuma-data", "homelab-caddy-data"):
        assert bad not in backup, f"backup.sh uses wrong volume name {bad}"
        assert bad not in restore, f"restore.sh uses wrong volume name {bad}"
    verify = (ROOT / "labs" / "capstone" / "verify.sh").read_text()
    assert "homelab_pgdata" in verify
    assert "homelab-pgdata" not in verify


def test_capstone_verify_has_eight_checks():
    text = (ROOT / "labs" / "capstone" / "verify.sh").read_text()
    checks = re.findall(r"^check ", text, re.MULTILINE)
    assert len(checks) == 8, f"verify.sh has {len(checks)} checks, not 8"
    assert "break-it.sh" not in text
    break_it = (ROOT / "labs" / "capstone" / "break-it.sh").read_text()
    assert "docker compose down -v" in break_it
    assert "backups/homelab-" in break_it
    fix_it = (ROOT / "labs" / "capstone" / "fix-it.sh").read_text()
    assert "restore.sh" in fix_it


def test_ci_python_one_liners_have_no_embedded_newlines():
    # Regression test for the Blind Spot Lab 03 CI failure: a
    # multi-line `python3 -c '...'` inside a YAML block scalar
    # keeps the continuation lines' indentation, and Python -c
    # chokes on the leading whitespace (IndentationError:
    # unexpected indent). Every -c program in ci.yml must be a
    # single line. Heredocs (`python3 - <<'EOF'`) are the only
    # exception — they are stdin programs, not -c, so they are
    # not matched here.
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    for match in re.finditer(r"python3 -c '([^']*)'", text):
        program = match.group(1)
        assert "\n" not in program, (
            f"multi-line python3 -c program in ci.yml: {program[:80]!r}"
        )


def test_lab_docs_reference_only_published_ports():
    # Every 127.0.0.1:PORT in a lab README or wiki page must be
    # a port the compose file actually publishes — otherwise the
    # learner curls a port nothing listens on. The one exception
    # is Lab 01, which runs the app standalone on 8000 with
    # `docker run -p`, so that port is real there too.
    published = _published_ports()
    port_re = re.compile(r"127\.0\.0\.1:(\d+)")
    bad = []
    for path in list((ROOT / "labs").rglob("*.md")) + list(
        (ROOT / "docs" / "wiki").glob("*.md")
    ):
        for match in port_re.finditer(path.read_text()):
            port = int(match.group(1))
            if port in published:
                continue
            if port in (8000, 8001) and str(path).endswith(
                "labs/01-first-container/README.md"
            ):
                continue
            bad.append(f"{path.relative_to(ROOT)}: port {port}")
    assert not bad, f"references to unpublished ports: {bad}"


def test_no_placeholders_or_attribution():
    bad = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix in {".pyc"} or "tests" in path.parts:
            continue
        try:
            text = path.read_text()
        except UnicodeDecodeError:
            continue
        for needle in FORBIDDEN + ATTRIBUTION:
            if needle in text:
                bad.append(f"{path}: {needle}")
    assert not bad, f"forbidden strings found: {bad}"
