"""Explicit authenticated Vercel origin mode; never enable implicitly."""

import hmac

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from aegis_api.client_ip import address
from aegis_api.settings import Settings


class EdgeProxy:
    def __init__(self, app: ASGIApp, config: Settings) -> None:
        self.app, self.config = app, config

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not self.config.edge_proxy_required:
            await self.app(scope, receive, send)
            return
        # Safe platform probes and the separately guarded internal listener only.
        if (
            scope["path"] in {"/health/live", "/health/ready"}
            or scope.get("server", ("", 0))[1] == self.config.abuse_internal_port
        ):
            await self.app(scope, receive, send)
            return
        headers = Headers(scope=scope)
        supplied = headers.getlist("x-aegis-edge-secret")
        matched = False
        if len(supplied) == 1:
            for secret in (
                self.config.edge_proxy_secret,
                self.config.edge_proxy_previous_secret,
            ):
                expected = secret.get_secret_value()
                if expected:
                    matched |= hmac.compare_digest(
                        supplied[0].encode(), expected.encode()
                    )
        if not matched:
            await JSONResponse(
                {"detail": "Not found"},
                status_code=404,
                headers={"Cache-Control": "no-store"},
            )(scope, receive, send)
            return
        # Vercel overwrites this header. Only trust it after authenticating the
        # origin rewrite, never on a directly reachable/unconfigured deployment.
        forwarded = headers.getlist("x-vercel-forwarded-for")
        try:
            if len(forwarded) != 1 or len(forwarded[0]) > 45:
                raise ValueError("Ambiguous edge identity")
            ip = str(address(forwarded[0]))
        except ValueError:
            await JSONResponse(
                {"detail": "Invalid edge identity"},
                status_code=400,
                headers={"Cache-Control": "no-store"},
            )(scope, receive, send)
            return
        scope.setdefault("state", {})["authenticated_edge_ip"] = ip
        await self.app(scope, receive, send)
