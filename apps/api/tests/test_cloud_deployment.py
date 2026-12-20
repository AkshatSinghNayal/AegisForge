"""Deployment boundary regressions; synthetic providers, no live cloud resources."""

from uuid import uuid4

import httpx
import pytest
from cryptography.fernet import Fernet

from aegis_api.client_ip import resolve_client_ip
from aegis_api.deploy import normalize_environment, scanner_secrets
from aegis_api.edge_proxy import EdgeProxy
from aegis_api.settings import Settings, WorkerSettings
from aegis_api.zap.artifacts import (
    S3ArtifactStore,
    remove_s3_artifact,
    validate_object_key,
)

EDGE = "edge-test-credential-" + "x" * 40


def configuration(**values):
    return Settings(
        _env_file=None,
        database_url="postgresql+asyncpg://test:test@localhost/test",
        redis_url="redis://localhost/0",
        **{"edge_proxy_required": True, "edge_proxy_secret": EDGE, **values},
    )


async def identity(scope, receive, send):
    from starlette.responses import JSONResponse

    await JSONResponse({"ip": resolve_client_ip(scope, [])})(scope, receive, send)


async def call(headers=None, path="/api/v1/me", config=None):
    transport = httpx.ASGITransport(
        app=EdgeProxy(identity, config or configuration()), client=("192.0.2.1", 123)
    )
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        return await c.get(path, headers=headers)


@pytest.mark.parametrize("secret", [None, "wrong", EDGE + "x"])
async def test_origin_rejects_missing_or_wrong_credential(secret):
    headers = {"x-vercel-forwarded-for": "198.51.100.1"}
    if secret is not None:
        headers["x-aegis-edge-secret"] = secret
    response = await call(headers)
    assert response.status_code == 404
    assert response.headers["cache-control"] == "no-store"
    assert EDGE not in response.text


async def test_authenticated_edge_identity_ignores_forged_xff():
    response = await call(
        {
            "x-aegis-edge-secret": EDGE,
            "x-vercel-forwarded-for": "2001:db8::1",
            "x-forwarded-for": "203.0.113.9",
        }
    )
    assert response.json() == {"ip": "2001:db8::1"}


@pytest.mark.parametrize("ip", ["", "bad", "192.0.2.2, 192.0.2.3", "fe80::1%eth0"])
async def test_authenticated_edge_rejects_invalid_identity(ip):
    response = await call({"x-aegis-edge-secret": EDGE, "x-vercel-forwarded-for": ip})
    assert response.status_code == 400


async def test_duplicate_edge_credential_or_identity_rejected():
    response = await call(
        [("x-aegis-edge-secret", EDGE)] * 2 + [("x-vercel-forwarded-for", "192.0.2.2")]
    )
    assert response.status_code == 404
    response = await call(
        [("x-aegis-edge-secret", EDGE)] + [("x-vercel-forwarded-for", "192.0.2.2")] * 2
    )
    assert response.status_code == 400


async def test_previous_credential_rotation_and_safe_health_probe():
    config = configuration(edge_proxy_previous_secret="previous-" + "x" * 40)
    response = await call(
        {
            "x-aegis-edge-secret": "previous-" + "x" * 40,
            "x-vercel-forwarded-for": "198.51.100.1",
        },
        config=config,
    )
    assert response.status_code == 200
    assert (await call(path="/health/ready")).status_code == 200


async def test_default_mode_never_trusts_vercel_header():
    response = await call(
        {"x-vercel-forwarded-for": "198.51.100.1"},
        config=configuration(edge_proxy_required=False),
    )
    assert response.json() == {"ip": "192.0.2.1"}


def test_render_url_conversion_preserves_escaped_password_and_requires_tls():
    env = {
        "DATABASE_URL": "postgresql://user:p%40ss@private-host/db",
        "REDIS_URL": "redis://private-broker/0",
        "PORT": "10000",
        "AEGIS_PROFILE": "prod",
    }
    normalize_environment(env)
    assert env["AEGIS_DATABASE_URL"] == (
        "postgresql+asyncpg://user:p%40ss@private-host/db?ssl=require"
    )
    assert env["AEGIS_REDIS_URL"] == env["REDIS_URL"]
    assert env["AEGIS_API_PORT"] == "10000"


