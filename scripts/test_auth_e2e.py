"""Run browser identity journeys against the shared aegisforge Compose project."""

import base64
import json
import os
import shlex
import subprocess
import sys
from urllib.parse import urlsplit

compose = shlex.split(os.environ.get("COMPOSE", "docker compose")) + [
    "-p",
    "aegisforge",
    "-f",
    "docker-compose.yml",
    "-f",
    "docker-compose.test.yml",
    "-f",
    "docker-compose.e2e.yml",
    "-f",
    "docker-compose.phase6-e2e.yml",
    "-f",
    "docker-compose.phase7-e2e.yml",
]
# Validate in memory before starting/stopping the shared stack; never print config.
rendered = json.loads(
    subprocess.run(
        compose + ["config", "--format", "json"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
)
key = rendered["services"]["api"]["environment"].get("AEGIS_LOCAL_SECRET_KEY", "")
try:
    valid_key = len(base64.b64decode(key, altchars=b"-_", validate=True)) == 32
except (ValueError, TypeError):
    valid_key = False
if not valid_key:
    raise SystemExit(
        "Configure a persistent 32-byte base64 AEGIS_LOCAL_SECRET_KEY in .env before E2E; the shared stack was not changed."
    )
# Refuse to replace any active application. Retained DB/cache are never used.
services = rendered["services"]
for name, path in (
    ("test-postgres", "/var/lib/postgresql/data"),
    ("test-redis", "/data"),
):
    service = services[name]
    if service.get("volumes") or path not in service.get("tmpfs", []):
        raise SystemExit(
            "E2E requires temporary database/cache mounts; stack unchanged."
        )
api = services["api"]
worker = services["worker"]
if (
    api.get("volumes")
    or not any(
        mount.split(":")[0] == "/var/lib/aegis/reports"
        for mount in api.get("tmpfs", [])
    )
    or api["environment"].get("AEGIS_PROFILE") != "test"
    or urlsplit(api["environment"]["AEGIS_DATABASE_URL"]).hostname != "test-postgres"
    or any(
        urlsplit(service["environment"]["AEGIS_REDIS_URL"]).hostname != "test-redis"
        for service in (api, worker)
    )
):
    raise SystemExit("E2E requires isolated test storage; stack unchanged.")
running = subprocess.run(
    compose + ["ps", "--services", "--status", "running"],
    check=True,
    capture_output=True,
    text=True,
).stdout.split()
if set(running) - {"postgres", "redis", "test-postgres", "test-redis"}:
    raise SystemExit("Stop the active application before E2E; stack unchanged.")
owned = ["api", "worker", "target-fixture", "test-postgres", "test-redis"]
started = False
try:
    subprocess.run(
        compose + ["up", "--build", "-d", "--wait", "api", "worker"], check=True
    )
    started = True
    subprocess.run(
        [
            "pnpm",
            "--filter",
            "@aegisforge/web",
            "test-e2e",
            "--project=auth",
            *sys.argv[1:],
        ],
        env={**os.environ, "AEGIS_E2E_AUTH": "1"},
        check=True,
    )
finally:
    # Remove only runner services, without -v or project-wide down/orphan cleanup.
    subprocess.run(compose + ["stop", *owned], check=True)
    try:
        if started:
            stopped = subprocess.run(
                compose
                + [
                    "ps",
                    "--all",
                    "--format",
                    "{{.Service}} {{.ExitCode}}",
                    "api",
                    "worker",
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.splitlines()
            exits = dict(line.split() for line in stopped if line.strip())
            if exits != {"api": "0", "worker": "0"}:
                raise SystemExit(
                    "E2E API/worker did not stop cleanly; verification failed."
                )
            print("E2E API and worker stopped cleanly (exit 0).", flush=True)
    finally:
        subprocess.run(compose + ["rm", "-f", *owned], check=True)
