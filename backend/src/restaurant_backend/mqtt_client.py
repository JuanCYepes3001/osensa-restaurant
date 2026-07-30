from __future__ import annotations

import asyncio
import json
import logging
import random
from contextlib import suppress
from typing import Any, Coroutine

import aiomqtt

from .config import Settings
from .state import TableStore
from .topics import CONFIG_TOPIC, ORDER_TOPIC_FILTER, table_state_topic

logger = logging.getLogger("restaurant_backend")


class OrderProcessor:
    """Bridges the MQTT broker and the in-memory table state.

    Owns exactly one MQTT connection. Every order is processed as an
    independent asyncio task, so tables progress through
    AVAILABLE -> ORDER_TAKEN -> ORDER_COMPLETE -> AVAILABLE concurrently and
    independently of each other.
    """

    def __init__(self, settings: Settings, store: TableStore) -> None:
        self._settings = settings
        self._store = store
        self._client: aiomqtt.Client | None = None
        self._tasks: set[asyncio.Task[None]] = set()

    async def run(self) -> None:
        reconnect_delay = 2.0
        while True:
            try:
                async with aiomqtt.Client(
                    hostname=self._settings.mqtt_host,
                    port=self._settings.mqtt_port,
                    transport=self._settings.mqtt_transport,
                    websocket_path=self._settings.mqtt_websocket_path,
                    tls_params=aiomqtt.TLSParameters() if self._settings.mqtt_tls else None,
                    identifier="restaurant-backend",
                ) as client:
                    self._client = client
                    reconnect_delay = 2.0
                    logger.info(
                        "Connected to MQTT broker at %s:%s (%s)",
                        self._settings.mqtt_host,
                        self._settings.mqtt_port,
                        self._settings.mqtt_transport,
                    )
                    await self._publish_config()
                    await self._publish_all_states()
                    await client.subscribe(ORDER_TOPIC_FILTER, qos=1)
                    async for message in client.messages:
                        await self._handle_order_message(message)
            except aiomqtt.MqttError as exc:
                logger.warning("MQTT connection lost (%s); retrying in %.0fs", exc, reconnect_delay)
                await asyncio.sleep(reconnect_delay)
                reconnect_delay = min(reconnect_delay * 2, 30.0)

    async def aclose(self) -> None:
        for task in list(self._tasks):
            task.cancel()
        for task in list(self._tasks):
            with suppress(asyncio.CancelledError):
                await task

    async def _publish_config(self) -> None:
        assert self._client is not None
        payload = json.dumps({"totalTables": self._settings.table_count, "tableIds": self._store.table_ids})
        await self._client.publish(CONFIG_TOPIC, payload, qos=1, retain=True)

    async def _publish_all_states(self) -> None:
        for table in self._store.all_tables():
            await self._publish_state(table.table_id)

    async def _publish_state(self, table_id: int) -> None:
        assert self._client is not None
        table = self._store.get(table_id)
        if table is None:
            return
        payload = json.dumps(table.to_payload())
        await self._client.publish(table_state_topic(table_id), payload, qos=1, retain=True)

    async def _handle_order_message(self, message: aiomqtt.Message) -> None:
        try:
            table_id = int(str(message.topic).split("/")[2])
        except (IndexError, ValueError):
            logger.warning("Ignoring order on malformed topic %s", message.topic)
            return

        try:
            data = json.loads(message.payload)
            food = str(data["food"]).strip()
        except (json.JSONDecodeError, KeyError, TypeError, UnicodeDecodeError) as exc:
            logger.warning("Ignoring malformed order payload on table %s: %s", table_id, exc)
            return

        if not food:
            logger.warning("Ignoring empty order for table %s", table_id)
            return
        food = food[:120]

        eta = random.uniform(self._settings.min_prep_seconds, self._settings.max_prep_seconds)
        table = self._store.try_take_order(table_id, food, eta)
        if table is None:
            logger.info("Dropped order for table %s (not available or unknown)", table_id)
            return

        logger.info("Table %s ordered %r, ready in %.1fs", table_id, food, eta)
        await self._publish_state(table_id)
        self._spawn(self._complete_after_delay(table_id, eta))

    async def _complete_after_delay(self, table_id: int, delay: float) -> None:
        await asyncio.sleep(delay)
        table = self._store.complete_order(table_id)
        if table is not None:
            logger.info("Table %s order complete", table_id)
            await self._publish_state(table_id)
            self._spawn(self._reset_after_delay(table_id, self._settings.complete_display_seconds))

    async def _reset_after_delay(self, table_id: int, delay: float) -> None:
        await asyncio.sleep(delay)
        table = self._store.reset_to_available(table_id)
        if table is not None:
            logger.info("Table %s reset to available", table_id)
            await self._publish_state(table_id)

    def _spawn(self, coro: Coroutine[Any, Any, None]) -> None:
        task = asyncio.create_task(coro)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
