"""Representação de sala concorrente com asyncio.Lock dedicado e relógio lógico (Issue #06).

Cada instância de ``GameRoom`` mantém:
- Exclusão mútua própria (``asyncio.Lock``) sem bloquear outras salas ativas;
- Contador monotônico ``seq`` por sala;
- Registro de assentos (0..3) e duplas (Dupla 1: assentos 0 e 2 | Dupla 2: assentos 1 e 3);
- Controle de estado da sala (incluindo ``PAUSED_RECONNECT`` e ``FINISHED_WO``);
- Cancelamento limpo de tarefas assíncronas (timers de reconexão/interceptação/bots).
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Awaitable, Callable, Optional, TypeVar

from server.core.audit import AuditLogger, DeliveryMode, audit_logger as default_audit_logger
from server.network.connection_manager import ConnectionManager
from server.protocol.messages import Envelope, MessageType
from server.protocol.payloads import PlayerInfo

T = TypeVar("T")


class RoomStatus(str, Enum):
    """Estados operacionais de uma sala autoritativa no servidor."""

    WAITING = "WAITING"
    PLAYING = "PLAYING"
    BET_PENDING = "BET_PENDING"
    PAUSED_RECONNECT = "PAUSED_RECONNECT"
    FINISHED_WO = "FINISHED_WO"
    MATCH_FINISHED = "MATCH_FINISHED"


@dataclass
class RoomPlayer:
    """Metadados de um participante (humano ou bot) sentado na mesa."""

    player_id: str
    nickname: str
    seat: int
    team: int  # 1 (assentos 0 e 2) ou 2 (assentos 1 e 3)
    is_bot: bool = False
    connected: bool = True

    def to_player_info(self) -> PlayerInfo:
        return PlayerInfo(
            player_id=self.player_id,
            nickname=self.nickname,
            seat=self.seat,
            team=1 if self.team == 1 else 2,
            is_bot=self.is_bot,
        )


class GameRoom:
    """Sala concorrente isolada para uma partida 2v2 de TrucoNet."""

    def __init__(
        self,
        *,
        room_id: str,
        players: list[RoomPlayer],
        connections: ConnectionManager,
        audit: Optional[AuditLogger] = None,
    ) -> None:
        self.room_id = room_id
        self.players: dict[str, RoomPlayer] = {p.player_id: p for p in players}
        self._seat_order: list[str] = [p.player_id for p in sorted(players, key=lambda item: item.seat)]
        self.connections = connections
        self.audit = audit or default_audit_logger

        self.lock = asyncio.Lock()
        self._seq: int = 0
        self.status: RoomStatus = RoomStatus.PLAYING
        self._status_before_pause: RoomStatus = RoomStatus.PLAYING
        self.disconnected_players: set[str] = set()
        self.winner_team: Optional[int] = None
        self._background_tasks: set[asyncio.Task[Any]] = set()
        self.closed: bool = False

    @property
    def player_ids(self) -> list[str]:
        """IDs dos 4 participantes ordenados por assento (0..3)."""
        return list(self._seat_order)

    @property
    def human_player_ids(self) -> list[str]:
        """IDs apenas dos jogadores humanos conectados ou aguardando reconexão."""
        return [pid for pid in self._seat_order if not self.players[pid].is_bot]

    @property
    def current_seq(self) -> int:
        return self._seq

    def next_seq(self) -> int:
        """Incrementa e retorna o próximo número lógico monotônico da sala."""
        self._seq += 1
        return self._seq

    def get_partner_and_opponents(self, player_id: str) -> tuple[str, list[str]]:
        """Retorna ``(partner_id, [opponent_a, opponent_b])`` para o jogador informado."""
        player = self.players[player_id]
        partner_id: Optional[str] = None
        opponents: list[str] = []
        for pid in self._seat_order:
            if pid == player_id:
                continue
            if self.players[pid].team == player.team:
                partner_id = pid
            else:
                opponents.append(pid)
        if partner_id is None:
            raise ValueError(f"Parceiro não encontrado para {player_id} na sala {self.room_id}")
        return partner_id, opponents

    async def process_locked(
        self,
        handler: Callable[..., Awaitable[T]],
        *args: Any,
        **kwargs: Any,
    ) -> T:
        """Executa uma corrotina sob exclusão mútua do ``asyncio.Lock`` desta sala."""
        async with self.lock:
            return await handler(*args, **kwargs)

    def register_task(self, task: asyncio.Task[Any]) -> asyncio.Task[Any]:
        """Registra uma tarefa assíncrona ligada ao ciclo de vida da sala."""
        self._background_tasks.add(task)
        task.add_done_callback(self._background_tasks.discard)
        return task

    def make_envelope(
        self,
        *,
        msg_type: MessageType,
        player_id: str,
        payload: dict[str, Any],
        seq: Optional[int] = None,
    ) -> Envelope:
        """Cria um envelope padronizado com ``room_id`` e ``seq`` da sala."""
        assigned_seq = self.next_seq() if seq is None else seq
        return Envelope(
            type=msg_type,
            room_id=self.room_id,
            player_id=player_id,
            seq=assigned_seq,
            payload=payload,
        )

    async def send_unicast(
        self,
        *,
        target_id: str,
        msg_type: MessageType,
        payload: dict[str, Any],
        actor: str = "SERVER",
        seq: Optional[int] = None,
    ) -> Envelope:
        """Envia envelope unicast e registra auditoria."""
        env = self.make_envelope(msg_type=msg_type, player_id=target_id, payload=payload, seq=seq)
        await self.connections.send_unicast(target_id, env)
        self.audit.log_event(
            room_id=self.room_id,
            seq=env.seq,
            event_type=msg_type.value,
            actor=actor,
            delivery_mode=DeliveryMode.UNICAST,
            targets=[target_id],
            details={"keys": list(payload.keys())},
        )
        return env

    async def send_multicast(
        self,
        *,
        target_ids: list[str],
        msg_type: MessageType,
        payload: dict[str, Any],
        actor: str = "SERVER",
        seq: Optional[int] = None,
    ) -> Envelope:
        """Envia envelope em multicast seletivo e registra auditoria."""
        env = self.make_envelope(msg_type=msg_type, player_id=actor, payload=payload, seq=seq)
        await self.connections.send_multicast(target_ids, env)
        self.audit.log_event(
            room_id=self.room_id,
            seq=env.seq,
            event_type=msg_type.value,
            actor=actor,
            delivery_mode=DeliveryMode.MULTICAST,
            targets=target_ids,
            details={"keys": list(payload.keys())},
        )
        return env

    async def broadcast(
        self,
        *,
        msg_type: MessageType,
        payload: dict[str, Any],
        actor: str = "SERVER",
        seq: Optional[int] = None,
    ) -> Envelope:
        """Envia envelope em broadcast para todos os participantes da sala e registra auditoria."""
        env = self.make_envelope(msg_type=msg_type, player_id=actor, payload=payload, seq=seq)
        await self.connections.broadcast_room(self._seat_order, env)
        self.audit.log_event(
            room_id=self.room_id,
            seq=env.seq,
            event_type=msg_type.value,
            actor=actor,
            delivery_mode=DeliveryMode.BROADCAST,
            targets=self._seat_order,
            details={"keys": list(payload.keys())},
        )
        return env

    def pause_for_reconnect(self, player_id: str) -> None:
        """Marca jogador como desconectado e coloca a sala em ``PAUSED_RECONNECT``."""
        if player_id in self.players:
            self.players[player_id].connected = False
        self.disconnected_players.add(player_id)
        if self.status not in (RoomStatus.PAUSED_RECONNECT, RoomStatus.FINISHED_WO, RoomStatus.MATCH_FINISHED):
            self._status_before_pause = self.status
            self.status = RoomStatus.PAUSED_RECONNECT

    def mark_reconnected(self, player_id: str) -> bool:
        """Restaura conexão do jogador e retoma a sala se não houver mais desconectados."""
        if player_id in self.players:
            self.players[player_id].connected = True
        self.disconnected_players.discard(player_id)
        if not self.disconnected_players and self.status == RoomStatus.PAUSED_RECONNECT:
            self.status = self._status_before_pause
            return True
        return False

    async def close(self) -> None:
        """Encerra a sala e cancela todas as tarefas assíncronas pendentes."""
        self.closed = True
        current = asyncio.current_task()
        tasks = [task for task in self._background_tasks if task is not current]
        for task in tasks:
            if not task.done():
                task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self._background_tasks.clear()
