"""Cloud entry points. No shell interpolation, credential output or implicit DDL."""

import argparse
import json
import os
import re
import sys
from collections.abc import MutableMapping
from urllib.parse import parse_qs, urlsplit

from sqlalchemy.engine import make_url

from aegis_api.logging import configure_logging


def normalize_environment(env: MutableMapping[str, str]) -> None:
    if not env.get("AEGIS_DATABASE_URL") and env.get("DATABASE_URL"):
        url = make_url(env["DATABASE_URL"])
        if url.drivername not in {"postgres", "postgresql", "postgresql+asyncpg"}:
            raise ValueError("Unsupported database driver")
        query = dict(url.query)
        if env.get("AEGIS_PROFILE") == "prod":
            if query.get("sslmode", "require") not in {
                "require",
                "verify-ca",
                "verify-full",
            } or query.get("ssl", "require") not in {
                "require",
                "verify-ca",
                "verify-full",
            }:
                raise ValueError("Production database TLS is required")
            if "ssl" not in query:
                query.setdefault("sslmode", "require")
        if "sslmode" in query:
            query["ssl"] = query.pop("sslmode")
        env["AEGIS_DATABASE_URL"] = url.set(
            drivername="postgresql+asyncpg", query=query
        ).render_as_string(hide_password=False)
    if not env.get("AEGIS_REDIS_URL") and env.get("REDIS_URL"):
        env["AEGIS_REDIS_URL"] = env["REDIS_URL"]
    if env.get("PORT"):
        port = int(env["PORT"])
        if not 1024 <= port <= 65535:
            raise ValueError("Invalid runtime port")
        env["AEGIS_API_PORT"] = str(port)


def scanner_secrets(env: MutableMapping[str, str]) -> None:
    arn = env.get("AEGIS_SCANNER_CONFIG_SECRET_ARN")
    if not arn:
        return
    import boto3
    from botocore.config import Config

    value = boto3.client(
        "secretsmanager",
        config=Config(connect_timeout=5, read_timeout=5, retries={"max_attempts": 1}),
    ).get_secret_value(SecretId=arn)
    payload = json.loads(value["SecretString"])
    allowed = {
        "AEGIS_REDIS_URL",
        "AEGIS_ZAP_DISPATCH_KEY",
        "AEGIS_ZAP_SECRET_KEY",
        "AEGIS_ZAP_ARTIFACT_KEY",
    }
    if (
        not isinstance(payload, dict)
        or set(payload) != allowed
        or any(not isinstance(v, str) or not v for v in payload.values())
    ):
        raise ValueError("Invalid scanner secret envelope")
    if env.get("AEGIS_PROFILE") == "prod":
        from cryptography.fernet import Fernet

        broker = urlsplit(payload["AEGIS_REDIS_URL"])
        if broker.scheme != "rediss" or parse_qs(broker.query).get("ssl_cert_reqs") != [
            "required"
        ]:
            raise ValueError("Scanner broker requires verified TLS")
        for name in allowed - {"AEGIS_REDIS_URL"}:
            Fernet(payload[name])
    env.update(payload)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("api", "worker", "scanner", "migrate"))
    args = parser.parse_args()
    configure_logging("INFO")
    try:
        normalize_environment(os.environ)
        if args.role == "scanner":
            scanner_secrets(os.environ)
        if args.role in {"api", "migrate"}:
            from aegis_api.settings import Settings

            Settings()  # Validate before serving or touching the schema.
        else:
            from aegis_api.settings import WorkerSettings

            config = WorkerSettings()
            if args.role == "scanner" and config.profile == "prod":
                if (
                    config.zap_artifact_storage != "s3"
                    or not config.zap_artifact_bucket
                    or not config.zap_artifact_kms_key_id
                    or not re.fullmatch(
                        r".+@sha256:[a-f0-9]{64}", config.zap_gateway_image
                    )
                ):
                    raise ValueError(
                        "Private storage and pinned scanner image required"
                    )
    except Exception:
        print(
            "Deployment configuration unavailable or invalid; values withheld.",
            file=sys.stderr,
        )
        raise SystemExit(2) from None
    if args.role == "migrate":
        # Opt-in command, advisory lock serializes concurrent release migrations.
        from aegis_api.migrate import run

        run()
        return
    command = (
        [sys.executable, "-m", "aegis_api.serve"]
        if args.role == "api"
        else [
            "celery",
            "-A",
            "aegis_api.worker:app",
            "worker",
            "--loglevel=INFO",
            "--concurrency=1",
            "--queues=" + ("zap" if args.role == "scanner" else "celery"),
        ]
    )
    os.execvp(command[0], command)


if __name__ == "__main__":
    main()
