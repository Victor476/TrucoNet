"""Contrato do envelope padrão de mensagens JSON do protocolo TrucoNet.

Implementa parte da Issue #02:
- Enumeração completa dos 18 tipos de mensagem (`MessageType`);
- Enumeração dos 8 tipos de sinal secreto (`SignalType`);
- Modelo Pydantic `Envelope` com número de sequência lógico (`seq`) e timestamp UTC;
- Helpers de parsing seguro que convertem erros de validação em envelopes `ERROR`.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
import json
from typing import Any, Optional

from pydantic import BaseModel, Field, ValidationError


class MessageType(str, Enum):
    """Tipos oficiais de mensagens trafegadas sobre WebSocket no TrucoNet."""

    JOIN_QUEUE = "JOIN_QUEUE"
    ROOM_READY = "ROOM_READY"
    HAND_DEALT = "HAND_DEALT"
    PLAY_CARD = "PLAY_CARD"
    TABLE_UPDATE = "TABLE_UPDATE"
    SECRET_SIGNAL = "SECRET_SIGNAL"
    SECRET_SIGNAL_DELIVERED = "SECRET_SIGNAL_DELIVERED"
    OPPONENT_SIGNAL_ALERT = "OPPONENT_SIGNAL_ALERT"
    INTERCEPT_CLICK = "INTERCEPT_CLICK"
    INTERCEPT_RESULT = "INTERCEPT_RESULT"
    CHAT_MESSAGE = "CHAT_MESSAGE"
    CHAT_BROADCAST = "CHAT_BROADCAST"
    TRUCO_REQUEST = "TRUCO_REQUEST"
    TRUCO_RESPONSE = "TRUCO_RESPONSE"
    PLAYER_DISCONNECTED = "PLAYER_DISCONNECTED"
    PING = "PING"
    PONG = "PONG"
    ERROR = "ERROR"


class SignalType(str, Enum):
    """Os 8 tipos oficiais de sinais secretos da dupla."""

    MANILHA_ZAP = "MANILHA_ZAP"
    MANILHA_COPAS = "MANILHA_COPAS"
    MANILHA_ESPADILHA = "MANILHA_ESPADILHA"
    MANILHA_OUROS = "MANILHA_OUROS"
    HIGH_CARD_ACE = "HIGH_CARD_ACE"
    HIGH_CARD_2 = "HIGH_CARD_2"
    HIGH_CARD_3 = "HIGH_CARD_3"
    WEAK_HAND = "WEAK_HAND"


class TrucoAction(str, Enum):
    """Respostas válidas para um pedido de aumento de aposta de Truco."""

    ACCEPT = "ACCEPT"
    RAISE = "RAISE"
    FOLD = "FOLD"


def utc_now_iso() -> str:
    """Retorna o timestamp atual em UTC no formato ISO-8601."""
    return datetime.now(timezone.utc).isoformat()


class Envelope(BaseModel):
    """Envelope JSON padronizado para toda comunicação cliente-servidor.

    O campo ``seq`` atua como relógio lógico monotônico por sala para garantir
    ordenação determinística de eventos concorrentes e auditoria.
    """

    type: MessageType
    room_id: Optional[str] = None
    player_id: str = Field(min_length=1, max_length=64)
    seq: int = Field(default=0, ge=0)
    timestamp: str = Field(default_factory=utc_now_iso)
    payload: dict[str, Any] = Field(default_factory=dict)


class ProtocolParseError(Exception):
    """Erro estruturado disparado quando uma mensagem JSON viola o protocolo."""

    def __init__(self, code: str, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details: dict[str, Any] = details or {}


def build_error_envelope(
    *,
    player_id: str,
    code: str,
    message: str,
    room_id: Optional[str] = None,
    seq: int = 0,
    details: Optional[dict[str, Any]] = None,
) -> Envelope:
    """Constrói um envelope padronizado de erro (`MessageType.ERROR`)."""
    payload: dict[str, Any] = {"code": code, "message": message}
    if details:
        payload["details"] = details
    return Envelope(
        type=MessageType.ERROR,
        room_id=room_id,
        player_id=player_id,
        seq=seq,
        payload=payload,
    )


def parse_envelope(raw: str | bytes | dict[str, Any]) -> Envelope:
    """Deserializa e valida um envelope JSON recebido pela rede.

    Lança ``ProtocolParseError`` em caso de JSON inválido ou violação de schema,
    permitindo que o servidor responda com ``ERROR`` sem encerrar o processo.
    """
    if isinstance(raw, (str, bytes)):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ProtocolParseError(
                code="INVALID_JSON",
                message="Payload não é um JSON válido.",
                details={"pos": exc.pos, "reason": exc.msg},
            ) from exc
    elif isinstance(raw, dict):
        data = raw
    else:
        raise ProtocolParseError(
            code="INVALID_MESSAGE_FORMAT",
            message="Mensagem deve ser um objeto JSON.",
        )

    if not isinstance(data, dict):
        raise ProtocolParseError(
            code="INVALID_MESSAGE_FORMAT",
            message="Raiz da mensagem JSON deve ser um objeto.",
        )

    try:
        return Envelope.model_validate(data)
    except ValidationError as exc:
        raise ProtocolParseError(
            code="INVALID_ENVELOPE",
            message="Envelope violou o contrato do protocolo TrucoNet.",
            details={"errors": exc.errors(include_url=False)},
        ) from exc
