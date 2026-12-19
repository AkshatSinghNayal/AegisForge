"""Approved exact-commit deployment. Never print provider logs or secret values."""

import json
import os
import re
import subprocess
import urllib.error
from pathlib import Path
from urllib.parse import urlsplit

from safe_http import open_https

WORKSPACE = "tea-d33bpqumcj7s73a8f4kg"


def command(args, timeout):
    # Providers can include environment values in error logs. Inspect those only
    # in the provider's access-controlled console; no CI log/artifact forwarding.
    environment = dict(os.environ)
    if Path(args[0]).name == "render":
        environment.pop("VERCEL_TOKEN", None)
    else:
        environment.pop("RENDER_API_KEY", None)
    result = subprocess.run(
        args, capture_output=True, timeout=timeout, check=False, env=environment
    )
    if result.returncode:
        raise RuntimeError("Provider command failed; inspect its private console")


def probe(origin, path):
    try:
        with open_https(origin + path, timeout=20) as response:
            return response.status, response.read(16384)
    except urllib.error.HTTPError as exc:
        return exc.code, b""


def main():
    sha = os.environ["RELEASE_SHA"]
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("Invalid release SHA")
    required = (
        "RENDER_API_KEY",
        "VERCEL_TOKEN",
        "VERCEL_PROJECT_ID",
        "RENDER_API_SERVICE_ID",
        "RENDER_WORKER_SERVICE_ID",
        "AEGIS_PUBLIC_ORIGIN",
    )
    if any(not os.environ.get(key) for key in required):
        raise ValueError("Protected deployment configuration missing")
    origin = os.environ["AEGIS_PUBLIC_ORIGIN"]
    parsed = urlsplit(origin)
    if (
        parsed.scheme != "https"
        or parsed.netloc != parsed.hostname
        or parsed.path
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("Expected the canonical HTTPS application origin")
    render = str(Path(os.environ["RUNNER_TEMP"]) / "deploy-tools/render")
    command(
        [
            render,
            "blueprints",
            "validate",
            "render.yaml",
            "--workspace",
            WORKSPACE,
            "--output",
            "json",
        ],
        120,
    )
    for name in ("RENDER_API_SERVICE_ID", "RENDER_WORKER_SERVICE_ID"):
        identifier = os.environ[name]
        if not re.fullmatch(r"srv-[a-z0-9]+", identifier):
            raise ValueError("Invalid service ID")
        command(
            [
                render,
                "deploys",
                "create",
                identifier,
                "--commit",
                sha,
                "--wait",
                "--confirm",
                "--output",
                "json",
            ],
            1200,
        )
    # No token argument: CLI consumes the protected VERCEL_TOKEN environment.
    command(
        ["vercel", "deploy", "--prod", "--yes", "--scope", "akshat-nayals-projects"],
        1200,
    )
    status, body = probe(origin, "/health/ready")
    if status != 200 or json.loads(body).get("status") != "ready":
        raise RuntimeError("Public readiness failed; execute the rollback runbook")
    for path in ("/metrics", "/internal/v1/abuse/block"):
        if probe(origin, path)[0] != 404:
            raise RuntimeError("Private route exposed; execute the rollback runbook")
    print("Release commands and public health/private-route probes completed.")
    print(
        "Complete the authenticated cloud acceptance and recovery drill before sign-off."
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - provider errors may include credentials
        print(
            "Release incomplete. Inspect private provider consoles and follow the rollback runbook. Details withheld."
        )
        raise SystemExit(1) from None