@pytest.mark.parametrize("port", ["0", "80", "65536", "not-a-port"])
def test_invalid_cloud_port_rejected(port):
    with pytest.raises(ValueError):
        normalize_environment({"PORT": port})


def test_explicit_application_urls_are_not_replaced():
    env = {"AEGIS_DATABASE_URL": "explicit", "DATABASE_URL": "other"}
    normalize_environment(env)
    assert env["AEGIS_DATABASE_URL"] == "explicit"


class Objects:
    def __init__(self):
        self.writes = []
        self.deleted = []
        self.pages = []
        self.errors = []

    def put_object(self, **kwargs):
        self.writes.append(kwargs)

    def list_object_versions(self, **kwargs):
        return self.pages.pop(0)

    def delete_objects(self, **kwargs):
        self.deleted.append(kwargs)
        return {"Errors": self.errors}


def storage(monkeypatch):
    import boto3

    fake = Objects()
    monkeypatch.setattr(boto3, "client", lambda *a, **kw: fake)
    config = WorkerSettings(
        _env_file=None,
        redis_url="redis://localhost/0",
        zap_artifact_key=Fernet.generate_key().decode(),
        zap_artifact_bucket="private-evidence",
        zap_artifact_kms_key_id="test-kms-arn",
    )
    key = f"{uuid4()}/{uuid4()}/{uuid4()}.fernet"
    return fake, config, key


def test_s3_artifacts_are_conditional_encrypted_classified_writes(monkeypatch):
    fake, config, key = storage(monkeypatch)
    S3ArtifactStore(config).write(key, b"encrypted-evidence")
    assert fake.writes[0]["IfNoneMatch"] == "*"
    assert fake.writes[0]["ServerSideEncryption"] == "aws:kms"
    assert fake.writes[0]["SSEKMSKeyId"] == "test-kms-arn"
    assert fake.writes[0]["Tagging"] == "classification=restricted"


@pytest.mark.parametrize("key", ["../bad", "/tmp/object", "a/b/c.json", "a/b/c.exe"])
def test_artifact_keys_are_canonical_and_scoped(key):
    with pytest.raises(ValueError):
        validate_object_key(key)


def test_retention_deletes_versions_and_markers_of_exact_key_only(monkeypatch):
    fake, config, key = storage(monkeypatch)
    fake.pages = [
        {
            "Versions": [
                {"Key": key, "VersionId": "one"},
                {"Key": key + "other", "VersionId": "neighbour"},
            ],
            "DeleteMarkers": [{"Key": key, "VersionId": "marker"}],
        },
        {},
    ]
    org, scan, _ = key.split("/")
    remove_s3_artifact(config, org, scan, key)
    assert fake.deleted[0]["Delete"]["Objects"] == [
        {"Key": key, "VersionId": "one"},
        {"Key": key, "VersionId": "marker"},
    ]


def test_retention_failure_never_reports_success(monkeypatch):
    fake, config, key = storage(monkeypatch)
    fake.pages = [{"Versions": [{"Key": key, "VersionId": "one"}]}]
    fake.errors = [{"Code": "AccessDenied"}]
    org, scan, _ = key.split("/")
    with pytest.raises(RuntimeError, match="incomplete"):
        remove_s3_artifact(config, org, scan, key)
    with pytest.raises(ValueError, match="scope"):
        remove_s3_artifact(config, str(uuid4()), scan, key)


def test_scanner_envelope_rejects_unexpected_keys(monkeypatch):
    import boto3

    class Secrets:
        def get_secret_value(self, **kwargs):
            return {"SecretString": '{"UNEXPECTED":"value"}'}

    monkeypatch.setattr(boto3, "client", lambda *a, **kw: Secrets())
    env = {"AEGIS_SCANNER_CONFIG_SECRET_ARN": "test-arn"}
    with pytest.raises(ValueError, match="envelope"):
        scanner_secrets(env)
    assert "UNEXPECTED" not in env


def test_s3_storage_failure_is_not_a_success_receipt(monkeypatch):
    fake, config, key = storage(monkeypatch)

    def unavailable(**kwargs):
        raise RuntimeError("storage unavailable")

    fake.put_object = unavailable
    with pytest.raises(RuntimeError, match="unavailable"):
        S3ArtifactStore(config).write(key, b"ciphertext")


