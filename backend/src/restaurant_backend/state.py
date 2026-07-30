from __future__ import annotations

from time import time

from .models import Table, TableStatus


class TableStore:
    """In-memory state for all restaurant tables.

    Single-writer: intended to be mutated only from the one asyncio event
    loop that runs the MQTT client, so no locking is needed.
    """

    def __init__(self, table_ids: list[int]) -> None:
        self._tables: dict[int, Table] = {tid: Table(table_id=tid) for tid in table_ids}

    @property
    def table_ids(self) -> list[int]:
        return list(self._tables)

    def get(self, table_id: int) -> Table | None:
        return self._tables.get(table_id)

    def all_tables(self) -> list[Table]:
        return list(self._tables.values())

    def try_take_order(self, table_id: int, food: str, eta_seconds: float) -> Table | None:
        """Mark a table ORDER_TAKEN if it is currently AVAILABLE.

        Returns the updated table, or None if the table is unknown or
        already has an order in flight (the incoming order is dropped).
        """
        table = self._tables.get(table_id)
        if table is None or table.status is not TableStatus.AVAILABLE:
            return None
        table.status = TableStatus.ORDER_TAKEN
        table.food = food
        table.eta_seconds = eta_seconds
        table.updated_at = time()
        return table

    def complete_order(self, table_id: int) -> Table | None:
        table = self._tables.get(table_id)
        if table is None or table.status is not TableStatus.ORDER_TAKEN:
            return None
        table.status = TableStatus.ORDER_COMPLETE
        table.updated_at = time()
        return table

    def reset_to_available(self, table_id: int) -> Table | None:
        table = self._tables.get(table_id)
        if table is None or table.status is not TableStatus.ORDER_COMPLETE:
            return None
        table.status = TableStatus.AVAILABLE
        table.food = None
        table.eta_seconds = None
        table.updated_at = time()
        return table
