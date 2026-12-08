"""Testes unitários do sistema de logs estruturados de auditoria (Issue #04)."""

from __future__ import annotations

import io
import json
from pathlib import Path

from server.core.audit import AuditLogger, DeliveryMode


def test_audit_logger_writes_valid_jsonl_and_console_summary(tmp_path: Path) -> None:
    log_file = tmp_path / "events.jsonl"
    console_buf = io.StringIO()
    logger = AuditLogger(
        log_path=log_file,
        console_stream=console_buf,
        enable_console=True,
        use_color=False,
    )

    logger.log_event(
        room_id="TRUC-04",
        seq=45,
        event_type="INTERCEPT_RESULT",
        actor="P2",
        delivery_mode=DeliveryMode.UNICAST,
        targets=["P2"],
        details={"window_id": "WIN-09", "elapsed_ms": 412, "exact_match": False},
    )
    logger.log_event(
        room_id="TRUC-04",
        seq=46,
        event_type="OPPONENT_SIGNAL_ALERT",
        actor="P1",
        delivery_mode="MULTICAST",
        targets=["P2", "P4"],
        details={"window_id": "WIN-10"},
    )
    logger.log_event(
        room_id="TRUC-04",
        seq=47,
        event_type="CHAT_BROADCAST",
        actor="P3",
        delivery_mode="BROADCAST",
        targets=["P1", "P2", "P3", "P4"],
        details={"length": 14},
    )

    lines = log_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 3

    parsed = [json.loads(line) for line in lines]
    assert [row["delivery_mode"] for row in parsed] == ["UNICAST", "MULTICAST", "BROADCAST"]
    assert [row["seq"] for row in parsed] == [45, 46, 47]
    for row in parsed:
        for field in ("timestamp", "room_id", "seq", "event_type", "actor", "delivery_mode", "targets", "details"):
            assert field in row

    console_out = console_buf.getvalue()
    assert "[TRUC-04] [seq=45] [UNICAST -> P2] INTERCEPT_RESULT" in console_out
    assert "[MULTICAST -> P2,P4] OPPONENT_SIGNAL_ALERT" in console_out
    assert "[BROADCAST -> P1,P2,P3,P4] CHAT_BROADCAST" in console_out
