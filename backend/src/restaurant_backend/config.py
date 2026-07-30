from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

MqttTransport = Literal["tcp", "websockets", "unix"]
_VALID_TRANSPORTS: tuple[MqttTransport, ...] = ("tcp", "websockets", "unix")


@dataclass(frozen=True)
class Settings:
    mqtt_host: str
    mqtt_port: int
    mqtt_transport: MqttTransport
    mqtt_websocket_path: str
    mqtt_tls: bool
    table_count: int
    min_prep_seconds: float
    max_prep_seconds: float
    complete_display_seconds: float

    @classmethod
    def from_env(cls) -> "Settings":
        transport = os.environ.get("MQTT_TRANSPORT", "websockets")
        if transport not in _VALID_TRANSPORTS:
            raise ValueError(f"Invalid MQTT_TRANSPORT: {transport!r}")
        return cls(
            mqtt_host=os.environ.get("MQTT_HOST", "localhost"),
            mqtt_port=int(os.environ.get("MQTT_PORT", "9001")),
            mqtt_transport=transport,
            mqtt_websocket_path=os.environ.get("MQTT_WS_PATH", "/mqtt"),
            mqtt_tls=os.environ.get("MQTT_TLS", "false").lower() == "true",
            table_count=int(os.environ.get("TABLE_COUNT", "6")),
            min_prep_seconds=float(os.environ.get("MIN_PREP_SECONDS", "8")),
            max_prep_seconds=float(os.environ.get("MAX_PREP_SECONDS", "20")),
            complete_display_seconds=float(os.environ.get("COMPLETE_DISPLAY_SECONDS", "5")),
        )
