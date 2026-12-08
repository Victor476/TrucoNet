"""Monitoramento de falhas via Heartbeat (Ping/Pong), PAUSED_RECONNECT (30s) e W.O. (Issue #08).

Gerencia o ciclo completo de tolerância a falhas de sessão:
1. Envia ``PING`` periódico aos clientes humanos conectados;
2. Ao detectar ausência de ``PONG`` ou fechamento abrupto TCP, coloca a sala em
   ``PAUSED_RECONNECT``, faz broadcast de ``PLAYER_DISCONNECTED (timeout_seconds=30)``
   e agenda o temporizador de W.O.;
3. Se o jogador reconectar dentro do prazo com o mesmo ``player_id``, cancela o W.O.,
   retoma a sala e dispara o callback de reidratação privada (snapshot da mesa + mão);
4. Se o prazo expirar, declara vitória por W.O. à dupla adversária e encerra a sala.
"""

from __future__ import annotations

import asyncio
import os
import time
from typing import Any, Awaitable, Callable, Optional

from server.core.room import GameRoom, RoomStatus
from server.core.room_manager import RoomManager
from server.game.bot import BotManager
from server.network.connection_manager import ConnectionManager
from server.protocol.messages import Envelope, MessageType

ReconnectSnapshotCallback = Callable[[GameRoom, str], Awaitable[None]]


