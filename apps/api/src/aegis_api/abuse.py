"""Atomic, temporary IP blocks and an append-only Redis audit stream."""

import hashlib
import json
from pathlib import Path
from typing import Any
from uuid import uuid4

from redis.asyncio import Redis

from aegis_api.client_ip import address, contains
from aegis_api.settings import Settings

SCRIPT = Path(__file__).with_suffix(".lua").read_text()


class AbuseStore:
    def __init__(self, redis: Redis, config: Settings, prefix: str = ""):
        self.redis, self.config, self.prefix = redis, config, prefix

    def allowed(self, ip: str) -> bool:
        try:
            return contains(address(ip), self.config.abuse_allowlist)
        except ValueError:
            return False

    async def execute(
        self,
        mode: str,
        ip: str = "",
        actor: str = "",
        reason: str = "",
        ttl: int = 0,
        limit: int = 0,
    ) -> Any:
        keys = [
            "blocked_ips",
            "abuse:expiries",
            "abuse:audit",
            "abuse:blocks_total",
            "abuse:metadata",
            "abuse:window:" + hashlib.sha256(ip.encode()).hexdigest(),
            "abuse:auth-window:" + hashlib.sha256(ip.encode()).hexdigest(),
        ]
        return await self.redis.eval(
            SCRIPT,
            len(keys),
            *[self.prefix + key for key in keys],
            mode,
            ip,
            actor,
            reason,
            ttl,
            limit,
            uuid4().hex,
        )

    async def check(self, ip: str, auth: bool) -> int:
        if self.allowed(ip):
            return 0
        return int(
            await self.execute(
                "check",
                ip,
                "system:rate-limit",
                "auth_burst" if auth else "general_burst",
                self.config.abuse_block_ttl,
                self.config.abuse_auth_limit
                if auth
                else self.config.abuse_general_limit,
            )
        )

    async def block(self, ip: str, reason: str, ttl: int) -> int:
        if self.allowed(ip):
            raise ValueError("allowlisted_ip")
        return int(await self.execute("block", ip, "system:grafana-alert", reason, ttl))

    async def unblock(self, ip: str, actor: str) -> bool:
        return bool(await self.execute("unblock", ip, actor, "admin_unblock"))

    async def blocks(self) -> list[dict[str, Any]]:
        rows = await self.execute("list")
        result = []
        for ip, metadata, ttl in rows:
            value = ip.decode() if isinstance(ip, bytes) else ip
            if not self.allowed(value):
                result.append(
                    {"ip": value, **json.loads(metadata), "retry_after": int(ttl)}
                )
        return result
