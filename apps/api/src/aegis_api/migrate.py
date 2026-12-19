"""Explicit serialized release migration; never invoked by API/worker startup."""

import asyncio
import sys
import time

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from aegis_api.settings import get_settings

LOCK_ID = 7319041801


async def upgrade() -> None:
    engine = create_async_engine(
        get_settings().database_url.get_secret_value(),
        hide_parameters=True,
        connect_args={"timeout": 10, "command_timeout": 10},
    )
    try:
        async with engine.connect() as connection:
            until = time.monotonic() + 60
            while not await connection.scalar(
                text("SELECT pg_try_advisory_lock(:key)"), {"key": LOCK_ID}
            ):
                if time.monotonic() >= until:
                    raise TimeoutError("Migration lock unavailable")
                await asyncio.sleep(0.5)
            process = None
            try:
                process = await asyncio.create_subprocess_exec(
                    sys.executable,
                    "-m",
                    "alembic",
                    "upgrade",
                    "head",
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL,
                )
                async with asyncio.timeout(300):
                    code = await process.wait()
                if code:
                    raise RuntimeError("Migration failed")
            finally:
                if process and process.returncode is None:
                    process.kill()
                    await process.wait()
                await connection.execute(
                    text("SELECT pg_advisory_unlock(:key)"), {"key": LOCK_ID}
                )
    finally:
        await engine.dispose()


def run() -> None:
    try:
        asyncio.run(upgrade())
    except Exception:
        print(
            "Migration did not complete. Deployment must stop; "
            "credentials and SQL details withheld.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
    print("Migration completed successfully.")
