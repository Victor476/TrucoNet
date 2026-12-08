"""Modelos de domínio do motor autoritativo de Truco Paulista (Issues #10–#14)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional


class HandMode(str, Enum):
    """Modalidade da mão atual conforme o placar das duplas."""

    NORMAL = "NORMAL"
    MAO_DE_11 = "MAO_DE_11"
    MAO_DE_FERRO = "MAO_DE_FERRO"


@dataclass(frozen=True)
class Card:
    """Carta imutável do baralho sujo de 40 cartas do Truco Paulista.

    Código padronizado: ``<rank><suit>`` onde ``rank`` pertence a
    ``4, 5, 6, 7, Q, J, K, A, 2, 3`` e ``suit`` pertence a ``D, S, H, C``.
    """

    rank: str
    suit: str

    @property
    def code(self) -> str:
        return f"{self.rank}{self.suit}"

    @classmethod
    def from_code(cls, code: str) -> "Card":
        cleaned = code.strip().upper()
        if len(cleaned) != 2:
            raise ValueError(f"Código de carta inválido: {code!r}")
        return cls(rank=cleaned[0], suit=cleaned[1])


@dataclass(frozen=True)
class PlayedCard:
    """Registro de uma carta baixada na vazada atual."""

    player_id: str
    team: int
    card: Card
    face_down: bool = False

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "player_id": self.player_id,
            "card": "FACE_DOWN" if self.face_down else self.card.code,
            "face_down": self.face_down,
        }


class GameRuleError(Exception):
    """Exceção de domínio lançada quando uma ação viola as regras do Truco."""

    def __init__(self, code: str, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details: dict[str, Any] = details or {}
