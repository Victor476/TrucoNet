"""Schemas Pydantic tipados para os payloads de cada tipo de mensagem do TrucoNet.

Complementa a Issue #02 fornecendo validação estrita por ``MessageType``.
"""

from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, ValidationError

from server.protocol.messages import (
    Envelope,
    MessageType,
    ProtocolParseError,
    SignalType,
    TrucoAction,
)


class JoinQueuePayload(BaseModel):
    """Payload enviado pelo cliente ao entrar na fila de matchmaking ou sala."""

    nickname: str = Field(min_length=1, max_length=20)
    room_code: Optional[str] = Field(default=None, max_length=16)
    fill_with_bots: bool = False


class PlayerInfo(BaseModel):
    """Representação pública de um jogador alocado na sala."""

    player_id: str
    nickname: str
    seat: int = Field(ge=0, le=3)
    team: Literal[1, 2]
    is_bot: bool = False


class RoomReadyPayload(BaseModel):
    """Broadcast enviado quando os 4 processos/bots formam uma mesa completa."""

    players: list[PlayerInfo] = Field(min_length=4, max_length=4)


class HandDealtPayload(BaseModel):
    """Payload unicast privado com a Vira, Manilhas e as 3 cartas do jogador."""

    mode: Literal["NORMAL", "MAO_DE_11", "MAO_DE_FERRO"] = "NORMAL"
    vira: str
    manilhas: list[str] = Field(default_factory=list)
    cards: list[str] = Field(min_length=3, max_length=3)
    partner_cards: Optional[list[str]] = None


class PlayCardPayload(BaseModel):
    """Payload enviado pelo cliente ao baixar uma carta na mesa."""

    card: str = Field(min_length=2, max_length=12)
    face_down: bool = False


class TableCardEntry(BaseModel):
    """Registro de uma carta já jogada no centro da mesa."""

    player_id: str
    card: str
    face_down: bool = False


class TableUpdatePayload(BaseModel):
    """Broadcast com o estado público atualizado da mesa (sem revelar mãos privadas)."""

    hand_number: int = Field(ge=1)
    trick_number: int = Field(ge=1, le=3)
    vira: str
    manilhas: list[str]
    current_turn: str
    table_cards: list[TableCardEntry] = Field(default_factory=list)
    hand_sizes: dict[str, int]
    score: dict[str, int]
    hand_value: int = Field(ge=1, le=12)


class SecretSignalPayload(BaseModel):
    """Payload enviado pelo emissor solicitando um dos 8 sinais secretos."""

    signal_type: SignalType


class SecretSignalDeliveredPayload(BaseModel):
    """Payload unicast entregue ao parceiro (nos 80% de sucesso)."""

    from_player: str
    signal_type: SignalType


class OpponentSignalAlertPayload(BaseModel):
    """Payload multicast seletivo enviado aos 2 adversários sem revelar o sinal."""

    window_id: str
    duration_ms: int = Field(ge=100)
    expires_at: str


class InterceptClickPayload(BaseModel):
    """Payload enviado por um adversário tentando interceptar na janela de 1.0s."""

    window_id: str = Field(min_length=1, max_length=32)


class InterceptResultPayload(BaseModel):
    """Payload unicast retornado ao interceptador (4 candidatos 90% ou 1 candidato 10%)."""

    window_id: str
    intercepted: bool
    exact_match: bool
    elapsed_ms: int = Field(ge=0)
    candidates: list[SignalType] = Field(default_factory=list)
    reason: Optional[str] = None


class ChatMessagePayload(BaseModel):
    """Payload enviado por um jogador para o chat público da mesa."""

    text: str = Field(min_length=1, max_length=140)


class ChatBroadcastPayload(BaseModel):
    """Payload broadcast entregue aos 4 jogadores da sala."""

    sender_id: str
    nickname: str
    text: str


class TrucoRequestPayload(BaseModel):
    """Payload de pedido/escalonamento de aposta (3, 6, 9, 12)."""

    proposed_value: Optional[Literal[3, 6, 9, 12]] = None
    current_value: Optional[int] = None
    requested_by_team: Optional[Literal[1, 2]] = None
    waiting_team: Optional[Literal[1, 2]] = None


class TrucoResponsePayload(BaseModel):
    """Payload de resposta a um pedido de Truco."""

    action: TrucoAction


class PlayerDisconnectedPayload(BaseModel):
    """Broadcast notificando queda de cliente e pausa de reconexão."""

    disconnected_player_id: str
    room_status: str
    timeout_seconds: int = Field(ge=0)


class ErrorPayload(BaseModel):
    """Payload padronizado de erro do protocolo."""

    code: str
    message: str
    details: Optional[dict[str, Any]] = None


PAYLOAD_SCHEMA_BY_TYPE: dict[MessageType, type[BaseModel]] = {
    MessageType.JOIN_QUEUE: JoinQueuePayload,
    MessageType.ROOM_READY: RoomReadyPayload,
    MessageType.HAND_DEALT: HandDealtPayload,
    MessageType.PLAY_CARD: PlayCardPayload,
    MessageType.TABLE_UPDATE: TableUpdatePayload,
    MessageType.SECRET_SIGNAL: SecretSignalPayload,
    MessageType.SECRET_SIGNAL_DELIVERED: SecretSignalDeliveredPayload,
    MessageType.OPPONENT_SIGNAL_ALERT: OpponentSignalAlertPayload,
    MessageType.INTERCEPT_CLICK: InterceptClickPayload,
    MessageType.INTERCEPT_RESULT: InterceptResultPayload,
    MessageType.CHAT_MESSAGE: ChatMessagePayload,
    MessageType.CHAT_BROADCAST: ChatBroadcastPayload,
    MessageType.TRUCO_REQUEST: TrucoRequestPayload,
    MessageType.TRUCO_RESPONSE: TrucoResponsePayload,
    MessageType.PLAYER_DISCONNECTED: PlayerDisconnectedPayload,
    MessageType.ERROR: ErrorPayload,
}


def validate_envelope_payload(envelope: Envelope) -> BaseModel | dict[str, Any]:
    """Valida ``envelope.payload`` contra o schema Pydantic correspondente ao ``type``.

    Para mensagens de controle sem payload obrigatório (``PING`` / ``PONG``), retorna
    o dicionário original. Em caso de violação, lança ``ProtocolParseError``.
    """
    schema = PAYLOAD_SCHEMA_BY_TYPE.get(envelope.type)
    if schema is None:
        return envelope.payload

    try:
        return schema.model_validate(envelope.payload)
    except ValidationError as exc:
        raise ProtocolParseError(
            code="INVALID_PAYLOAD",
            message=f"Payload inválido para mensagem do tipo {envelope.type.value}.",
            details={"errors": exc.errors(include_url=False)},
        ) from exc
