"""Testes automatizados do Grupo 2 (Issues #05, #06, #07, #08 e #09)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import pytest

from server.core.audit import AuditLogger
from server.core.room import RoomPlayer, RoomStatus
from server.core.room_manager import RoomManager
from server.game.bot import BotManager
from server.network.connection_manager import ConnectionManager
from server.network.heartbeat import HeartbeatMonitor
from server.network.matchmaking import MatchmakingManager
from server.protocol.messages import Envelope, MessageType, TrucoAction


class FakeWebSocket:
    """Mock leve de WebSocket para validar Unicast, Multicast, Broadcast e falhas."""

    def __init__(self, *, fail_on_send: bool = False) -> None:
        self.accepted = False
        self.closed = False
        self.fail_on_send = fail_on_send
        self.sent_raw: list[str] = []

    async def accept(self) -> None:
        self.accepted = True

    async def send_text(self, data: str) -> None:
        if self.fail_on_send:
            raise RuntimeError("Socket TCP encerrado abruptamente")
        self.sent_raw.append(data)

    async def close(self, code: int = 1000) -> None:
        self.closed = True

    @property
    def sent_json(self) -> list[dict[str, Any]]:
        return [json.loads(raw) for raw in self.sent_raw]


def make_test_audit(tmp_path: Path) -> AuditLogger:
    return AuditLogger(log_path=tmp_path / "events.jsonl", enable_console=False)


@pytest.mark.asyncio
async def test_issue05_connection_manager_delivery_and_fault_isolation() -> None:
    cm = ConnectionManager()
    ws1, ws2, ws3 = FakeWebSocket(), FakeWebSocket(fail_on_send=True), FakeWebSocket()

    await cm.connect("P1", ws1)
    await cm.connect("P2", ws2)
    await cm.connect("P3", ws3)
    assert cm.active_count == 3

    msg = Envelope(type=MessageType.HAND_DEALT, room_id="TRUC-01", player_id="P1", seq=1)
    assert await cm.send_unicast("P1", msg) is True
    assert len(ws1.sent_json) == 1
    assert len(ws3.sent_json) == 0

    # P2 falha no envio, mas P1 e P3 recebem normalmente em broadcast e P2 é desconectado
    bcast = Envelope(type=MessageType.TABLE_UPDATE, room_id="TRUC-01", player_id="SERVER", seq=2)
    results = await cm.broadcast_room(["P1", "P2", "P3"], bcast)
    assert results == {"P1": True, "P2": False, "P3": True}
    assert cm.is_connected("P2") is False
    assert len(ws3.sent_json) == 1


@pytest.mark.asyncio
async def test_issue06_room_lock_serializes_20_concurrent_events(tmp_path: Path) -> None:
    cm = ConnectionManager()
    rm = RoomManager(connections=cm, audit=make_test_audit(tmp_path))
    players = [
        RoomPlayer("P1", "Victor", 0, 1),
        RoomPlayer("P2", "Ana", 1, 2),
        RoomPlayer("P3", "Gui", 2, 1),
        RoomPlayer("P4", "Bia", 3, 2),
    ]
    room = rm.create_room(players=players, room_id="TRUC-01")

    seqs: list[int] = []

    async def critical_work() -> int:
        await asyncio.sleep(0)
        seq = room.next_seq()
        seqs.append(seq)
        return seq

    returned = await asyncio.gather(*(room.process_locked(critical_work) for _ in range(20)))
    assert sorted(returned) == list(range(1, 21))
    assert len(set(seqs)) == 20

    # Tarefa em segundo plano é cancelada limpidamente ao remover a sala
    bg_task = room.register_task(asyncio.create_task(asyncio.sleep(60)))
    await rm.remove_room("TRUC-01")
    assert bg_task.cancelled() is True
    assert rm.get_room("TRUC-01") is None


@pytest.mark.asyncio
async def test_issue07_matchmaking_queue_named_room_and_ghost_cleanup(tmp_path: Path) -> None:
    cm = ConnectionManager()
    rm = RoomManager(connections=cm, audit=make_test_audit(tmp_path))
    mm = MatchmakingManager(room_manager=rm, connections=cm)

    sockets = {f"P{i}": FakeWebSocket() for i in range(1, 6)}
    for pid, ws in sockets.items():
        await cm.connect(pid, ws)

    # P5 entra na fila e desconecta antes de fechar 4 -> não vira fantasma
    assert await mm.join_queue(player_id="P5", nickname="Fantasma") is None
    assert mm.waiting_count() == 1
    assert await mm.leave_queue("P5") is True
    assert mm.waiting_count() == 0

    # 4 jogadores entram na sala nomeada TRUC-04
    for i in range(1, 4):
        room = await mm.join_queue(player_id=f"P{i}", nickname=f"Jog{i}", room_code="TRUC-04")
        assert room is None
        assert mm.waiting_count("TRUC-04") == i

    room = await mm.join_queue(player_id="P4", nickname="Jog4", room_code="TRUC-04")
    assert room is not None
    assert room.room_id == "TRUC-04"
    assert room.players["P1"].team == 1 and room.players["P3"].team == 1
    assert room.players["P2"].team == 2 and room.players["P4"].team == 2

    # Todos os 4 receberam ROOM_READY com seq=1
    for i in range(1, 5):
        ready_msgs = [m for m in sockets[f"P{i}"].sent_json if m["type"] == "ROOM_READY"]
        assert len(ready_msgs) == 1
        assert ready_msgs[0]["seq"] == 1


@pytest.mark.asyncio
async def test_issue08_heartbeat_pause_reconnect_and_wo_timeout(tmp_path: Path) -> None:
    cm = ConnectionManager()
    rm = RoomManager(connections=cm, audit=make_test_audit(tmp_path))
    mm = MatchmakingManager(room_manager=rm, connections=cm)

    sockets = {f"P{i}": FakeWebSocket() for i in range(1, 5)}
    for pid, ws in sockets.items():
        await cm.connect(pid, ws)
        await mm.join_queue(player_id=pid, nickname=f"Jog-{pid}", room_code="TRUC-HB")

    snapshots: list[tuple[str, str]] = []

    async def on_snapshot(room, player_id: str) -> None:
        snapshots.append((room.room_id, player_id))

    now = [100.0]
    hb = HeartbeatMonitor(
        room_manager=rm,
        connections=cm,
        ping_interval_seconds=5.0,
        pong_timeout_seconds=10.0,
        reconnect_timeout_seconds=0.15,
        on_reconnect_snapshot=on_snapshot,
        clock=lambda: now[0],
    )
    for pid in sockets:
        hb.register_activity(pid)

    # 1. Timeout de PONG de P3 -> sala pausa em PAUSED_RECONNECT
    now[0] += 12.0
    hb.record_pong("P1")
    hb.record_pong("P2")
    hb.record_pong("P4")
    timed_out = await hb.run_ping_cycle()
    assert timed_out == ["P3"]

    room = rm.get_room("TRUC-HB")
    assert room is not None
    assert room.status == RoomStatus.PAUSED_RECONNECT

    # 2. P3 reconecta antes do timeout -> sala retoma e snapshot é disparado
    await cm.connect("P3", FakeWebSocket())
    await hb.handle_reconnect("P3")
    assert room.status == RoomStatus.PLAYING
    assert snapshots == [("TRUC-HB", "P3")]

    # 3. P3 cai novamente e não volta -> timeout dispara W.O. para Dupla 2
    cm.disconnect("P3")
    await hb.handle_disconnect("P3")
    await asyncio.sleep(0.25)

    assert room.status == RoomStatus.FINISHED_WO
    assert room.winner_team == 2
    assert rm.get_room("TRUC-HB") is None


@pytest.mark.asyncio
async def test_issue09_bots_fill_room_and_play_under_lock(tmp_path: Path) -> None:
    cm = ConnectionManager()
    rm = RoomManager(connections=cm, audit=make_test_audit(tmp_path))
    bm = BotManager(min_delay=0.0, max_delay=0.01)
    mm = MatchmakingManager(room_manager=rm, connections=cm, bot_manager=bm)

    ws1 = FakeWebSocket()
    await cm.connect("P1", ws1)

    room = await mm.join_queue(
        player_id="P1",
        nickname="Victor",
        room_code="BOT-ROOM",
        fill_with_bots=True,
    )
    assert room is not None
    assert len(room.player_ids) == 4
    bots = [p for p in room.players.values() if p.is_bot]
    assert len(bots) == 3

    played: list[tuple[str, str]] = []
    truco_answers: list[tuple[str, TrucoAction]] = []

    async def play_cb(pid: str, card: str) -> None:
        assert room.lock.locked()
        played.append((pid, card))

    async def truco_cb(pid: str, action: TrucoAction) -> None:
        assert room.lock.locked()
        truco_answers.append((pid, action))

    bot_id = bots[0].player_id
    t1 = bm.schedule_turn(room=room, bot_id=bot_id, hand=["QC", "3H"], play_handler=play_cb)
    t2 = bm.schedule_truco_response(room=room, bot_id=bot_id, respond_handler=truco_cb)
    assert t1 is not None and t2 is not None
    await asyncio.gather(t1, t2)

    assert played == [(bot_id, "QC")]
    assert len(truco_answers) == 1
    assert truco_answers[0][1] in (TrucoAction.ACCEPT, TrucoAction.FOLD)
