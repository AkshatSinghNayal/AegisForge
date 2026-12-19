from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AEGIS_", env_file=".env", extra="ignore", hide_input_in_errors=True
    )
    profile: Literal["dev", "test", "prod"] = "dev"
    redis_url: SecretStr
    demo_mode: bool = False
    scanner_provider: Literal["none", "mock", "zap"] = "none"
    zap_dispatch_key: SecretStr = SecretStr("")
    zap_secret_key: SecretStr = SecretStr("")
    zap_artifact_key: SecretStr = SecretStr("")
    zap_artifact_root: str = "/var/lib/aegis/artifacts"
    zap_artifact_storage: Literal["local", "s3"] = "local"
    zap_artifact_bucket: str = ""
    zap_artifact_kms_key_id: str = ""
    zap_allowlist: list[str] = Field(default_factory=list)
    zap_egress_network: str = "bridge"
    zap_gateway_image: str = "aegisforge-scanner-worker:phase8"
    zap_cpus: float = Field(default=1.0, ge=0.5, le=4)
    zap_memory: str = Field(default="2g", pattern=r"^[1-4]g$")
    zap_poll_seconds: float = Field(default=2.0, ge=1, le=10)
    zap_redaction_patterns: list[str] = Field(default_factory=list)
    mock_stage_seconds: float = Field(default=1, ge=0, le=10)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    @model_validator(mode="after")
    def validate_runtime(self) -> "WorkerSettings":
        if not self.redis_url.get_secret_value().startswith(("redis://", "rediss://")):
            raise ValueError("Use a Redis connection URL")
        if self.scanner_provider == "mock" and not (
            self.demo_mode or self.profile == "test"
        ):
            raise ValueError("Mock scanner requires DEMO_MODE or test profile")
        if self.profile == "prod" and self.demo_mode:
            raise ValueError("Demo mode is disabled in production")
        if self.profile == "prod" and self.scanner_provider == "mock":
            raise ValueError("Mock scanner is disabled in production")
        if self.profile == "prod" and self.log_level == "DEBUG":
            raise ValueError("Debug logging is disabled in production")
        return self


