"""One API process, two listeners, one lifespan; no implicit proxy-header trust."""

import asyncio
import signal
import socket
from collections.abc import Iterator
from contextlib import contextmanager

import uvicorn

from aegis_api.main import create_app
from aegis_api.settings import get_settings


class Server(uvicorn.Server):
    @contextmanager
    def capture_signals(self) -> Iterator[None]:
        # The parent shuts both listeners down together.
        yield


async def run() -> None:
    settings = get_settings()
    app = create_app(settings)
    # Container HTTP port; Render/Compose control ingress.
    listeners = [("0.0.0.0", settings.api_port)]  # nosec B104
    if settings.abuse_internal_bind_host:
        internal_ip = socket.gethostbyname(settings.abuse_internal_bind_host)
        listeners.append((internal_ip, settings.abuse_internal_port))
    servers = [
        Server(
            uvicorn.Config(
                app,
                host=host,
                port=port,
                lifespan="off",
                proxy_headers=False,
                forwarded_allow_ips="",
                access_log=False,
                timeout_graceful_shutdown=int(settings.shutdown_grace_seconds),
            )
        )
        for host, port in listeners
    ]

    def shutdown() -> None:
        for server in servers:
            server.should_exit = True

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, shutdown)
    async with app.router.lifespan_context(app):
        tasks = [asyncio.create_task(server.serve()) for server in servers]
        try:
            await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        finally:
            shutdown()
            await asyncio.gather(*tasks)


if __name__ == "__main__":
    asyncio.run(run())
