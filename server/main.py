"""Ponto de entrada do servidor autoritativo TrucoNet (FastAPI + WebSockets — Issues #05–#14).

Expõe:
- ``GET /health``: verificação de saúde do servidor e contadores ativos;
- ``WS /ws/{player_id}``: canal bidirecional JSON para matchmaking, jogo e heartbeat;
- ``/`` (arquivos estáticos): serve o cliente Web de ``client/`` quando disponível.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from server.core.audit import AuditLogger, audit_logger as default_audit_logger
from server.core.room import GameRoom, RoomStatus
from server.core.room_manager import RoomManager
from server.game.bot import BotManager
from server.game.engine import TrucoEngine
from server.game.models import GameRuleError
from server.network.connection_manager import ConnectionManager
from server.network.heartbeat import HeartbeatMonitor
from server.network.matchmaking import MatchmakingManager
from server.protocol.messages import (
    MessageType,
    ProtocolParseError,
    TrucoAction,
    build_error_envelope,
    parse_envelope,
)
from server.protocol.payloads import (
    JoinQueuePayload,
    PlayCardPayload,
    TrucoResponsePayload,
    validate_envelope_payload,
)


class TrucoNetAppState:
    """Agrupa os serviços principais e motores de partida da instância do servidor."""

    def __init__(self, audit: AuditLogger | None = None) -> None:
        self.audit = audit or default_audit_logger
        self.connections = ConnectionManager()
        self.room_manager = RoomManager(connections=self.connections, audit=self.audit)
        self.bot_manager = BotManager()
        self.engines: dict[str, TrucoEngine] = {}
        self.matchmaking = MatchmakingManager(
            room_manager=self.room_manager,
            connections=self.connections,
            bot_manager=self.bot_manager,
        )
        self.heartbeat = HeartbeatMonitor(
            room_manager=self.room_manager,
            connections=self.connections,
            bot_manager=self.bot_manager,
            on_reconnect_snapshot=self._send_reconnect_snapshot,
        )

    async def _send_reconnect_snapshot(self, room: GameRoom, player_id: str) -> None:
        engine = self.engines.get(room.room_id)
        if engine is not None:
            async with room.lock:
                await engine.send_private_snapshot(player_id)

    async def start_engine_for_room(self, room: GameRoom) -> TrucoEngine:
        """Cria e inicia o ``TrucoEngine`` de uma sala recém-formada."""
        engine = TrucoEngine(room=room)
        self.engines[room.room_id] = engine
        async with room.lock:
            await engine.start_new_hand()
        self._schedule_bot_if_needed(room, engine)
        return engine

    def _schedule_bot_if_needed(self, room: GameRoom, engine: TrucoEngine) -> None:
        if room.closed or room.status in (RoomStatus.MATCH_FINISHED, RoomStatus.FINISHED_WO, RoomStatus.PAUSED_RECONNECT):
            return

        if engine.bet_pending and engine.waiting_team is not None:
            for pid in room.player_ids:
                p = room.players[pid]
                if p.is_bot and p.team == engine.waiting_team:
                    async def _bot_truco_cb(bot_id: str, action: TrucoAction) -> None:
                        try:
                            await engine.respond_truco(bot_id, action)
                        except GameRuleError:
                            return
                        self._schedule_bot_if_needed(room, engine)

                    self.bot_manager.schedule_truco_response(
                        room=room,
                        bot_id=pid,
                        respond_handler=_bot_truco_cb,
                    )
                    return
            return

        if engine.mao_11_pending_team is not None:
            for pid in room.player_ids:
                p = room.players[pid]
                if p.is_bot and p.team == engine.mao_11_pending_team:
                    async def _bot_mao11_cb(bot_id: str, action: TrucoAction) -> None:
                        try:
                            await engine.respond_mao_11(bot_id, accept=(action == TrucoAction.ACCEPT))
                        except GameRuleError:
                            return
                        self._schedule_bot_if_needed(room, engine)

                    self.bot_manager.schedule_truco_response(
                        room=room,
                        bot_id=pid,
                        respond_handler=_bot_mao11_cb,
                    )
                    return
            return

        turn_pid = engine.current_turn_player_id
        if room.players[turn_pid].is_bot:
            hand_codes = (
                list(engine._hidden_slots[turn_pid].keys())
                if engine.mode.value == "MAO_DE_FERRO"
                else [c.code for c in engine.hands.get(turn_pid, [])]
            )

            async def _bot_play_cb(bot_id: str, card_code: str) -> None:
                try:
                    await engine.play_card(bot_id, card_code)
                except GameRuleError:
                    return
                self._schedule_bot_if_needed(room, engine)

            self.bot_manager.schedule_turn(
                room=room,
                bot_id=turn_pid,
                hand=hand_codes,
                play_handler=_bot_play_cb,
            )


def create_app(audit: AuditLogger | None = None) -> FastAPI:
    """Fábrica da aplicação FastAPI para facilitar testes isolados e deploy Docker."""
    state = TrucoNetAppState(audit=audit)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        state.heartbeat.start()
        try:
            yield
        finally:
            await state.heartbeat.stop()

    app = FastAPI(title="TrucoNet: Blefe & Sinal", version="0.3.0", lifespan=lifespan)
    app.state.truconet = state

    @app.get("/health")
    async def health() -> dict[str, object]:
        return {
            "status": "ok",
            "connected_players": state.connections.active_count,
            "active_rooms": state.room_manager.active_rooms_count,
        }

    @app.websocket("/ws/{player_id}")
    async def websocket_endpoint(websocket: WebSocket, player_id: str) -> None:
        await state.connections.connect(player_id, websocket, accept=True)
        state.heartbeat.register_activity(player_id)

        existing_room = state.room_manager.get_room_for_player(player_id)
        if existing_room is not None and player_id in existing_room.disconnected_players:
            await state.heartbeat.handle_reconnect(player_id)

        try:
            while True:
                raw_text = await websocket.receive_text()
                try:
                    envelope = parse_envelope(raw_text)
                    validated_payload = validate_envelope_payload(envelope)
                except ProtocolParseError as exc:
                    err_env = build_error_envelope(
                        player_id=player_id,
                        code=exc.code,
                        message=exc.message,
                        details=exc.details,
                    )
                    await state.connections.send_unicast(player_id, err_env)
                    continue

                if envelope.type == MessageType.PONG:
                    state.heartbeat.record_pong(player_id)
                    continue

                if envelope.type == MessageType.PING:
                    pong = parse_envelope({
                        "type": MessageType.PONG.value,
                        "room_id": envelope.room_id,
                        "player_id": "SERVER",
                        "seq": envelope.seq,
                        "payload": {},
                    })
                    await state.connections.send_unicast(player_id, pong)
                    continue

                if envelope.type == MessageType.JOIN_QUEUE:
                    assert isinstance(validated_payload, JoinQueuePayload)
                    new_room = await state.matchmaking.join_queue(
                        player_id=player_id,
                        nickname=validated_payload.nickname,
                        room_code=validated_payload.room_code,
                        fill_with_bots=validated_payload.fill_with_bots,
                    )
                    if new_room is not None:
                        await state.start_engine_for_room(new_room)
                    continue

                room = state.room_manager.get_room_for_player(player_id)
                if room is None:
                    err_env = build_error_envelope(
                        player_id=player_id,
                        code="NOT_IN_ROOM",
                        message="Entre em uma sala via JOIN_QUEUE antes de enviar ações de jogo.",
                    )
                    await state.connections.send_unicast(player_id, err_env)
                    continue

                engine = state.engines.get(room.room_id)
                if engine is None:
                    continue

                try:
                    if envelope.type == MessageType.PLAY_CARD:
                        assert isinstance(validated_payload, PlayCardPayload)
                        await room.process_locked(
                            engine.play_card,
                            player_id,
                            validated_payload.card,
                            face_down=validated_payload.face_down,
                        )
                        state._schedule_bot_if_needed(room, engine)
                    elif envelope.type == MessageType.TRUCO_REQUEST:
                        await room.process_locked(engine.request_truco, player_id)
                        state._schedule_bot_if_needed(room, engine)
                    elif envelope.type == MessageType.TRUCO_RESPONSE:
                        assert isinstance(validated_payload, TrucoResponsePayload)
                        await room.process_locked(
                            engine.respond_truco,
                            player_id,
                            validated_payload.action,
                        )
                        state._schedule_bot_if_needed(room, engine)
                except GameRuleError as exc:
                    err_env = build_error_envelope(
                        player_id=player_id,
                        code=exc.code,
                        message=exc.message,
                        room_id=room.room_id,
                        seq=room.current_seq,
                        details=exc.details,
                    )
                    await state.connections.send_unicast(player_id, err_env)
        except WebSocketDisconnect:
            state.connections.disconnect(player_id, websocket)
            await state.matchmaking.leave_queue(player_id)
            await state.heartbeat.handle_disconnect(player_id)

    client_dir = Path(__file__).resolve().parent.parent / "client"
    if client_dir.is_dir():
        app.mount("/", StaticFiles(directory=str(client_dir), html=True), name="client")

    return app


app = create_app()
