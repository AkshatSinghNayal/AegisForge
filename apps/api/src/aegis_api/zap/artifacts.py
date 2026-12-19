"""Write-once local object storage: encrypted originals, conservative derivatives."""

import base64
import binascii
import hashlib
import json
import os
import re
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import quote, quote_plus
from uuid import UUID, uuid4

from cryptography.fernet import Fernet

from aegis_api.settings import WorkerSettings
from aegis_api.zap.contracts import ArtifactReceipt, Execution

if TYPE_CHECKING:
    from mypy_boto3_s3.type_defs import ObjectIdentifierTypeDef

SENSITIVE = re.compile(
    r"authorization|cookie|token|session|password|passwd|secret|api.?key|credential",
    re.I,
)


def redact(value: Any, secrets: list[str], patterns: list[str]) -> Any:
    """Drop bodies, headers and free-form evidence from ordinary derivatives.

    Full originals are retained encrypted. Unknown response fields are excluded
    rather than guessing which scanner strings contain sensitive application data.
    """
    safe = {
        "schema",
        "scanner_version",
        "alerts",
        "pluginId",
        "alert",
        "risk",
        "confidence",
        "cweid",
        "wascid",
        "method",
        "sourceid",
        "id",
        "count",
    }
    if isinstance(value, dict):
        return {k: redact(v, secrets, patterns) for k, v in value.items() if k in safe}
    if isinstance(value, list):
        return [redact(v, secrets, patterns) for v in value]
    if isinstance(value, str):
        components = set(secrets)
        for secret in secrets:
            scheme, separator, token = secret.partition(" ")
            if separator and scheme.lower() in {"bearer", "basic"}:
                components.add(token)
                if scheme.lower() == "basic":
                    try:
                        decoded = base64.b64decode(token, validate=True).decode()
                        components.add(decoded)
                        components.update(decoded.split(":", 1))
                    except (ValueError, UnicodeError, binascii.Error):
                        pass
        for secret in sorted(components, key=len, reverse=True):
            for variant in {secret, quote(secret, safe=""), quote_plus(secret)}:
                if variant:
                    value = value.replace(variant, "[REDACTED]")
        for pattern in patterns:
            value = re.sub(pattern, "[REDACTED]", value)
        if SENSITIVE.search(value):
            return "[REDACTED]"
        return value[:1024]
    return value


class LocalArtifactStore:
    def __init__(self, root: Path, key: str):
        self.root = root
        self.cipher = Fernet(key)

    def write(self, key: str, content: bytes) -> None:
        path = self.root / key
        # pathlib's parents=True applies mode only to the leaf, leaving tenant
        # parents at the process umask. Create and secure each owned directory.
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.root.chmod(0o700)
        parent = self.root
        for part in Path(key).parts[:-1]:
            parent /= part
            parent.mkdir(exist_ok=True, mode=0o700)
            parent.chmod(0o700)
        # O_EXCL provides object immutability even under duplicate task delivery.
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())

    def export(
        self,
        execution: Execution,
        raw: dict[str, Any],
        secrets: list[str],
        patterns: list[str],
    ) -> ArtifactReceipt:
        data = json.dumps(raw, ensure_ascii=True, separators=(",", ":")).encode()
        if len(data) > 268435456:
            raise ValueError("Artifact size limit")
        clean = json.dumps(redact(raw, secrets, patterns), sort_keys=True).encode()
        artifact_id = uuid4()
        prefix = f"{execution.organization_id}/{execution.scan_id}/{artifact_id}"
        from aegis_api.normalization import NORMALIZER, normalize

        receipt = ArtifactReceipt(
            id=artifact_id,
            organization_id=execution.organization_id,
            scan_id=execution.scan_id,
            restricted_object_key=f"{prefix}.fernet",
            redacted_object_key=f"{prefix}.json",
            content_hash=hashlib.sha256(data).hexdigest(),
            redacted_hash=hashlib.sha256(clean).hexdigest(),
            scanner_version=raw["scanner_version"],
            size_bytes=len(data),
        )
        self.write(receipt.restricted_object_key, self.cipher.encrypt(data))
        self.write(receipt.redacted_object_key, clean)
        # Originals are durable even if an add-on supplies an unsupported alert.
        # Such a scan stays partial and cannot make absence/resolution claims.
        try:
            observations = normalize(raw, secrets, patterns)
        except (ValueError, KeyError, TypeError):
            return receipt
        return receipt.model_copy(
            update={"normalizer": NORMALIZER, "observations": observations}
        )


