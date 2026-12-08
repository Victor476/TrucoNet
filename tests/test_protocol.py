"""Testes unitários do protocolo JSON e schemas Pydantic (Issue #02)."""

from __future__ import annotations

import json
import pytest

from server.protocol.messages import (
    Envelope,
    MessageType,
    ProtocolParseError,
    SignalType,
    build_error_envelope,
    parse_envelope,
)
from server.protocol.payloads import (
    InterceptResultPayload,
    SecretSignalPayload,
    validate_envelope_payload,
)


def test_all_18_message_types_and_8_signal_types_roundtrip() -> None:
    assert len(MessageType) == 18
    assert {s.value for s in SignalType} == {
        "MANILHA_ZAP",
        "MANILHA_COPAS",
        "MANILHA_ESPADILHA",
        "MANILHA_OUROS",
        "HIGH_CARD_ACE",
        "HIGH_CARD_2",
        "HIGH_CARD_3",
        "WEAK_HAND",
    }

    for msg_type in MessageType:
        env = Envelope(type=msg_type, room_id="TRUC-04", player_id="P1", seq=1)
        parsed = parse_envelope(env.model_dump_json())
        assert parsed.type == msg_type
        assert parsed.room_id == "TRUC-04"
        assert parsed.player_id == "P1"
        assert parsed.seq == 1


def test_secret_signal_payload_validation_accepts_8_types_and_rejects_invalid() -> None:
    for sig in SignalType:
        env = parse_envelope({
            "type": "SECRET_SIGNAL",
            "room_id": "TRUC-04",
            "player_id": "P1",
            "payload": {"signal_type": sig.value},
        })
        validated = validate_envelope_payload(env)
        assert isinstance(validated, SecretSignalPayload)
        assert validated.signal_type == sig

    bad_env = parse_envelope({
        "type": "SECRET_SIGNAL",
        "room_id": "TRUC-04",
        "player_id": "P1",
        "payload": {"signal_type": "FOO_SIGNAL"},
    })
    with pytest.raises(ProtocolParseError) as exc_info:
        validate_envelope_payload(bad_env)
    assert exc_info.value.code == "INVALID_PAYLOAD"


def test_intercept_result_payload_validates_candidates() -> None:
    env = parse_envelope({
        "type": "INTERCEPT_RESULT",
        "room_id": "TRUC-04",
        "player_id": "P2",
        "seq": 45,
        "payload": {
            "window_id": "WIN-09",
            "intercepted": True,
            "exact_match": False,
            "elapsed_ms": 412,
            "candidates": ["MANILHA_ZAP", "MANILHA_COPAS", "HIGH_CARD_3", "WEAK_HAND"],
        },
    })
    validated = validate_envelope_payload(env)
    assert isinstance(validated, InterceptResultPayload)
    assert len(validated.candidates) == 4


def test_invalid_json_and_unknown_type_return_structured_protocol_error() -> None:
    with pytest.raises(ProtocolParseError) as bad_json:
        parse_envelope("{not valid json")
    assert bad_json.value.code == "INVALID_JSON"

    with pytest.raises(ProtocolParseError) as bad_type:
        parse_envelope(json.dumps({"type": "INVALID_TYPE", "player_id": "P1"}))
    assert bad_type.value.code == "INVALID_ENVELOPE"

    err_env = build_error_envelope(
        player_id="P1",
        code=bad_type.value.code,
        message=bad_type.value.message,
        room_id="TRUC-04",
        seq=9,
    )
    assert err_env.type == MessageType.ERROR
    assert err_env.payload["code"] == "INVALID_ENVELOPE"
