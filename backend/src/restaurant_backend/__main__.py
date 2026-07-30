from __future__ import annotations

import asyncio
import contextlib
import logging
import signal

from .config import Settings
from .mqtt_client import OrderProcessor
from .state import TableStore

logger = logging.getLogger("restaurant_backend")


def _configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


async def main() -> None:
    _configure_logging()
    settings = Settings.from_env()
    store = TableStore(table_ids=list(range(1, settings.table_count + 1)))
    processor = OrderProcessor(settings, store)

    loop = asyncio.get_running_loop()
    stop_event = asyncio.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        with contextlib.suppress(NotImplementedError):
            loop.add_signal_handler(sig, stop_event.set)

    run_task = asyncio.create_task(processor.run())
    stop_task = asyncio.create_task(stop_event.wait())
    try:
        await asyncio.wait({run_task, stop_task}, return_when=asyncio.FIRST_COMPLETED)
    finally:
        run_task.cancel()
        stop_task.cancel()
        for task in (run_task, stop_task):
            with contextlib.suppress(asyncio.CancelledError):
                await task
        await processor.aclose()
        logger.info("Shutdown complete")


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(main())