def test_truncated_retention_listing_is_not_a_purge(monkeypatch):
    fake, config, key = storage(monkeypatch)
    fake.pages = [{"IsTruncated": True}]
    org, scan, _ = key.split("/")
    with pytest.raises(RuntimeError, match="listing exceeded"):
        remove_s3_artifact(config, org, scan, key)


def test_production_database_disallows_plaintext_platform_url():
    with pytest.raises(ValueError, match="TLS"):
        normalize_environment(
            {
                "DATABASE_URL": "postgresql://u:p@db/db?sslmode=disable",
                "AEGIS_PROFILE": "prod",
            }
        )


async def test_failed_migration_unlocks_and_disposes_engine(monkeypatch):
    from aegis_api import migrate

    events = []

    class Connection:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            events.append("connection-closed")

        async def scalar(self, *args):
            events.append("locked")
            return True

        async def execute(self, *args):
            events.append("unlocked")

    class Engine:
        def connect(self):
            return Connection()

        async def dispose(self):
            events.append("disposed")

    class Process:
        returncode = 1

        async def wait(self):
            return 1

    async def start(*args, **kwargs):
        events.append("child")
        assert kwargs["stderr"] == migrate.asyncio.subprocess.DEVNULL
        return Process()

    monkeypatch.setattr(migrate, "get_settings", configuration)
    monkeypatch.setattr(migrate, "create_async_engine", lambda *a, **k: Engine())
    monkeypatch.setattr(migrate.asyncio, "create_subprocess_exec", start)
    with pytest.raises(RuntimeError, match="Migration failed"):
        await migrate.upgrade()
    assert events == ["locked", "child", "unlocked", "connection-closed", "disposed"]


def release_module(monkeypatch, filename):
    import importlib.util
    from pathlib import Path

    folder = Path(__file__).resolve().parents[3] / "scripts/deployment"
    monkeypatch.syspath_prepend(str(folder))
    spec = importlib.util.spec_from_file_location("release_check", folder / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("conclusion", [None, "failure", "cancelled", "skipped"])
def test_release_refuses_nonpassing_workflow(monkeypatch, conclusion):
    module = release_module(monkeypatch, "check-release.py")
    sha = "a" * 40
    monkeypatch.setenv("RELEASE_SHA", sha)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("RELEASE_ENABLED", "true")

    def request(path):
        if path == "/git/ref/heads/main":
            return {"object": {"sha": sha}}
        return {
            "workflow_runs": [
                {"head_sha": sha, "run_number": 1, "conclusion": conclusion}
            ]
        }

    monkeypatch.setattr(module, "request", request)
    with pytest.raises(ValueError, match="has not passed"):
        module.main()


def test_release_requires_enabled_and_current_main(monkeypatch):
    module = release_module(monkeypatch, "check-release.py")
    monkeypatch.setenv("RELEASE_SHA", "a" * 40)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.delenv("RELEASE_ENABLED", raising=False)
    with pytest.raises(ValueError, match="disabled"):
        module.main()
    monkeypatch.setenv("RELEASE_ENABLED", "true")
    monkeypatch.setattr(module, "request", lambda p: {"object": {"sha": "b" * 40}})
    with pytest.raises(ValueError, match="current main"):
        module.main()


def test_deployment_http_never_forwards_auth_to_redirect(monkeypatch):
    import urllib.error
    import urllib.request

    module = release_module(monkeypatch, "safe_http.py")

    class Opener:
        def __init__(self, handler):
            self.handler = handler

        def open(self, request, **kwargs):
            return self.handler.redirect_request(
                request, None, 302, "redirect", {}, "https://attacker.invalid/"
            )

    monkeypatch.setattr(urllib.request, "build_opener", lambda handler: Opener(handler))
    with pytest.raises(urllib.error.HTTPError, match="Redirect refused"):
        module.open_https(
            "https://api.github.com/", headers={"Authorization": "test-only"}
        )
    with pytest.raises(ValueError, match="HTTPS"):
        module.open_https("file:///etc/passwd")
