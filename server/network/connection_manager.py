"""Gerenciador assíncrono de conexões WebSocket por sessão (Issue #05).

Oferece primitivas explícitas de entrega na rede:
- ``send_unicast``: envio individual (ex.: HAND_DEALT, SECRET_SIGNAL_DELIVERED, INTERCEPT_RESULT);
- ``send_multicast``: envio seletivo a um subconjunto (ex.: OPPONENT_SIGNAL_ALERT);
- ``broadcast_room``: envio a todos os jogadores de uma sala (ex.: TABLE_UPDATE, CHAT_BROADCAST).

Falhas em um socket desconectado são isoladas para nunca interromper o envio aos demais.
"""

from __future__ import annotations

import asyncio
from typing import Any, Iterable, Optional, Protocol

from server.protocol.messages import Envelope


class WebSocketLike(Protocol):
    """Protocolo mínimo compatível com ``fastapi.WebSocket`` e mocks de teste."""

    async def accept(self) -> None: ...
    async def send_text(self, data: str) -> None: ...
    async def close(self, code: int = 1000) -> None: ...


class ConnectionManager:
    """Mantém o mapeamento ``player_id -> WebSocket`` e realiza entregas assíncronas."""

    def __init__(self) -> None:
        self._connections: dict[str, WebSocketLike] = {}

    @property
    def active_count(self) -> int:
        """Número atual de sessões WebSocket conectadas."""
        return len(self._connections)

    def is_connected(self, player_id: str) -> bool:
        """Indica se há um socket ativo registrado para ``player_id``."""
        return player_id in self._connections

    def connected_players(self) -> list[str]:
        """Retorna a lista de identificadores atualmente conectados."""
        return list(self._connections.keys())

    async def connect(self, player_id: str, websocket: WebSocketLike, *, accept: bool = True) -> None:
        """Aceita o handshake WebSocket (opcional) e registra a sessão do jogador."""
        if accept:
            await websocket.accept()
        self._connections[player_id] = websocket

    def disconnect(self, player_id: str, websocket: Optional[WebSocketLike] = None) -> bool:
        """Remove a sessão do jogador; se ``websocket`` for informado, só remove se coincidir."""
        current = self._connections.get(player_id)
        if current is None:
            return False
        if websocket is not None and current is not websocket:
            return False
        del self._connections[player_id]
        return True

    @staticmethod
    def _serialize(message: Envelope | dict[str, Any]) -> str:
        if isinstance(message, Envelope):
            return message.model_dump_json()
        return Envelope.model_validate(message).model_dump_json()

    async def send_unicast(self, player_id: str, message: Envelope | dict[str, Any]) -> bool:
        """Envia uma mensagem exclusivamente a um jogador.

        Retorna ``True`` se entregue com sucesso ou ``False`` se o socket estiver ausente
        ou tiver falhado durante o envio (sem propagar exceção).
        """
        ws = self._connections.get(player_id)
        if ws is None:
            return False
        try:
            await ws.send_text(self._serialize(message))
            return True
        except Exception:
            self.disconnect(player_id, ws)
            return False

    async def send_multicast(
        self,
        player_ids: Iterable[str],
        message: Envelope | dict[str, Any],
    ) -> dict[str, bool]:
        """Envia a mesma mensagem em paralelo para um subconjunto de jogadores."""
        targets = list(player_ids)
        if not targets:
            return {}
        serialized = self._serialize(message)

        async def _send_one(pid: str) -> tuple[str, bool]:
            ws = self._connections.get(pid)
            if ws is None:
                return pid, False
            try:
                await ws.send_text(serialized)
                return pid, True
            except Exception:
                self.disconnect(pid, ws)
                return pid, False

        results = await asyncio.gather(*(_send_one(pid) for pid in targets), return_exceptions=False)
        return dict(results)

    async def broadcast_room(
        self,
        room_players: Iterable[str],
        message: Envelope | dict[str, Any],
    ) -> dict[str, bool]:
        """Envia uma mensagem em broadcast para todos os participantes de uma sala."""
        return await self.send_multicast(room_players, message)