class Settings(WorkerSettings):
    api_port: int = Field(default=8000, ge=1024, le=65535)
    edge_proxy_required: bool = False
    edge_proxy_secret: SecretStr = SecretStr("")
    edge_proxy_previous_secret: SecretStr = SecretStr("")

    @field_validator("edge_proxy_secret", "edge_proxy_previous_secret")
    @classmethod
    def valid_edge_secret(cls, value: SecretStr) -> SecretStr:
        if value.get_secret_value() and len(value.get_secret_value()) < 32:
            raise ValueError("Edge credential requires at least 32 characters")
        return value

    telemetry_enabled: bool = True
    telemetry_interval_seconds: float = Field(default=30, ge=10, le=300)
    shutdown_grace_seconds: float = Field(default=30, ge=1, le=60)
    provider_circuit_failures: int = Field(default=5, ge=2, le=20)
    provider_circuit_seconds: float = Field(default=30, ge=1, le=300)
    report_max_download_bytes: int = Field(default=67108864, ge=1048576, le=536870912)
    abuse_auth_limit: int = Field(default=10, ge=1, le=100000)
    abuse_general_limit: int = Field(default=50, ge=1, le=100000)
    abuse_block_ttl: int = Field(default=300, ge=1, le=3600)
    abuse_allowlist: list[str] = Field(default_factory=list)
    abuse_internal_cidrs: list[str] = Field(default_factory=list)
    abuse_internal_port: int = Field(default=8001, ge=1024, le=65535)
    abuse_internal_secret: SecretStr = SecretStr("")
    abuse_admin_organization_id: str = ""
    abuse_internal_bind_host: str = ""

    @field_validator("abuse_admin_organization_id")
    @classmethod
    def valid_operator_org(cls, value: str) -> str:
        from uuid import UUID

        return str(UUID(value)) if value else ""

    @field_validator("abuse_internal_secret")
    @classmethod
    def strong_abuse_secret(cls, value: SecretStr) -> SecretStr:
        if value.get_secret_value() and len(value.get_secret_value()) < 32:
            raise ValueError("Internal secret must have at least 32 characters")
        return value

    @field_validator("abuse_internal_port")
    @classmethod
    def separate_port(cls, value: int) -> int:
        if value == 8000:
            raise ValueError("Internal port must differ from public API port")
        return value

    trusted_proxy_cidrs: list[str] = Field(default_factory=list)

    @field_validator("trusted_proxy_cidrs", "abuse_allowlist", "abuse_internal_cidrs")
    @classmethod
    def valid_proxy_cidrs(cls, values: list[str]) -> list[str]:
        from ipaddress import ip_network

        return [str(ip_network(value, strict=False)) for value in values]

    reporting_enabled: bool = True
    report_storage: Literal["local", "s3"] = "local"
    report_root: str = "/var/lib/aegis/reports"
    report_bucket: str = ""
    report_kms_key_id: str = ""
    report_signing_key: SecretStr = SecretStr("")
    notification_encryption_key: SecretStr = SecretStr("")
    report_retention_days: int = Field(default=30, ge=1, le=365)
    report_url_seconds: int = Field(default=60, ge=10, le=300)
    api_key_rate_limit: int = Field(default=120, ge=1, le=10000)

    ai_provider: Literal["none", "mock", "gemini"] = "none"
    ai_model: str = Field(
        default="gemini-2.5-flash",
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9._-]+$",
    )
    gemini_api_key: SecretStr = SecretStr("")
    scan_coordinator_enabled: bool = True
    audit_source_ip_enabled: bool = False
    emergency_stop: bool = False
    active_scans_enabled: bool = True
    scan_concurrency: int = Field(default=3, ge=1, le=100)
    scan_daily_quota: int = Field(default=100, ge=1, le=10000)
    scan_stage_timeout_seconds: int = Field(default=30, ge=30, le=300)
    local_secret_key: SecretStr = SecretStr("")
    database_url: SecretStr
    app_origin: str = "http://localhost:5173"
    cookie_secure: bool = False
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: SecretStr = SecretStr("")
    smtp_sender: str = "noreply@localhost"
    smtp_starttls: bool = True
    access_seconds: int = Field(default=600, ge=60, le=900)
    refresh_days: int = Field(default=30, ge=1, le=30)
    reset_minutes: int = Field(default=30, ge=1, le=60)
    auth_rate_limit: int = Field(default=10, ge=1, le=100)
    dependency_timeout_seconds: float = Field(default=2.0, gt=0, le=10)

    @model_validator(mode="after")
    def validate_database(self) -> "Settings":
        if self.api_port == self.abuse_internal_port:
            raise ValueError("Public and internal ports must differ")
        if self.edge_proxy_required and not self.edge_proxy_secret.get_secret_value():
            raise ValueError("An authenticated edge credential is required")
        if not self.database_url.get_secret_value().startswith("postgresql+asyncpg://"):
            raise ValueError("Use the PostgreSQL asyncpg driver")
        if self.ai_provider == "mock" and (
            self.profile == "prod" or not (self.demo_mode or self.profile == "test")
        ):
            raise ValueError("Mock AI requires local demo or test profile")
        if self.ai_provider == "gemini" and not self.gemini_api_key.get_secret_value():
            raise ValueError("Gemini requires an API key")
        if (
            "preview" in self.ai_model.lower()
            or "experimental" in self.ai_model.lower()
        ):
            raise ValueError("Use a stable model ID")
        if self.profile == "prod" and self.smtp_host and not self.smtp_starttls:
            raise ValueError("Production SMTP requires verified STARTTLS")
        from urllib.parse import urlsplit

        origin = urlsplit(self.app_origin)
        if (
            origin.scheme not in {"http", "https"}
            or not origin.hostname
            or origin.port == 0
            or origin.path
            or origin.query
            or origin.fragment
            or origin.username is not None
            or origin.password is not None
            or any(c.isspace() or ord(c) < 32 for c in self.app_origin)
            or "\\" in self.app_origin
        ):
            raise ValueError("Use an HTTP origin without a path")
        if self.profile == "prod" and (
            not self.cookie_secure or origin.scheme != "https"
        ):
            raise ValueError(
                "Production authentication requires HTTPS and secure cookies"
            )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
