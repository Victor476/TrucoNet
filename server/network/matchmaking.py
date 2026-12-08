"""Fila de matchmaking, criação de salas por código e formação de duplas 2v2 (Issue #07).

Garante exclusão mútua via ``asyncio.Lock`` na fila global para impedir salas com
número inválido de jogadores, remove jogadores desconectados antes de iniciar e
suporta preenchimento imediato com bots (Issue #09) para testes individuais.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Optional

from server.core.room import GameRoom, RoomPlayer
from server.core.room_manager import RoomManager
from server.game.bot import BotManager, SimpleBot
from server.network.connection_manager import ConnectionManager
from server.protocol.messages import Envelope, MessageType


@dataclass(frozen=True)
class QueuedPlayer:
    """Representa um jogador aguardando formação de mesa."""

    player_id: str
    nickname: str
    room_code: Optional[str] = None


class MatchmakingManager:
    """Gerencia fila pública, salas por código e criação de mesas 2v2."""

    def __init__(
        self,
        *,
        room_manager: RoomManager,
        connections: ConnectionManager,
        bot_manager: Optional[BotManager] = None,
    ) -> None:
        self.room_manager = room_manager
        self.connections = connections
        self.bot_manager = bot_manager or BotManager()

        self._lock = asyncio.Lock()
        self._public_queue: list[QueuedPlayer] = []
        self._named_lobbies: dict[str, list[QueuedPlayer]] = {}

    def waiting_count(self, room_code: Optional[str] = None) -> int:
        """Retorna quantos jogadores estão aguardando na fila pública ou sala nomeada."""
        if room_code:
            return len(self._named_lobbies.get(room_code, []))
        return len(self._public_queue)

    def _remove_from_all_queues_unlocked(self, player_id: str) -> bool:
        removed = False
        before = len(self._public_queue)
        self._public_queue = [p for p in self._public_queue if p.player_id != player_id]
        if len(self._public_queue) != before:
            removed = True

        empty_codes: list[str] = []
        for code, members in self._named_lobbies.items():
            before_named = len(members)
            filtered = [p for p in members if p.player_id != player_id]
            if len(filtered) != before_named:
                removed = True
                self._named_lobbies[code] = filtered
            if not self._named_lobbies[code]:
                empty_codes.append(code)
        for code in empty_codes:
            del self._named_lobbies[code]
        return removed

    async def leave_queue(self, player_id: str) -> bool:
        """Remove jogador desconectado de qualquer fila de espera (evita fantasmas)."""
        async with self._lock:
            return self._remove_from_all_queues_unlocked(player_id)

    async def join_queue(
        self,
        *,
        player_id: str,
        nickname: str,
        room_code: Optional[str] = None,
        fill_with_bots: bool = False,
    ) -> Optional[GameRoom]:
        """Adiciona jogador na fila/sala e cria a ``GameRoom`` quando atingir 4 vagas.

        Retorna a ``GameRoom`` criada quando a mesa completa, ou ``None`` se ainda
        estiver aguardando mais jogadores.
        """
        normalized_code = room_code.strip().upper() if room_code and room_code.strip() else None

        async with self._lock:
            # Garante idempotência caso o mesmo jogador reenvie JOIN_QUEUE
            self._remove_from_all_queues_unlocked(player_id)
            entry = QueuedPlayer(player_id=player_id, nickname=nickname, room_code=normalized_code)

            if fill_with_bots:
                humans = [entry]
                if normalized_code and normalized_code in self._named_lobbies:
                    humans = self._named_lobbies.pop(normalized_code) + humans
                return await self._form_room_unlocked(
                    humans=humans[:4],
                    requested_code=normalized_code,
                    pad_with_bots=True,
                )

            if normalized_code:
                lobby = self._named_lobbies.setdefault(normalized_code, [])
                lobby.append(entry)
                if len(lobby) >= 4:
                    selected = lobby[:4]
                    del self._named_lobbies[normalized_code]
                    return await self._form_room_unlocked(
                        humans=selected,
                        requested_code=normalized_code,
                        pad_with_bots=False,
                    )
                await self._notify_waiting(lobby, normalized_code)
                return None

            self._public_queue.append(entry)
            if len(self._public_queue) >= 4:
                selected = self._public_queue[:4]
                self._public_queue = self._public_queue[4:]
                return await self._form_room_unlocked(
                    humans=selected,
                    requested_code=None,
                    pad_with_bots=False,
                )
            await self._notify_waiting(self._public_queue, None)
            return None

    async def _notify_waiting(self, members: list[QueuedPlayer], room_code: Optional[str]) -> None:
        env = Envelope(
            type=MessageType.JOIN_QUEUE,
            room_id=room_code,
            player_id="SERVER",
            seq=0,
            payload={
                "status": "WAITING_PLAYERS",
                "waiting_count": len(members),
                "required": 4,
                "players": [
                    {"player_id": m.player_id, "nickname": m.nickname} for m in members
                ],
            },
        )
        await self.connections.send_multicast([m.player_id for m in members], env)

    async def _form_room_unlocked(
        self,
        *,
        humans: list[QueuedPlayer],
        requested_code: Optional[str],
        pad_with_bots: bool,
    ) -> GameRoom:
        """Aloca assentos 0..3 (Dupla 1: 0 e 2 | Dupla 2: 1 e 3) e emite ROOM_READY."""
        room_players: list[RoomPlayer] = []
        created_bots: list[SimpleBot] = []

        for seat, human in enumerate(humans):
            team = 1 if seat in (0, 2) else 2
            room_players.append(
                RoomPlayer(
                    player_id=human.player_id,
                    nickname=human.nickname,
                    seat=seat,
                    team=team,
                    is_bot=False,
                    connected=True,
                )
            )

        if pad_with_bots:
            for seat in range(len(room_players), 4):
                team = 1 if seat in (0, 2) else 2
                bot = self.bot_manager.create_bot(seat=seat, team=team)
                created_bots.append(bot)
                room_players.append(bot.to_room_player())

        room_id: Optional[str] = None
        if requested_code and self.room_manager.get_room(requested_code) is None:
            room_id = requested_code

        room = self.room_manager.create_room(players=room_players, room_id=room_id)
        self.bot_manager.register_room_bots(room.room_id, created_bots)

        await room.broadcast(
            msg_type=MessageType.ROOM_READY,
            payload={
                "players": [p.to_player_info().model_dump() for p in room_players],
            },
        )
        return room