class S3ArtifactStore(LocalArtifactStore):
    """Reuse the evidence/redaction contract; replace only immutable persistence."""

    def __init__(self, config: WorkerSettings):
        if not config.zap_artifact_bucket or not config.zap_artifact_kms_key_id:
            raise ValueError("Artifact bucket and KMS key required")
        self.config = config
        self.cipher = Fernet(config.zap_artifact_key.get_secret_value())

    def write(self, key: str, content: bytes) -> None:
        import boto3
        from botocore.config import Config

        from aegis_api.resilience import circuits

        validate_object_key(key)
        classification = "restricted" if key.endswith(".fernet") else "redacted"
        with circuits.guard("s3", "scanner-artifacts"):
            boto3.client(
                "s3",
                config=Config(
                    connect_timeout=5, read_timeout=10, retries={"max_attempts": 2}
                ),
            ).put_object(
                Bucket=self.config.zap_artifact_bucket,
                Key=key,
                Body=content,
                ContentType="application/octet-stream"
                if classification == "restricted"
                else "application/json",
                ServerSideEncryption="aws:kms",
                SSEKMSKeyId=self.config.zap_artifact_kms_key_id,
                IfNoneMatch="*",
                Tagging="classification=" + classification,
            )


def artifact_store(config: WorkerSettings) -> LocalArtifactStore:
    if config.zap_artifact_storage == "s3":
        return S3ArtifactStore(config)
    return LocalArtifactStore(
        Path(config.zap_artifact_root), config.zap_artifact_key.get_secret_value()
    )


def validate_object_key(key: str) -> None:
    parts = key.split("/")
    if len(parts) != 3:
        raise ValueError("Invalid artifact key")
    stem, separator, extension = parts[2].partition(".")
    if separator != "." or extension not in {"fernet", "json"}:
        raise ValueError("Invalid artifact classification")
    canonical = f"{UUID(parts[0])}/{UUID(parts[1])}/{UUID(stem)}.{extension}"
    if key != canonical:
        raise ValueError("Noncanonical artifact key")


def remove_s3_artifact(
    config: WorkerSettings, organization: str, scan: str, key: str
) -> None:
    """Purge all versions of one exact scoped key or fail without a purge receipt."""
    import boto3
    from botocore.config import Config

    validate_object_key(key)
    if key.split("/")[:2] != [organization, scan] or not config.zap_artifact_bucket:
        raise ValueError("Invalid artifact scope")
    client = boto3.client(
        "s3",
        config=Config(connect_timeout=5, read_timeout=10, retries={"max_attempts": 2}),
    )
    # Always restart listing after each bounded deletion. This covers retries and
    # avoids stale pagination markers after deleting their referenced versions.
    for _ in range(100):
        page = client.list_object_versions(
            Bucket=config.zap_artifact_bucket, Prefix=key, MaxKeys=1000
        )
        objects: list[ObjectIdentifierTypeDef] = [
            {"Key": item["Key"], "VersionId": item["VersionId"]}
            for item in [*page.get("Versions", []), *page.get("DeleteMarkers", [])]
            if item["Key"] == key
        ]
        if not objects:
            if page.get("IsTruncated"):
                raise RuntimeError("Artifact retention listing exceeded budget")
            return
        result = client.delete_objects(
            Bucket=config.zap_artifact_bucket,
            Delete={"Objects": objects, "Quiet": True},
        )
        if result.get("Errors"):
            raise RuntimeError("Artifact retention deletion incomplete")
    raise RuntimeError("Artifact retention deletion exceeded budget")
