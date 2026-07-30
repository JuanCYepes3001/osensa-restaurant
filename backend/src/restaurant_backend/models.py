from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from time import time
from typing import Any


class TableStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    ORDER_TAKEN = "ORDER_TAKEN"
    ORDER_COMPLETE = "ORDER_COMPLETE"


@dataclass
class Table:
    table_id: int
    status: TableStatus = TableStatus.AVAILABLE
    food: str | None = None
    eta_seconds: float | None = None
    updated_at: float = field(default_factory=time)

    def to_payload(self) -> dict[str, Any]:
        return {
            "tableId": self.table_id,
            "status": self.status.value,
            "food": self.food,
            "etaSeconds": self.eta_seconds,
            "updatedAt": self.updated_at,
        }