class HeartbeatMonitor:
    """Monitora saúde de conexões WebSocket e orquestra reconexão/W.O. por sala."""

    def __init__(
        self,
        *,
        room_manager: RoomManager,
        connections: ConnectionManager,
        bot_manager: Optional[BotManager] = None,
        ping_interval_seconds: float = 5.0,
        pong_timeout_seconds: float = 10.0,
        reconnect_timeout_seconds: Optional[float] = None,
        on_reconnect_snapshot: Optional[ReconnectSnapshotCallback] = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.room_manager = room_manager
        self.connections = connections
        self.bot_manager = bot_manager
        self.ping_interval_seconds = ping_interval_seconds
        self.pong_timeout_seconds = pong_timeout_seconds
        self.reconnect_timeout_seconds = (
            reconnect_timeout_seconds
            if reconnect_timeout_seconds is not None
            else float(os.getenv("RECONNECT_TIMEOUT_S", "30"))
        )
        self._on_reconnect_snapshot = on_reconnect_snapshot
        self._clock = clock

        self._last_pong: dict[str, float] = {}
        self._reconnect_timers: dict[tuple[str, str], asyncio.Task[Any]] = {}
        self._ping_task: Optional[asyncio.Task[Any]] = None

    def register_activity(self, player_id: str) -> None:
        """Registra atividade recente (conexão ou recebimento de PONG)."""
        self._last_pong[player_id] = self._clock()

    def record_pong(self, player_id: str) -> None:
        """Atualiza o timestamp do último PONG recebido do jogador."""
        self.register_activity(player_id)

    def start(self) -> None:
        """Inicia o loop periódico de envio de PINGs em segundo plano."""
        if self._ping_task is None or self._ping_task.done():
            self._ping_task = asyncio.create_task(self._ping_loop())

    async def stop(self) -> None:
        """Interrompe o loop de PINGs e cancela temporizadores de reconexão pendentes."""
        if self._ping_task is not None and not self._ping_task.done():
            self._ping_task.cancel()
            await asyncio.gather(self._ping_task, return_exceptions=True)
        self._ping_task = None

        timers = list(self._reconnect_timers.values())
        self._reconnect_timers.clear()
        for task in timers:
            if not task.done():
                task.cancel()
        if timers:
            await asyncio.gather(*timers, return_exceptions=True)

    async def _ping_loop(self) -> None:
        try:
            while True:
                await asyncio.sleep(self.ping_interval_seconds)
                await self.run_ping_cycle()
        except asyncio.CancelledError:
            return

    async def run_ping_cycle(self) -> list[str]:
        """Executa um ciclo único de PING e detecta clientes sem resposta de PONG.

        Retorna a lista de ``player_id`` detectados como inativos neste ciclo.
        """
        now = self._clock()
        timed_out: list[str] = []

        for player_id in self.connections.connected_players():
            last_seen = self._last_pong.get(player_id, now)
            if (now - last_seen) > self.pong_timeout_seconds:
                timed_out.append(player_id)
                self.connections.disconnect(player_id)
                await self.handle_disconnect(player_id)
                continue

            room = self.room_manager.get_room_for_player(player_id)
            ping_env = Envelope(
                type=MessageType.PING,
                room_id=room.room_id if room else None,
                player_id="SERVER",
                seq=room.current_seq if room else 0,
                payload={},
            )
            delivered = await self.connections.send_unicast(player_id, ping_env)
            if not delivered:
                timed_out.append(player_id)
                await self.handle_disconnect(player_id)

        return timed_out

    async def handle_disconnect(self, player_id: str) -> Optional[GameRoom]:
        """Pausa a sala do jogador desconectado por 30s e agenda resolução por W.O."""
        room = self.room_manager.get_room_for_player(player_id)
        if room is None or room.closed:
            return None

        async with room.lock:
            if room.status in (RoomStatus.FINISHED_WO, RoomStatus.MATCH_FINISHED):
                return room
            room.pause_for_reconnect(player_id)
            await room.broadcast(
                msg_type=MessageType.PLAYER_DISCONNECTED,
                payload={
                    "disconnected_player_id": player_id,
                    "room_status": room.status.value,
                    "timeout_seconds": int(round(self.reconnect_timeout_seconds)),
                },
            )

        key = (room.room_id, player_id)
        existing = self._reconnect_timers.get(key)
        if existing is None or existing.done():
            task = asyncio.create_task(self._wait_for_reconnect_timeout(room, player_id))
            self._reconnect_timers[key] = task
            room.register_task(task)
        return room

    async def handle_reconnect(self, player_id: str) -> Optional[GameRoom]:
        """Restaura o jogador na sala ativa, cancela o W.O. e reenvia snapshot privado."""
        self.register_activity(player_id)
        room = self.room_manager.get_room_for_player(player_id)
        if room is None or room.closed:
            return None

        key = (room.room_id, player_id)
        timer = self._reconnect_timers.pop(key, None)
        if timer is not None and not timer.done():
            timer.cancel()

        async with room.lock:
            if room.status in (RoomStatus.FINISHED_WO, RoomStatus.MATCH_FINISHED):
                return room
            resumed = room.mark_reconnected(player_id)
            await room.broadcast(
                msg_type=MessageType.PLAYER_DISCONNECTED,
                payload={
                    "disconnected_player_id": player_id,
                    "reconnected": True,
                    "room_status": room.status.value,
                    "resumed": resumed,
                    "timeout_seconds": 0,
                },
            )

        if self._on_reconnect_snapshot is not None:
            await self._on_reconnect_snapshot(room, player_id)
        return room

    async def _wait_for_reconnect_timeout(self, room: GameRoom, player_id: str) -> None:
        key = (room.room_id, player_id)
        try:
            await asyncio.sleep(self.reconnect_timeout_seconds)
            async with room.lock:
                if room.closed or player_id not in room.disconnected_players:
                    return
                disconnected_team = room.players[player_id].team
                winner_team = 2 if disconnected_team == 1 else 1
                room.status = RoomStatus.FINISHED_WO
                room.winner_team = winner_team
                await room.broadcast(
                    msg_type=MessageType.PLAYER_DISCONNECTED,
                    payload={
                        "disconnected_player_id": player_id,
                        "room_status": RoomStatus.FINISHED_WO.value,
                        "winner_team": winner_team,
                        "timeout_seconds": 0,
                        "reason": "WO_TIMEOUT",
                    },
                )
            if self.bot_manager is not None:
                self.bot_manager.clear_room(room.room_id)
            await self.room_manager.remove_room(room.room_id)
        except asyncio.CancelledError:
            return
        finally:
            self._reconnect_timers.pop(key, None)
