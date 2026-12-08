"""Bots automatizados simples para testes individuais e preenchimento de mesa (Issue #09).

Os bots operam de forma desacoplada, sempre passando pelo ``asyncio.Lock`` da sala
via ``room.process_locked(...)`` e nunca lendo mãos privadas de outros jogadores.
"""

from __future__ import annotations

import asyncio
import random
from typing import Any, Awaitable, Callable, Optional, Sequence

from server.core.room import GameRoom, RoomPlayer
from server.protocol.messages import TrucoAction

PlayCardCallback = Callable[[str, str], Awaitable[Any]]
TrucoResponseCallback = Callable[[str, TrucoAction], Awaitable[Any]]


class SimpleBot:
    """Agente automatizado simples que joga cartas válidas e responde pedidos de Truco."""

    def __init__(
        self,
        *,
        player_id: str,
        nickname: str,
        seat: int,
        team: int,
        min_delay: float = 0.8,
        max_delay: float = 1.4,
        rng: Optional[random.Random] = None,
    ) -> None:
        self.player_id = player_id
        self.nickname = nickname
        self.seat = seat
        self.team = team
        self.min_delay = min_delay
        self.max_delay = max_delay
        self._rng = rng or random.Random()

    def to_room_player(self) -> RoomPlayer:
        return RoomPlayer(
            player_id=self.player_id,
            nickname=self.nickname,
            seat=self.seat,
            team=self.team,
            is_bot=True,
            connected=True,
        )

    async def on_turn(
        self,
        room: GameRoom,
        hand: Sequence[str],
        play_handler: PlayCardCallback,
    ) -> Optional[str]:
        """Aguarda delay humanizado e joga uma carta válida sob o lock da sala."""
        if not hand or room.closed:
            return None
        delay = self._rng.uniform(self.min_delay, self.max_delay)
        if delay > 0:
            await asyncio.sleep(delay)
        if room.closed:
            return None
        chosen_card = hand[0]
        await room.process_locked(play_handler, self.player_id, chosen_card)
        return chosen_card

    async def on_truco_request(
        self,
        room: GameRoom,
        respond_handler: TrucoResponseCallback,
    ) -> Optional[TrucoAction]:
        """Responde a um pedido de Truco (ACCEPT ou FOLD) dentro do prazo sob o lock."""
        if room.closed:
            return None
        delay = self._rng.uniform(self.min_delay, self.max_delay)
        if delay > 0:
            await asyncio.sleep(delay)
        if room.closed:
            return None
        action = TrucoAction.ACCEPT if self._rng.random() < 0.75 else TrucoAction.FOLD
        await room.process_locked(respond_handler, self.player_id, action)
        return action


class BotManager:
    """Cria e gerencia o ciclo de vida dos bots vinculados a cada sala."""

    def __init__(
        self,
        *,
        min_delay: float = 0.8,
        max_delay: float = 1.4,
    ) -> None:
        self.min_delay = min_delay
        self.max_delay = max_delay
        self._bots_by_room: dict[str, dict[str, SimpleBot]] = {}
        self._bot_counter: int = 0

    def create_bot(self, *, seat: int, team: int) -> SimpleBot:
        """Instancia um novo bot com identificador único para ocupar o assento."""
        self._bot_counter += 1
        bot_id = f"BOT-{self._bot_counter:02d}"
        return SimpleBot(
            player_id=bot_id,
            nickname=f"Bot {seat + 1}",
            seat=seat,
            team=team,
            min_delay=self.min_delay,
            max_delay=self.max_delay,
        )

    def register_room_bots(self, room_id: str, bots: list[SimpleBot]) -> None:
        if bots:
            self._bots_by_room[room_id] = {bot.player_id: bot for bot in bots}

    def get_bot(self, room_id: str, player_id: str) -> Optional[SimpleBot]:
        return self._bots_by_room.get(room_id, {}).get(player_id)

    def schedule_turn(
        self,
        *,
        room: GameRoom,
        bot_id: str,
        hand: Sequence[str],
        play_handler: PlayCardCallback,
    ) -> Optional[asyncio.Task[Any]]:
        """Agenda a jogada assíncrona do bot vinculada ao ciclo de vida da sala."""
        bot = self.get_bot(room.room_id, bot_id)
        if bot is None:
            return None
        task = asyncio.create_task(bot.on_turn(room, list(hand), play_handler))
        return room.register_task(task)

    def schedule_truco_response(
        self,
        *,
        room: GameRoom,
        bot_id: str,
        respond_handler: TrucoResponseCallback,
    ) -> Optional[asyncio.Task[Any]]:
        """Agenda a resposta de Truco do bot vinculada ao ciclo de vida da sala."""
        bot = self.get_bot(room.room_id, bot_id)
        if bot is None:
            return None
        task = asyncio.create_task(bot.on_truco_request(room, respond_handler))
        return room.register_task(task)

    def clear_room(self, room_id: str) -> None:
        """Remove o registro de bots da sala após o encerramento."""
        self._bots_by_room.pop(room_id, None)
