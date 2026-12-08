"""Baralho de 40 cartas, embaralhamento autoritativo, Vira e Manilhas (Issue #10).

Hierarquia estrita do Truco Paulista:
``Zap (♣) > Copas (♥) > Espadilha (♠) > Ouros (♦) > 3 > 2 > A > K > J > Q > 7 > 6 > 5 > 4``
"""

from __future__ import annotations

import random
import secrets
from typing import Optional

from server.game.models import Card

RANK_ORDER: tuple[str, ...] = ("4", "5", "6", "7", "Q", "J", "K", "A", "2", "3")
SUITS: tuple[str, ...] = ("D", "S", "H", "C")  # Ouros, Espadilha, Copas, Paus (Zap)
MANILHA_SUIT_ORDER: dict[str, int] = {"D": 1, "S": 2, "H": 3, "C": 4}
MANILHA_SUIT_PRIORITY: tuple[str, ...] = ("C", "H", "S", "D")


def get_manilha_rank(vira: Card) -> str:
    """Calcula a face das Manilhas a partir da Vira com ciclo ``3 -> 4``."""
    idx = RANK_ORDER.index(vira.rank)
    return RANK_ORDER[(idx + 1) % len(RANK_ORDER)]


def get_manilhas(vira: Card) -> list[str]:
    """Retorna os 4 códigos das Manilhas em ordem decrescente (Zap, Copas, Espadilha, Ouros)."""
    rank = get_manilha_rank(vira)
    return [f"{rank}{suit}" for suit in MANILHA_SUIT_PRIORITY]


def card_strength(card: Card, vira: Card, *, face_down: bool = False) -> int:
    """Retorna o valor numérico de força da carta na mão atual.

    - Carta encoberta (``face_down=True``): retorna ``-1`` (perde para qualquer carta aberta);
    - Manilha: retorna ``101..104`` (Ouros=101, Espadilha=102, Copas=103, Zap=104);
    - Carta comum: retorna ``0..9`` conforme ``RANK_ORDER`` (mesma face = empate/cangada).
    """
    if face_down:
        return -1
    if card.rank == get_manilha_rank(vira):
        return 100 + MANILHA_SUIT_ORDER[card.suit]
    return RANK_ORDER.index(card.rank)


def compare_cards(
    card_a: Card,
    card_b: Card,
    vira: Card,
    *,
    a_face_down: bool = False,
    b_face_down: bool = False,
) -> int:
    """Compara duas cartas retornando ``1`` (A vence), ``-1`` (B vence) ou ``0`` (empate)."""
    sa = card_strength(card_a, vira, face_down=a_face_down)
    sb = card_strength(card_b, vira, face_down=b_face_down)
    if sa > sb:
        return 1
    if sb > sa:
        return -1
    return 0


class Deck:
    """Baralho autoritativo de 40 cartas do Truco Paulista (sem 8, 9, 10 e Coringas)."""

    def __init__(self, rng: Optional[random.Random] = None) -> None:
        self._rng = rng or secrets.SystemRandom()
        self.cards: list[Card] = [Card(rank=r, suit=s) for r in RANK_ORDER for s in SUITS]

    def shuffle(self) -> None:
        """Embaralha as 40 cartas no servidor usando gerador seguro."""
        self._rng.shuffle(self.cards)

    def deal_hand(self, player_ids: list[str]) -> tuple[Card, dict[str, list[Card]]]:
        """Embaralha e distribui 3 cartas privadas para cada um dos 4 jogadores + 1 Vira."""
        if len(player_ids) != 4:
            raise ValueError("Uma mesa de Truco exige exatamente 4 jogadores.")
        self.shuffle()
        cursor = 0
        hands: dict[str, list[Card]] = {}
        for pid in player_ids:
            hands[pid] = self.cards[cursor : cursor + 3]
            cursor += 3
        vira = self.cards[cursor]
        return vira, hands
