"""Testes automatizados do Grupo 3 (Issues #10, #11, #12, #13 e #14)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import random
from typing import Any

import pytest

from server.core.audit import AuditLogger
from server.core.room import GameRoom, RoomPlayer, RoomStatus
from server.core.room_manager import RoomManager
from server.game.deck import (
    Deck,
    card_strength,
    compare_cards,
    get_manilha_rank,
    get_manilhas,
)
from server.game.engine import TrucoEngine, resolve_hand_winner
from server.game.models import Card, GameRuleError, HandMode
from server.network.connection_manager import ConnectionManager
from server.protocol.messages import TrucoAction


class FakeWebSocket:
    def __init__(self) -> None:
        self.sent_raw: list[str] = []

    async def accept(self) -> None:
        return None

    async def send_text(self, data: str) -> None:
        self.sent_raw.append(data)

    async def close(self, code: int = 1000) -> None:
        return None

    @property
    def sent_json(self) -> list[dict[str, Any]]:
        return [json.loads(raw) for raw in self.sent_raw]


async def setup_room(tmp_path: Path) -> tuple[GameRoom, dict[str, FakeWebSocket]]:
    cm = ConnectionManager()
    audit = AuditLogger(log_path=tmp_path / "events.jsonl", enable_console=False)
    rm = RoomManager(connections=cm, audit=audit)
    sockets = {f"P{i}": FakeWebSocket() for i in range(1, 5)}
    for pid, ws in sockets.items():
        await cm.connect(pid, ws)
    players = [
        RoomPlayer("P1", "Victor", 0, 1),
        RoomPlayer("P2", "Ana", 1, 2),
        RoomPlayer("P3", "Gui", 2, 1),
        RoomPlayer("P4", "Bia", 3, 2),
    ]
    room = rm.create_room(players=players, room_id="TRUC-ENG")
    return room, sockets


def test_issue10_deck_40_cards_vira_manilhas_and_wrap_around() -> None:
    deck = Deck(rng=random.Random(123))
    assert len(deck.cards) == 40
    assert len({c.code for c in deck.cards}) == 40

    # Vira 7S -> Manilhas Q (QC > QH > QS > QD)
    vira_7 = Card.from_code("7S")
    assert get_manilha_rank(vira_7) == "Q"
    assert get_manilhas(vira_7) == ["QC", "QH", "QS", "QD"]
    assert card_strength(Card.from_code("QC"), vira_7) > card_strength(Card.from_code("QH"), vira_7)
    assert card_strength(Card.from_code("QD"), vira_7) > card_strength(Card.from_code("3C"), vira_7)
    assert compare_cards(Card.from_code("3H"), Card.from_code("3D"), vira_7) == 0
    assert card_strength(Card.from_code("QC"), vira_7, face_down=True) == -1

    # Wrap-around: Vira 3H -> Manilhas 4 (4C > 4H > 4S > 4D)
    vira_3 = Card.from_code("3H")
    assert get_manilha_rank(vira_3) == "4"
    assert get_manilhas(vira_3) == ["4C", "4H", "4S", "4D"]


def test_issue12_resolve_hand_winner_all_cangada_cases() -> None:
    assert resolve_hand_winner([1, 1]) == 1
    assert resolve_hand_winner([2, 2]) == 2
    assert resolve_hand_winner([1, 2, 1]) == 1
    assert resolve_hand_winner([1, 2, 2]) == 2
    assert resolve_hand_winner([None, 2]) == 2
    assert resolve_hand_winner([1, None]) == 1
    assert resolve_hand_winner([2, 1, None]) == 2
    assert resolve_hand_winner([None, None, 1]) == 1
    assert resolve_hand_winner([None, None, None]) is None


@pytest.mark.asyncio
async def test_issue11_unicast_hand_dealt_and_turn_validation(tmp_path: Path) -> None:
    room, sockets = await setup_room(tmp_path)
    engine = TrucoEngine(room=room, rng=random.Random(7), auto_advance_hand=False)
    await engine.start_new_hand()

    # Cada jogador recebe EXATAMENTE 1 HAND_DEALT com suas próprias 3 cartas (sem repetição global)
    all_dealt: list[str] = []
    for pid, ws in sockets.items():
        dealt = [m for m in ws.sent_json if m["type"] == "HAND_DEALT"]
        assert len(dealt) == 1
        assert len(dealt[0]["payload"]["cards"]) == 3
        all_dealt.extend(dealt[0]["payload"]["cards"])
    assert len(set(all_dealt)) == 12

    # P2 tentando jogar no turno de P1 -> NOT_YOUR_TURN
    with pytest.raises(GameRuleError) as turn_err:
        await engine.play_card("P2", engine.hands["P2"][0].code)
    assert turn_err.value.code == "NOT_YOUR_TURN"

    # P1 tentando jogar carta que não possui -> INVALID_CARD
    with pytest.raises(GameRuleError) as card_err:
        await engine.play_card("P1", engine.hands["P2"][0].code)
    assert card_err.value.code == "INVALID_CARD"

    # P1 joga carta válida -> turno passa para P2 e TABLE_UPDATE não vaza mãos
    first_card = engine.hands["P1"][0].code
    update = await engine.play_card("P1", first_card)
    assert update["current_turn"] == "P2"
    assert update["hand_sizes"] == {"P1": 2, "P2": 3, "P3": 3, "P4": 3}
    assert "hands" not in update


@pytest.mark.asyncio
async def test_issue12_trick_resolution_and_match_finished_at_12(tmp_path: Path) -> None:
    room, _sockets = await setup_room(tmp_path)
    engine = TrucoEngine(room=room, rng=random.Random(9), auto_advance_hand=False)
    engine.score = {1: 11, 2: 0}
    # Força modo normal com placar 10x0 + hand_value 3 para testar chegada a 12 pontos
    engine.score = {1: 10, 2: 0}
    await engine.start_new_hand()
    engine.hand_value = 3

    # Injeta mãos determinísticas (Vira = 7S -> Manilha = Q)
    engine.vira = Card.from_code("7S")
    engine.manilhas = get_manilhas(engine.vira)
    engine.hands = {
        "P1": [Card.from_code("QC"), Card.from_code("QH"), Card.from_code("4D")],
        "P2": [Card.from_code("4S"), Card.from_code("5S"), Card.from_code("6S")],
        "P3": [Card.from_code("4H"), Card.from_code("5H"), Card.from_code("6H")],
        "P4": [Card.from_code("4C"), Card.from_code("5C"), Card.from_code("6C")],
    }

    # Rodada 1: Dupla 1 vence com Zap (QC)
    await engine.play_card("P1", "QC")
    await engine.play_card("P2", "4S")
    await engine.play_card("P3", "4H")
    await engine.play_card("P4", "4C")
    assert engine.trick_winners == [1]

    # Rodada 2: Dupla 1 vence com Copas (QH) -> fecha 2-0, soma +3 -> 12 pts (MATCH_FINISHED)
    await engine.play_card("P1", "QH")
    await engine.play_card("P2", "5S")
    await engine.play_card("P3", "5H")
    await engine.play_card("P4", "5C")

    assert engine.score[1] == 12
    assert room.status == RoomStatus.MATCH_FINISHED
    assert room.winner_team == 1

    with pytest.raises(GameRuleError) as fin_err:
        await engine.play_card("P1", "4D")
    assert fin_err.value.code == "MATCH_FINISHED"


@pytest.mark.asyncio
async def test_issue13_truco_escalation_consecutive_block_and_race(tmp_path: Path) -> None:
    room, _sockets = await setup_room(tmp_path)
    engine = TrucoEngine(room=room, rng=random.Random(11), auto_advance_hand=False)
    await engine.start_new_hand()

    # P1 (Dupla 1) pede Truco -> 3 pts, aguarda Dupla 2
    req = await engine.request_truco("P1")
    assert req["proposed_value"] == 3
    assert room.status == RoomStatus.BET_PENDING

    # PLAY_CARD bloqueado enquanto aposta pendente
    with pytest.raises(GameRuleError) as play_blocked:
        await engine.play_card("P1", engine.hands["P1"][0].code)
    assert play_blocked.value.code == "BET_PENDING"

    # P2 (Dupla 2) aumenta para Seis (6) -> aguarda Dupla 1
    req6 = await engine.respond_truco("P2", TrucoAction.RAISE)
    assert req6["proposed_value"] == 6
    assert engine.waiting_team == 1

    # Corrida simultânea: P1 aceita e P3 corre ao mesmo tempo sob o lock da sala -> só 1 vence!
    async def safe_respond(pid: str, action: TrucoAction) -> str:
        try:
            await room.process_locked(engine.respond_truco, pid, action)
            return "OK"
        except GameRuleError as exc:
            return exc.code

    r1, r2 = await asyncio.gather(
        safe_respond("P1", TrucoAction.ACCEPT),
        safe_respond("P3", TrucoAction.FOLD),
    )
    assert sorted([r1, r2]) == ["BET_ALREADY_RESOLVED", "OK"]

    # Se P1 ganhou a corrida com ACCEPT, hand_value == 6 e Dupla 2 não pode aumentar 2x seguidas
    if engine.hand_value == 6:
        assert engine.last_raiser_team == 2
        with pytest.raises(GameRuleError) as consec_err:
            await engine.request_truco("P2")
        assert consec_err.value.code == "CANNOT_RAISE_CONSECUTIVELY"


@pytest.mark.asyncio
async def test_issue14_mao_de_11_and_mao_de_ferro(tmp_path: Path) -> None:
    room, sockets = await setup_room(tmp_path)
    engine = TrucoEngine(room=room, rng=random.Random(21), auto_advance_hand=False)

    # 1. Mão de 11 (11 x 8)
    engine.score = {1: 11, 2: 8}
    await engine.start_new_hand()
    assert engine.mode == HandMode.MAO_DE_11
    assert engine.mao_11_pending_team == 1

    # Apenas Dupla 1 (P1 e P3) recebe partner_cards; P2 e P4 recebem None
    p1_dealt = [m for m in sockets["P1"].sent_json if m["type"] == "HAND_DEALT"][-1]["payload"]
    p2_dealt = [m for m in sockets["P2"].sent_json if m["type"] == "HAND_DEALT"][-1]["payload"]
    assert p1_dealt["partner_cards"] is not None and len(p1_dealt["partner_cards"]) == 3
    assert p2_dealt["partner_cards"] is None

    # Truco é proibido na Mão de 11
    with pytest.raises(GameRuleError) as truco_err:
        await engine.request_truco("P1")
    assert truco_err.value.code == "TRUCO_FORBIDDEN_IN_SPECIAL_HAND"

    # Dupla 1 corre da Mão de 11 -> Dupla 2 ganha +1 ponto (vai para 9)
    await engine.respond_mao_11("P1", accept=False)
    assert engine.score == {1: 11, 2: 9}

    # 2. Mão de Ferro (11 x 11)
    engine.score = {1: 11, 2: 11}
    await engine.start_new_hand()
    assert engine.mode == HandMode.MAO_DE_FERRO

    # Clientes recebem apenas slots mascarados HIDDEN_0..2
    p1_ferro = [m for m in sockets["P1"].sent_json if m["type"] == "HAND_DEALT"][-1]["payload"]
    assert p1_ferro["cards"] == ["HIDDEN_0", "HIDDEN_1", "HIDDEN_2"]
    assert p1_ferro["partner_cards"] is None

    # Ao jogar HIDDEN_0, o servidor revela a carta real na mesa
    starter = engine.current_turn_player_id
    expected_real = engine._hidden_slots[starter]["HIDDEN_0"].code
    upd = await engine.play_card(starter, "HIDDEN_0")
    assert upd["table_cards"][0]["card"] == expected_real
