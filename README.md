# 🃏 TrucoNet: Blefe & Sinal

Aplicação distribuída multiplayer de **Truco Paulista (2 contra 2)** desenvolvida para a disciplina de **Sistemas Distribuídos** (Bacharelado em Ciência da Computação — UTFPR Câmpus Campo Mourão, Prof. Dr. Rodrigo Campiolo).

O projeto explora **arquitetura cliente-servidor autoritativa orientada a eventos**, combinando **três padrões distintos de entrega em rede** sobre WebSockets (TCP) — *Unicast*, *Multicast Seletivo* e *Broadcast* — além de controle de concorrência por sala (`asyncio.Lock`), relógio lógico monotônico (`seq`), detecção de falhas (*heartbeat* + reconexão em 30s) e auditoria estruturada de eventos.

---

## 👥 Equipe e Divisão de Responsabilidades (50% / 50%)

| Integrante | Escopo (Issues) | Responsabilidades Principais |
| :--- | :--- | :--- |
| **Victor Angelo** | `#01` a `#14` *(Grupos 1, 2 e 3)* | Infraestrutura, Protocolo JSON/Pydantic, Docker, Logs Estruturados (`events.jsonl`), Servidor WebSocket (`FastAPI`/`asyncio`), Salas Concorrentes (`asyncio.Lock`), Matchmaking 2v2, Heartbeat/Reconexão (30s), Bots e Motor Autoritativo do Truco. |
| **Guilherme Magan** | `#15` a `#28` *(Grupos 4, 5 e 6)* | Canais Assimétricos (8 Sinais Secretos + 20% de falha para o parceiro + Janela Relâmpago de `1.0s` 90%/10%), Chat Público com *Rate Limiting*, Serialização Concorrente, Cliente Web (Lobby/Mesa/HUD/Sinais/Chat), Testes de Concorrência, Simulador e Vídeo. |

A especificação completa das 28 issues está documentada em [`especificacao_completa_das_issues_truconet.md`](./especificacao_completa_das_issues_truconet.md) e o design completo do jogo em [`mini_gdd_truco_distribu_do.md`](./mini_gdd_truco_distribu_do.md).

---

## 🏗️ Arquitetura Distribuída

O sistema adota uma arquitetura **Cliente-Servidor Autoritativa Orientada a Eventos**:

* **Autoridade no Servidor:** Embaralhamento do baralho de 40 cartas (`secrets.SystemRandom`), validação de turnos, cálculo de Manilhas, escalonamento de apostas, rolagem de 20% de falha de sinal, temporização de `1.0s` e sorteio 90%/10% acontecem exclusivamente no servidor.
* **Isolamento de Salas e Concorrência:** Cada sala (`GameRoom`) possui um `asyncio.Lock` dedicado e um contador lógico monotônico (`seq`), serializando eventos simultâneos dentro da mesa sem bloquear outras salas ativas.
* **Visibilidade Assimétrica:**
  * **Unicast:** distribuição privada de cartas (`HAND_DEALT`), entrega do sinal secreto ao parceiro (`SECRET_SIGNAL_DELIVERED`) e resultado individual da interceptação (`INTERCEPT_RESULT`).
  * **Multicast Seletivo:** alerta relâmpago sem conteúdo enviado apenas aos dois adversários (`OPPONENT_SIGNAL_ALERT`).
  * **Broadcast:** formação da sala (`ROOM_READY`), estado público da mesa (`TABLE_UPDATE`), pedidos/respostas de Truco (`TRUCO_REQUEST` / `TRUCO_RESPONSE`), chat público (`CHAT_BROADCAST`) e avisos de desconexão (`PLAYER_DISCONNECTED`).

```mermaid
sequenceDiagram
    participant P1 as Jogador 1 (Dupla 1)
    participant S as Servidor Autoritativo (Lock + seq)
    participant P3 as Jogador 3 (Parceiro)
    participant P24 as Jogadores 2 e 4 (Adversários)

    P1->>S: SECRET_SIGNAL (ex: HIGH_CARD_3)
    Note over S: Valida cota (2/mão) e cooldown (6s)<br/>Rolagem autoritativa: 80% sucesso / 20% falha
    alt 80% Sucesso na entrega
        S-->>P3: [UNICAST] SECRET_SIGNAL_DELIVERED (HIGH_CARD_3)
    else 20% Falha para o parceiro
        Note over S: Não entrega ao parceiro (auditado em events.jsonl)
    end
    S-->>P24: [MULTICAST] OPPONENT_SIGNAL_ALERT (window_id, 1.0s)
    P24->>S: INTERCEPT_CLICK (window_id) <= 1.0s + 150ms
    Note over S: Lock da sala + sorteio 90% (4 opções) / 10% (1 opção exata)
    S-->>P24: [UNICAST] INTERCEPT_RESULT (candidates)
```

---

## 🔌 Interface de Serviço e Protocolo JSON

### Endpoints
* `GET /health` — Retorna status de saúde, total de conexões ativas e salas em andamento.
* `WS /ws/{player_id}` — Canal bidirecional WebSocket com troca de envelopes JSON.
* `GET /` — Serve os arquivos estáticos do cliente Web (`client/`).

### Envelope Padrão
Todas as mensagens trafegadas utilizam o envelope validado por Pydantic em `server/protocol/messages.py`:

```json
{
  "type": "TABLE_UPDATE",
  "room_id": "TRUC-04",
  "player_id": "SERVER",
  "seq": 14,
  "timestamp": "2026-12-07T23:32:15.200000+00:00",
  "payload": {}
}
```

### Principais Tipos de Mensagem (`MessageType`)

| Tipo | Direção | Entrega | Descrição |
| :--- | :--- | :--- | :--- |
| `JOIN_QUEUE` / `ROOM_READY` | Cliente ↔ Servidor | Multicast / Broadcast | Entra na fila pública, sala por código (`room_code`) ou com bots (`fill_with_bots`); inicia a mesa ao completar 4 vagas. |
| `HAND_DEALT` | Servidor → Cliente | Unicast | Envia *Vira*, *Manilhas* e exclusivamente as 3 cartas privadas do jogador (ou `HIDDEN_0..2` na Mão de Ferro). |
| `PLAY_CARD` / `TABLE_UPDATE` | Cliente ↔ Servidor | Broadcast | Valida turno e posse da carta; atualiza mesa, vazadas e placar para todos sem vazar mãos privadas. |
| `TRUCO_REQUEST` / `TRUCO_RESPONSE` | Cliente ↔ Servidor | Broadcast | Escalonamento de aposta (`3`, `6`, `9`, `12`) com trava de turno e respostas `ACCEPT`, `RAISE` ou `FOLD`. |
| `SECRET_SIGNAL` | Cliente → Servidor | Unicast | Solicita envio de um dos **8 sinais secretos**: `MANILHA_ZAP`, `MANILHA_COPAS`, `MANILHA_ESPADILHA`, `MANILHA_OUROS`, `HIGH_CARD_ACE`, `HIGH_CARD_2`, `HIGH_CARD_3` ou `WEAK_HAND`. |
| `SECRET_SIGNAL_DELIVERED` | Servidor → Parceiro | Unicast (80%) | Entrega o sinal real ao parceiro (em 20% dos casos falha para o parceiro). |
| `OPPONENT_SIGNAL_ALERT` | Servidor → Adversários | Multicast (100%) | Abre a janela relâmpago de `1.0s` para os adversários (mesmo quando o sinal falha para o parceiro). |
| `INTERCEPT_CLICK` / `INTERCEPT_RESULT` | Cliente ↔ Servidor | Unicast | Se dentro de `1.0s + 150ms`, retorna 4 candidatos (90%: 1 real + 3 ruídos) ou 1 candidato exato (10%). |
| `CHAT_MESSAGE` / `CHAT_BROADCAST` | Cliente ↔ Servidor | Broadcast | Chat público da mesa com limite de 140 caracteres e *rate limiting* (3 msgs / 5s). |
| `PING` / `PONG` / `PLAYER_DISCONNECTED` | Servidor ↔ Cliente | Unicast / Broadcast | Monitoramento de saúde (*heartbeat*), pausa `PAUSED_RECONNECT` por 30s e resolução por W.O. |

---

## 🔄 Fluxos Principais

1. **Matchmaking & Bots:** 4 jogadores são agrupados em sentido horário (`Dupla 1: assentos 0 e 2` | `Dupla 2: assentos 1 e 3`). Para testes individuais, `fill_with_bots: true` preenche as vagas livres automaticamente.
2. **Rodadas, Cangada & Apostas:** Melhor de 3 vazadas por mão, com regras oficiais de empate (*cangada*), escalonamento de Truco (`3/6/9/12`), **Mão de 11** (visão das cartas do parceiro + decisão aceitar/correr) e **Mão de Ferro** (`11 x 11` com cartas mascaradas no servidor até o descarte).
3. **Sinais Secretos & Interceptação (`1.0s`):** 8 sinais disponíveis (máx. 2/mão, cooldown 6s), 20% de chance de falha de entrega ao parceiro e alerta garantido de `1.0s` aos adversários com sorteio autoritativo 90%/10%.
4. **Tolerância a Falhas (*Heartbeat*):** Quedas de conexão pausam a sala por `30s` (`PAUSED_RECONNECT`). Ao reconectar no prazo com o mesmo `player_id`, o jogador recebe o snapshot privado atualizado e a partida é retomada; após o timeout, declara-se W.O.

---

## 🛠️ Tecnologias Utilizadas

* **Backend:** Python 3.11+, `FastAPI`, `Uvicorn`, `websockets`, `Pydantic v2`, `asyncio`
* **Frontend (em desenvolvimento no Grupo 5):** HTML5, CSS3, JavaScript (ES Modules + WebSocket nativo)
* **Testes:** `pytest`, `pytest-asyncio`
* **Orquestração & Auditoria:** `Docker`, `Docker Compose`, logs JSON Lines (`logs/events.jsonl`)

---

## 📂 Estrutura do Projeto

```text
TrucoNet/
├── client/                  # Cliente Web (HTML5/CSS/JS)
├── logs/                    # Logs estruturados de auditoria (events.jsonl)
├── scripts/                 # Scripts de demonstração e simulação multi-cliente
├── server/
│   ├── core/                # audit.py, room.py (Lock + seq), room_manager.py
│   ├── game/                # models.py, deck.py, engine.py, bot.py
│   ├── network/             # connection_manager.py, matchmaking.py, heartbeat.py
│   ├── protocol/            # messages.py, payloads.py (Pydantic)
│   └── main.py              # Aplicação FastAPI + endpoint WebSocket
├── tests/                   # Suíte pytest / pytest-asyncio
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 🚀 Como Executar

### Opção 1: Execução Local (Python 3.11+)

```powershell
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Subir o servidor FastAPI / WebSocket na porta 8000
uvicorn server.main:app --host 0.0.0.0 --port 8000 --reload
```

Verifique o servidor em `http://localhost:8000/health` (deve retornar `{"status": "ok", ...}`).

### Opção 2: Execução com Docker Compose

```powershell
docker compose up --build
```

Variáveis de ambiente configuráveis em `docker-compose.yml`:
* `INTERCEPT_WINDOW_MS=1000`
* `INTERCEPT_GRACE_MS=150`
* `RECONNECT_TIMEOUT_S=30`
* `LOG_PATH=/app/logs/events.jsonl`

### Executar a Suíte de Testes Automatizados

```powershell
.\.venv\Scripts\pytest.exe -v
```
