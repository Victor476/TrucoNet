"""Gerenciador global de múltiplas salas concorrentes (Issue #06)."""

from __future__ import annotations

from typing import Optional

from server.core.audit import AuditLogger, audit_logger as default_audit_logger
from server.core.room import GameRoom, RoomPlayer
from server.network.connection_manager import ConnectionManager


class RoomManager:
    """Cria, indexa e encerra instâncias independentes de ``GameRoom``."""

    def __init__(
        self,
        *,
        connections: ConnectionManager,
        audit: Optional[AuditLogger] = None,
    ) -> None:
        self.connections = connections
        self.audit = audit or default_audit_logger
        self._rooms: dict[str, GameRoom] = {}
        self._player_room: dict[str, str] = {}
        self._room_counter: int = 0

    @property
    def active_rooms_count(self) -> int:
        return len(self._rooms)

    def generate_room_id(self, prefix: str = "TRUC") -> str:
        """Gera um identificador sequencial único de sala (ex.: ``TRUC-01``)."""
        while True:
            self._room_counter += 1
            candidate = f"{prefix}-{self._room_counter:02d}"
            if candidate not in self._rooms:
                return candidate

    def create_room(
        self,
        *,
        players: list[RoomPlayer],
        room_id: Optional[str] = None,
    ) -> GameRoom:
        """Cria e registra uma nova sala concorrente para os 4 participantes."""
        resolved_id = room_id or self.generate_room_id()
        if resolved_id in self._rooms:
            raise ValueError(f"Sala {resolved_id} já existe.")

        room = GameRoom(
            room_id=resolved_id,
            players=players,
            connections=self.connections,
            audit=self.audit,
        )
        self._rooms[resolved_id] = room
        for player in players:
            self._player_room[player.player_id] = resolved_id
        return room

    def get_room(self, room_id: str) -> Optional[GameRoom]:
        return self._rooms.get(room_id)

    def get_room_for_player(self, player_id: str) -> Optional[GameRoom]:
        room_id = self._player_room.get(player_id)
        if room_id is None:
            return None
        return self._rooms.get(room_id)

    async def remove_room(self, room_id: str) -> Optional[GameRoom]:
        """Encerra a sala, cancela seus timers e remove o índice dos jogadores."""
        room = self._rooms.pop(room_id, None)
        if room is None:
            return None
        for pid in room.player_ids:
            if self._player_room.get(pid) == room_id:
                del self._player_room[pid]
        await room.close()
        return room
