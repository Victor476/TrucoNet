"""Sistema de logs estruturados de auditoria distribuída (JSON Lines + Console).

Implementa a Issue #04 do caderno de especificações do TrucoNet:
- Gravação estruturada em formato JSON Lines (`logs/events.jsonl`) com `timestamp`,
  `room_id`, `seq`, `event_type`, `actor`, `delivery_mode`, `targets` e `details`;
- Exibição legível e padronizada no console destacando sala, sequência lógica (`seq`),
  modo de entrega (`UNICAST` / `MULTICAST` / `BROADCAST` / `NONE`) e detalhes críticos.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import json
import os
from pathlib import Path
from typing import Any, Optional, TextIO
import sys


class DeliveryMode(str, Enum):
    """Padrões de entrega de mensagens na rede distribuída."""

    UNICAST = "UNICAST"
    MULTICAST = "MULTICAST"
    BROADCAST = "BROADCAST"
    NONE = "NONE"


_ANSI_BY_MODE: dict[DeliveryMode, str] = {
    DeliveryMode.UNICAST: "\033[36m",    # Ciano
    DeliveryMode.MULTICAST: "\033[33m",  # Amarelo
    DeliveryMode.BROADCAST: "\033[32m",  # Verde
    DeliveryMode.NONE: "\033[90m",       # Cinza
}
_ANSI_RESET = "\033[0m"


class AuditLogger:
    """Registra eventos distribuídos do TrucoNet em JSONL e console."""

    def __init__(
        self,
        log_path: Optional[str | Path] = None,
        *,
        console_stream: Optional[TextIO] = None,
        enable_console: bool = True,
        use_color: bool = True,
    ) -> None:
        resolved = log_path or os.getenv("LOG_PATH", "logs/events.jsonl")
        self.log_path = Path(resolved)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._console = console_stream if console_stream is not None else sys.stdout
        self._enable_console = enable_console
        self._use_color = use_color

    def log_event(
        self,
        *,
        room_id: str,
        seq: int,
        event_type: str,
        actor: str,
        delivery_mode: str | DeliveryMode,
        targets: list[str],
        details: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any]:
        """Grava um evento estruturado no arquivo JSONL e imprime resumo no console."""
        mode = (
            delivery_mode
            if isinstance(delivery_mode, DeliveryMode)
            else DeliveryMode(delivery_mode)
        )
        now = datetime.now(timezone.utc)
        record: dict[str, Any] = {
            "timestamp": now.isoformat().replace("+00:00", "Z"),
            "room_id": room_id,
            "seq": seq,
            "event_type": event_type,
            "actor": actor,
            "delivery_mode": mode.value,
            "targets": list(targets),
            "details": details or {},
        }

        with self.log_path.open("a", encoding="utf-8") as fp:
            fp.write(json.dumps(record, ensure_ascii=False) + "\n")
            fp.flush()

        if self._enable_console:
            self._write_console(now, record, mode)

        return record

    def _write_console(
        self,
        now: datetime,
        record: dict[str, Any],
        mode: DeliveryMode,
    ) -> None:
        time_str = now.strftime("%H:%M:%S.%f")[:-3]
        targets_str = ",".join(record["targets"]) if record["targets"] else "-"
        details_str = " ".join(f"{k}={v}" for k, v in record["details"].items())
        mode_label = f"{mode.value} -> {targets_str}"
        if self._use_color:
            color = _ANSI_BY_MODE.get(mode, "")
            mode_label = f"{color}{mode_label}{_ANSI_RESET}"

        line = (
            f"[{time_str}] [{record['room_id']}] [seq={record['seq']}] "
            f"[{mode_label}] {record['event_type']}"
        )
        if details_str:
            line = f"{line} | {details_str}"
        print(line, file=self._console, flush=True)


# Instância padrão compartilhada pelos módulos do servidor
audit_logger = AuditLogger()
