"""Stop admission, allow current transactions to finish, then cancel/rollback."""

import asyncio
import logging


async def pause(stop: asyncio.Event | None, seconds: float) -> None:
    if stop is None:
        await asyncio.sleep(seconds)
        return
    try:
        await asyncio.wait_for(stop.wait(), seconds)
    except TimeoutError:
        pass


async def drain(
    tasks: list[asyncio.Task[None]], stop: asyncio.Event, seconds: float
) -> None:
    stop.set()
    if not tasks:
        return
    done, pending = await asyncio.wait(tasks, timeout=seconds)
    for task in pending:
        task.cancel()
    await asyncio.gather(*pending, return_exceptions=True)
    for task in done:
        if not task.cancelled() and task.exception() is not None:
            logging.getLogger("aegis.lifecycle").error(
                "", extra={"event": "background_task_failed"}
            )
    logging.getLogger("aegis.lifecycle").info(
        "", extra={"event": "shutdown_drained" if not pending else "shutdown_deadline"}
    )
