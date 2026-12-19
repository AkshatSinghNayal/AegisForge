"""Global abuse operations require network isolation or explicit operator tenancy."""

import asyncio
import hmac
from collections.abc import AsyncIterator
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import PlainTextResponse
from pydantic import Field, field_validator
from redis.exceptions import RedisError

from aegis_api.abuse import AbuseStore
from aegis_api.auth import DB, Principal, csrf
from aegis_api.client_ip import address
from aegis_api.conventions import APIError, Schema
from aegis_api.db.enums import Role
from aegis_api.organizations import membership

router = APIRouter(tags=["abuse"])


class BlockRequest(Schema):
    ip: str = Field(max_length=45)
    reason: Literal["grafana_alert", "suspicious_traffic", "credential_attack"]
    ttl_seconds: int = Field(default=300, ge=1, le=3600)

    @field_validator("ip")
    @classmethod
    def valid_ip(cls, value: str) -> str:
        return str(address(value))


class UnblockRequest(Schema):
    ip: str = Field(max_length=45)

    @field_validator("ip")
    @classmethod
    def valid_ip(cls, value: str) -> str:
        return str(address(value))


async def internal_auth(request: Request) -> None:
    expected = request.app.state.config.abuse_internal_secret.get_secret_value()
    supplied = request.headers.get("x-abuse-secret", "")
    if not expected or not hmac.compare_digest(supplied.encode(), expected.encode()):
        raise APIError(401, "unauthorized", "Internal authentication required.")


async def store(request: Request) -> AsyncIterator[AbuseStore]:
    try:
        async with asyncio.timeout(1):
            yield AbuseStore(request.app.state.redis, request.app.state.config)
    except (RedisError, TimeoutError, OSError):
        request.app.state.abuse_metrics.redis_failure()
        raise APIError(
            503, "abuse_unavailable", "Abuse controls unavailable."
        ) from None


Store = Annotated[AbuseStore, Depends(store)]


@router.post(
    "/internal/v1/abuse/block",
    dependencies=[Depends(internal_auth)],
    include_in_schema=False,
)
async def block(body: BlockRequest, service: Store) -> dict[str, int]:
    try:
        ttl = await service.block(body.ip, body.reason, body.ttl_seconds)
    except ValueError:
        raise APIError(
            409, "allowlisted_ip", "Allowlisted addresses cannot be blocked."
        ) from None
    return {"retry_after": ttl}


async def operator(request: Request, actor: Principal, db: DB) -> str:
    configured = request.app.state.config.abuse_admin_organization_id
    if not configured:
        raise APIError(403, "forbidden", "Operator organization required.")
    member = await membership(UUID(configured), actor, db)
    if member.role not in (Role.OWNER, Role.ADMIN):
        raise APIError(403, "forbidden", "Organization owner or admin required.")
    return "user:" + str(actor[0].id)


Operator = Annotated[str, Depends(operator)]


@router.get("/api/v1/admin/abuse/blocks")
async def blocks(service: Store, actor: Operator) -> dict[str, Any]:
    # Operator scope is global and deliberately distinct from ordinary tenant admins.
    return {"items": await service.blocks(), "limit": 1000}


@router.post("/api/v1/admin/abuse/unblock", dependencies=[Depends(csrf)])
async def unblock(
    body: UnblockRequest, service: Store, actor: Operator
) -> dict[str, bool]:
    return {"unblocked": await service.unblock(body.ip, actor)}


@router.get("/metrics", response_class=PlainTextResponse, include_in_schema=False)
async def metrics(request: Request, service: Store) -> PlainTextResponse:
    counters = request.app.state.abuse_metrics
    try:
        async with asyncio.timeout(0.5):
            total, current = await service.execute("stats")
        counters.last_blocks_total = int(total)
        current = int(current)
    except (RedisError, TimeoutError, OSError):
        counters.redis_failure()
        current = "NaN"  # Unknown, never falsely report zero blocked addresses.
    return PlainTextResponse(
        counters.render(counters.last_blocks_total, current)
        + request.app.state.telemetry.render(),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )
