"""Motor autoritativo do Truco Paulista (Issues #11, #12, #13 e #14).

Implementa integralmente:
- Distribuição privada unicast (`HAND_DEALT`) com isolamento absoluto das mãos;
- Controle estrito de turnos em sentido horário e validação de posse de carta (`PLAY_CARD`);
- Resolução de vazadas (melhor de 3), empates (*cangada*) e placar até 12 pontos;
- Escalonamento de apostas (3, 6, 9, 12), trava de turno e proteção contra aumento consecutivo;
- Regras especiais de fim de partida: Mão de 11 (visão da mão do parceiro + aceitar/correr)
  e Mão de Ferro (11 x 11 com cartas mascaradas no servidor até o descarte).
"""

from __future__ import annotations

import random
from typing import Any, Awaitable, Callable, Optional

from server.core.room import GameRoom, RoomStatus
from server.game.deck import Deck, card_strength, get_manilhas
from server.game.models import Card, GameRuleError, HandMode, PlayedCard
from server.protocol.messages import MessageType, TrucoAction

BET_LADDER: tuple[int, ...] = (1, 3, 6, 9, 12)
HandFinishedHook = Callable[[], Awaitable[None]]


def resolve_hand_winner(trick_winners: list[Optional[int]]) -> Optional[int]:
    """Resolve o vencedor da mão (``1``, ``2`` ou ``None``) segundo o Truco Paulista.

    Regras oficiais de empate (*cangada*):
    - Empate na 1ª rodada: vence a mão quem vencer a 2ª (ou a 3ª se a 2ª empatar);
    - Empate na 2ª ou 3ª rodada: vence a mão quem venceu a 1ª rodada;
    - Empate nas 3 rodadas: ninguém pontua (retorna ``None``).
    """
    if len(trick_winners) < 2:
        return None

    if len(trick_winners) == 2:
        t1, t2 = trick_winners
        if t1 is not None and t1 == t2:
            return t1
        if t1 is None and t2 is not None:
            return t2
        if t1 is not None and t2 is None:
            return t1
        return None

    t1, _t2, t3 = trick_winners[0], trick_winners[1], trick_winners[2]
    if t3 is not None:
        return t3
    return t1


class TrucoEngine:
    """Máquina de estados autoritativa de uma partida de Truco vinculada a uma ``GameRoom``."""

    def __init__(
        self,
        *,
        room: GameRoom,
        target_score: int = 12,
        rng: Optional[random.Random] = None,
        auto_advance_hand: bool = True,
        on_hand_finished: Optional[HandFinishedHook] = None,
    ) -> None:
        self.room = room
        self.target_score = target_score
        self.deck = Deck(rng=rng)
        self.auto_advance_hand = auto_advance_hand
        self._on_hand_finished = on_hand_finished

        self.score: dict[int, int] = {1: 0, 2: 0}
        self.hand_number: int = 0
        self.dealer_seat: int = -1

        # Estado da mão atual
        self.mode: HandMode = HandMode.NORMAL
        self.vira: Optional[Card] = None
        self.manilhas: list[str] = []
        self.hands: dict[str, list[Card]] = {}
        self._hidden_slots: dict[str, dict[str, Card]] = {}
        self.mao_11_pending_team: Optional[int] = None

        # Estado da vazada atual
        self.trick_number: int = 1
        self.trick_starter_seat: int = 0
        self.current_turn_seat: int = 0
        self.table_cards: list[PlayedCard] = []
        self.trick_winners: list[Optional[int]] = []

        # Estado de apostas (Truco 3/6/9/12)
        self.hand_value: int = 1
        self.bet_pending: bool = False
        self.proposed_value: Optional[int] = None
        self.requested_by_team: Optional[int] = None
        self.waiting_team: Optional[int] = None
        self.last_raiser_team: Optional[int] = None

    @property
    def current_turn_player_id(self) -> str:
        return self.room.player_ids[self.current_turn_seat]

    def _determine_hand_mode(self) -> HandMode:
        s1, s2 = self.score[1], self.score[2]
        if s1 == self.target_score - 1 and s2 == self.target_score - 1:
            return HandMode.MAO_DE_FERRO
        if (s1 == self.target_score - 1) ^ (s2 == self.target_score - 1):
            return HandMode.MAO_DE_11
        return HandMode.NORMAL

    def _build_private_hand_payload(self, player_id: str) -> dict[str, Any]:
        assert self.vira is not None
        if self.mode == HandMode.MAO_DE_FERRO:
            cards_out = list(self._hidden_slots[player_id].keys())
        else:
            cards_out = [c.code for c in self.hands[player_id]]

        partner_cards: Optional[list[str]] = None
        if self.mode == HandMode.MAO_DE_11:
            team = self.room.players[player_id].team
            if self.score[team] == self.target_score - 1:
                partner_id, _ = self.room.get_partner_and_opponents(player_id)
                partner_cards = [c.code for c in self.hands[partner_id]]

        return {
            "mode": self.mode.value,
            "vira": self.vira.code,
            "manilhas": list(self.manilhas),
            "cards": cards_out,
            "partner_cards": partner_cards,
        }

    def build_table_payload(self, extra: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        """Monta o payload público de ``TABLE_UPDATE`` (jamais expõe cartas das mãos)."""
        payload: dict[str, Any] = {
            "hand_number": self.hand_number,
            "trick_number": self.trick_number,
            "mode": self.mode.value,
            "vira": self.vira.code if self.vira else "",
            "manilhas": list(self.manilhas),
            "current_turn": self.current_turn_player_id,
            "table_cards": [pc.to_public_dict() for pc in self.table_cards],
            "hand_sizes": {pid: len(self.hands.get(pid, [])) for pid in self.room.player_ids},
            "trick_winners": list(self.trick_winners),
            "score": {"team_1": self.score[1], "team_2": self.score[2]},
            "hand_value": self.hand_value,
            "room_status": self.room.status.value,
            "mao_11_pending_team": self.mao_11_pending_team,
            "winner_team": self.room.winner_team,
        }
        if extra:
            payload.update(extra)
        return payload

    async def start_new_hand(self) -> None:
        """Inicia uma nova mão, embaralha no servidor e envia ``HAND_DEALT`` em unicast."""
        if self.room.status == RoomStatus.MATCH_FINISHED:
            raise GameRuleError("MATCH_FINISHED", "A partida já foi encerrada.")

        self.hand_number += 1
        self.dealer_seat = (self.dealer_seat + 1) % 4
        self.trick_starter_seat = self.dealer_seat
        self.current_turn_seat = self.dealer_seat

        self.mode = self._determine_hand_mode()
        self.vira, self.hands = self.deck.deal_hand(self.room.player_ids)
        self.manilhas = get_manilhas(self.vira)

        self.trick_number = 1
        self.table_cards = []
        self.trick_winners = []

        self.hand_value = 1
        self.bet_pending = False
        self.proposed_value = None
        self.requested_by_team = None
        self.waiting_team = None
        self.last_raiser_team = None
        self.mao_11_pending_team = None
        self._hidden_slots = {}

        if self.mode == HandMode.MAO_DE_FERRO:
            for pid in self.room.player_ids:
                self._hidden_slots[pid] = {
                    f"HIDDEN_{idx}": card for idx, card in enumerate(self.hands[pid])
                }
            self.room.status = RoomStatus.PLAYING
        elif self.mode == HandMode.MAO_DE_11:
            self.mao_11_pending_team = 1 if self.score[1] == self.target_score - 1 else 2
            self.room.status = RoomStatus.BET_PENDING
        else:
            self.room.status = RoomStatus.PLAYING

        # Entrega estritamente UNICAST das 3 cartas privadas (Issue #11 / #14)
        for pid in self.room.player_ids:
            await self.room.send_unicast(
                target_id=pid,
                msg_type=MessageType.HAND_DEALT,
                payload=self._build_private_hand_payload(pid),
            )

        await self.room.broadcast(
            msg_type=MessageType.TABLE_UPDATE,
            payload=self.build_table_payload(),
        )

    async def send_private_snapshot(self, player_id: str) -> None:
        """Reenvia o snapshot privado da mão + estado público ao jogador reconectado."""
        if self.vira is None or player_id not in self.hands:
            return
        await self.room.send_unicast(
            target_id=player_id,
            msg_type=MessageType.HAND_DEALT,
            payload=self._build_private_hand_payload(player_id),
        )
        await self.room.send_unicast(
            target_id=player_id,
            msg_type=MessageType.TABLE_UPDATE,
            payload=self.build_table_payload(),
        )

    async def respond_mao_11(self, player_id: str, *, accept: bool) -> dict[str, Any]:
        """Processa a decisão da dupla com 11 pontos na Mão de 11 (Aceitar por 3 pts ou Correr)."""
        if self.mode != HandMode.MAO_DE_11 or self.mao_11_pending_team is None:
            raise GameRuleError("NO_MAO_11_PENDING", "Não há decisão de Mão de 11 pendente.")

        player = self.room.players[player_id]
        if player.team != self.mao_11_pending_team:
            raise GameRuleError(
                "NOT_MAO_11_TEAM",
                "Apenas a dupla com 11 pontos decide se joga a Mão de 11.",
            )

        deciding_team = self.mao_11_pending_team
        self.mao_11_pending_team = None

        if accept:
            self.hand_value = 3
            self.room.status = RoomStatus.PLAYING
            payload = self.build_table_payload({"mao_11_decision": "ACCEPT"})
            await self.room.broadcast(msg_type=MessageType.TABLE_UPDATE, payload=payload)
            return payload

        opponent_team = 2 if deciding_team == 1 else 1
        return await self._finish_hand(
            winner_team=opponent_team,
            points=1,
            reason="MAO_11_FOLD",
        )

    async def play_card(
        self,
        player_id: str,
        card_code: str,
        *,
        face_down: bool = False,
    ) -> dict[str, Any]:
        """Valida turno/posse e baixa uma carta na vazada atual (Issue #11 e #12)."""
        if self.room.status == RoomStatus.MATCH_FINISHED:
            raise GameRuleError("MATCH_FINISHED", "A partida já terminou.")
        if self.room.status == RoomStatus.PAUSED_RECONNECT:
            raise GameRuleError("ROOM_PAUSED", "A sala está pausada aguardando reconexão.")
        if self.bet_pending or self.mao_11_pending_team is not None:
            raise GameRuleError("BET_PENDING", "Aguarde a resolução da aposta antes de jogar.")

        if player_id != self.current_turn_player_id:
            raise GameRuleError(
                "NOT_YOUR_TURN",
                f"Não é o turno de {player_id}; turno atual: {self.current_turn_player_id}.",
                details={"current_turn": self.current_turn_player_id},
            )

        if face_down and self.trick_number == 1:
            raise GameRuleError(
                "FACE_DOWN_NOT_ALLOWED",
                "Cartas encobertas só podem ser jogadas a partir da 2ª rodada.",
            )

        chosen = self._pop_card_from_hand(player_id, card_code)
        team = self.room.players[player_id].team
        self.table_cards.append(
            PlayedCard(player_id=player_id, team=team, card=chosen, face_down=face_down)
        )

        # Ainda faltam cartas na vazada atual -> passa turno no sentido horário
        if len(self.table_cards) < 4:
            self.current_turn_seat = (self.current_turn_seat + 1) % 4
            payload = self.build_table_payload({"last_played": chosen.code if not face_down else "FACE_DOWN"})
            await self.room.broadcast(msg_type=MessageType.TABLE_UPDATE, payload=payload)
            return payload

        # 4 cartas baixadas -> resolve a vazada!
        return await self._resolve_trick()

    def _pop_card_from_hand(self, player_id: str, card_code: str) -> Card:
        cleaned = card_code.strip().upper()
        hand = self.hands.get(player_id, [])

        if self.mode == HandMode.MAO_DE_FERRO:
            slots = self._hidden_slots.get(player_id, {})
            if cleaned not in slots:
                raise GameRuleError(
                    "INVALID_CARD",
                    f"Slot de carta oculta inválido na Mão de Ferro: {card_code!r}",
                )
            real_card = slots.pop(cleaned)
            hand.remove(real_card)
            return real_card

        for idx, card in enumerate(hand):
            if card.code == cleaned:
                return hand.pop(idx)

        raise GameRuleError(
            "INVALID_CARD",
            f"A carta {card_code!r} não está na mão do jogador {player_id}.",
        )

    async def _resolve_trick(self) -> dict[str, Any]:
        assert self.vira is not None
        best_by_team: dict[int, tuple[int, str]] = {}

        for played in self.table_cards:
            strength = card_strength(played.card, self.vira, face_down=played.face_down)
            prev = best_by_team.get(played.team)
            if prev is None or strength > prev[0]:
                best_by_team[played.team] = (strength, played.player_id)

        s1, winner_p1 = best_by_team[1]
        s2, winner_p2 = best_by_team[2]

        trick_winner: Optional[int]
        if s1 > s2:
            trick_winner = 1
            self.trick_starter_seat = self.room.players[winner_p1].seat
        elif s2 > s1:
            trick_winner = 2
            self.trick_starter_seat = self.room.players[winner_p2].seat
        else:
            trick_winner = None  # Empate (cangada) mantém o iniciador da vazada

        self.trick_winners.append(trick_winner)
        finished_table = [pc.to_public_dict() for pc in self.table_cards]
        self.table_cards = []

        hand_winner = resolve_hand_winner(self.trick_winners)
        if hand_winner is not None or len(self.trick_winners) == 3:
            points = self.hand_value if hand_winner is not None else 0
            return await self._finish_hand(
                winner_team=hand_winner,
                points=points,
                reason="TRICKS_RESOLVED" if hand_winner is not None else "TRIPLE_TIE",
                last_trick_cards=finished_table,
            )

        self.trick_number += 1
        self.current_turn_seat = self.trick_starter_seat
        payload = self.build_table_payload({
            "last_trick_winner": trick_winner,
            "last_trick_cards": finished_table,
        })
        await self.room.broadcast(msg_type=MessageType.TABLE_UPDATE, payload=payload)
        return payload

    async def request_truco(self, player_id: str) -> dict[str, Any]:
        """Solicita aumento de aposta na escada 1 -> 3 -> 6 -> 9 -> 12 (Issue #13)."""
        if self.room.status == RoomStatus.MATCH_FINISHED:
            raise GameRuleError("MATCH_FINISHED", "A partida já terminou.")
        if self.room.status == RoomStatus.PAUSED_RECONNECT:
            raise GameRuleError("ROOM_PAUSED", "A sala está pausada.")
        if self.mode in (HandMode.MAO_DE_11, HandMode.MAO_DE_FERRO):
            raise GameRuleError(
                "TRUCO_FORBIDDEN_IN_SPECIAL_HAND",
                f"Não é permitido pedir Truco na {self.mode.value}.",
            )
        if self.bet_pending:
            raise GameRuleError("BET_PENDING", "Já existe um pedido de Truco aguardando resposta.")
        if self.hand_value >= 12:
            raise GameRuleError("MAX_BET_REACHED", "A mão já está no valor máximo (12 pontos).")

        team = self.room.players[player_id].team
        if self.last_raiser_team == team:
            raise GameRuleError(
                "CANNOT_RAISE_CONSECUTIVELY",
                "A mesma dupla não pode pedir aumento duas vezes seguidas.",
            )

        next_idx = BET_LADDER.index(self.hand_value) + 1
        proposed = BET_LADDER[next_idx]

        self.bet_pending = True
        self.proposed_value = proposed
        self.requested_by_team = team
        self.waiting_team = 2 if team == 1 else 1
        self.room.status = RoomStatus.BET_PENDING

        payload = {
            "proposed_value": proposed,
            "current_value": self.hand_value,
            "requested_by_team": team,
            "waiting_team": self.waiting_team,
        }
        await self.room.broadcast(
            msg_type=MessageType.TRUCO_REQUEST,
            payload=payload,
            actor=player_id,
        )
        return payload

    async def respond_truco(self, player_id: str, action: str | TrucoAction) -> dict[str, Any]:
        """Processa resposta de Truco (ACCEPT, RAISE ou FOLD) de forma atômica (Issue #13)."""
        parsed_action = action if isinstance(action, TrucoAction) else TrucoAction(str(action).upper())

        # Atalho unificado: permite responder Mão de 11 via TRUCO_RESPONSE (ACCEPT / FOLD)
        if self.mode == HandMode.MAO_DE_11 and self.mao_11_pending_team is not None:
            if parsed_action == TrucoAction.RAISE:
                raise GameRuleError(
                    "TRUCO_FORBIDDEN_IN_SPECIAL_HAND",
                    "Não é possível aumentar aposta na Mão de 11.",
                )
            return await self.respond_mao_11(player_id, accept=(parsed_action == TrucoAction.ACCEPT))

        if not self.bet_pending or self.proposed_value is None or self.requested_by_team is None:
            raise GameRuleError("BET_ALREADY_RESOLVED", "Nenhum pedido de Truco pendente.")

        team = self.room.players[player_id].team
        if team != self.waiting_team:
            raise GameRuleError("NOT_WAITING_TEAM", "Apenas a dupla desafiada pode responder ao Truco.")

        if parsed_action == TrucoAction.ACCEPT:
            self.hand_value = self.proposed_value
            self.last_raiser_team = self.requested_by_team
            self.bet_pending = False
            self.proposed_value = None
            self.requested_by_team = None
            self.waiting_team = None
            self.room.status = RoomStatus.PLAYING

            payload = {
                "action": TrucoAction.ACCEPT.value,
                "hand_value": self.hand_value,
                "responded_by": player_id,
            }
            await self.room.broadcast(
                msg_type=MessageType.TRUCO_RESPONSE,
                payload=payload,
                actor=player_id,
            )
            return payload

        if parsed_action == TrucoAction.FOLD:
            winner_team = self.requested_by_team
            awarded_points = self.hand_value
            self.bet_pending = False
            self.proposed_value = None
            self.requested_by_team = None
            self.waiting_team = None

            await self.room.broadcast(
                msg_type=MessageType.TRUCO_RESPONSE,
                payload={
                    "action": TrucoAction.FOLD.value,
                    "responded_by": player_id,
                    "awarded_points": awarded_points,
                    "winner_team": winner_team,
                },
                actor=player_id,
            )
            return await self._finish_hand(
                winner_team=winner_team,
                points=awarded_points,
                reason="TRUCO_FOLD",
            )

        # parsed_action == TrucoAction.RAISE
        if self.proposed_value >= 12:
            raise GameRuleError("MAX_BET_REACHED", "Não é possível aumentar acima de 12 pontos.")

        self.hand_value = self.proposed_value
        next_idx = BET_LADDER.index(self.hand_value) + 1
        self.proposed_value = BET_LADDER[next_idx]
        self.requested_by_team = team
        self.waiting_team = 2 if team == 1 else 1
        self.room.status = RoomStatus.BET_PENDING

        payload = {
            "proposed_value": self.proposed_value,
            "current_value": self.hand_value,
            "requested_by_team": self.requested_by_team,
            "waiting_team": self.waiting_team,
        }
        await self.room.broadcast(
            msg_type=MessageType.TRUCO_REQUEST,
            payload=payload,
            actor=player_id,
        )
        return payload

    async def _finish_hand(
        self,
        *,
        winner_team: Optional[int],
        points: int,
        reason: str,
        last_trick_cards: Optional[list[dict[str, Any]]] = None,
    ) -> dict[str, Any]:
        if winner_team in (1, 2) and points > 0:
            self.score[winner_team] = min(self.target_score, self.score[winner_team] + points)

        if self._on_hand_finished is not None:
            await self._on_hand_finished()

        match_winner: Optional[int] = None
        if self.score[1] >= self.target_score:
            match_winner = 1
        elif self.score[2] >= self.target_score:
            match_winner = 2

        if match_winner is not None:
            self.room.status = RoomStatus.MATCH_FINISHED
            self.room.winner_team = match_winner
        else:
            self.room.status = RoomStatus.PLAYING

        extra: dict[str, Any] = {
            "hand_finished": True,
            "hand_winner_team": winner_team,
            "points_awarded": points,
            "finish_reason": reason,
        }
        if last_trick_cards is not None:
            extra["last_trick_cards"] = last_trick_cards

        payload = self.build_table_payload(extra)
        await self.room.broadcast(msg_type=MessageType.TABLE_UPDATE, payload=payload)

        if match_winner is None and self.auto_advance_hand:
            await self.start_new_hand()

        return payload
