# 📋 Especificação Completa e Exaustiva das Issues — TrucoNet: Blefe & Sinal

**Projeto:** *TrucoNet: Blefe & Sinal* — Jogo de Cartas Multiplayer Distribuído (2v2) com Canais Assimétricos  
**Disciplina:** Sistemas Distribuídos (UTFPR — Câmpus Campo Mourão — DACOM)  
**Docente Responsável:** Prof. Dr. Rodrigo Campiolo  
**Arquitetura:** Cliente-Servidor Autoritativo Orientado a Eventos (WebSockets/TCP + Protocolo JSON)  
**Stack Tecnológica:** Python 3.11+ (`asyncio`, `FastAPI`, `websockets`, `pydantic`, `pytest-asyncio`) | Cliente Web (`HTML5`, `CSS3`, `JS` ES Modules) | `Docker` / `Docker Compose`  
**Equipe Responsável (Dupla — Divisão Balanceada 50%/50%):**
* **Victor Angelo (Issues #01 a #14 — Grupos 1, 2 e 3):** Infraestrutura, Protocolo JSON/Pydantic, Docker, Logs de Auditoria, Servidor WebSocket, Salas Concorrentes (`asyncio.Lock`), Matchmaking, Heartbeat/Reconexão, Bots e Motor Autoritativo do Truco (14 Issues — 48 SP).
* **Guilherme Magan (Issues #15 a #28 — Grupos 4, 5 e 6):** Canais Assimétricos (8 Sinais Secretos + 20% Falha + Janela `1.0s` 90%/10%), Chat Público, Serialização Concorrente, Cliente Web (Lobby, Mesa/HUD, Controles, Sinais e Chat), Testes `pytest-asyncio`, Simulador, `README.md` e Apresentação (14 Issues — 53 SP).

---

## 🏛️ Os 15 Princípios Fundamentais para Criação e Estruturação de Issues
Criar uma issue bem estruturada é a garantia de entrega sem ambiguidades e com reprodutibilidade técnica absoluta. Cada issue deste projeto segue rigorosamente o padrão das 15 características fundamentais:

1. **Título Claro e Conciso com Prefixo:**
   - Sintaxe padronizada: `### **Issue #XX: [Prefixo] Ação e Escopo**`.
   - Prefixos padronizados: `[Infraestrutura]`, `[Ambiente]`, `[Backend]`, `[Frontend]` e `[Documentação]`.

2. **História de Usuário (User Story):**
   - Define o valor e propósito de negócio em formato de citação:
   > **Como** [persona],
   > **eu quero** [funcionalidade/ação],
   > **para que** [benefício/valor mensurável].

3. **Critérios de Aceitação (AC - Gherkin):**
   - Condições de aprovação verificáveis escritas na sintaxe BDD/Gherkin:
   * **Dado que** [contexto inicial], **quando** [ação executada], **então** [resultado técnico esperado].

4. **Exemplo de Requisição (Código/Payload/CLI):**
   - Trecho executável de comando de terminal, payload JSON do protocolo WebSocket, classe Python (`asyncio`/Pydantic), código JS do cliente ou arquivo Docker com dados reais de teste.

5. **Exemplo de Resposta (Saída esperada / Log de Terminal):**
   - Saída esperada no log estruturado do servidor, payload JSON de resposta (*unicast*, *multicast seletivo* ou *broadcast*), resultado de teste `pytest` ou resposta HTTP/WS comprovando sucesso ou tratamento formal de exceções.

6. **Componentes Envolvidos:**
   - Mapeamento exato de arquivos de servidor (`server/`), cliente (`client/`), testes (`tests/`), scripts (`scripts/`) ou configurações (`docker-compose.yml`, `README.md`) afetadas.

7. **Considerações Técnicas e Arquitetura:**
   - Justificativa arquitetural de Sistemas Distribuídos (autoridade do servidor, serialização de eventos, ordenação lógica `seq`, prevenção de *race conditions*, isolamento de visibilidade, *rate limiting*, *heartbeat*) e vínculos com o Mini GDD e requisitos da disciplina.

8. **Mockups ou Referências Visuais:**
   - Diagramas ASCII de rede/sequência, estados de partida, layouts de mesa/HUD ou tabelas de roteamento de mensagens (quando não aplicável, marcado explicitamente como N/A).

9. **Dependências e Bloqueios:**
   - **Depende de:** Issues que devem estar concluídas previamente.
   - **Bloqueia:** Issues subsequentes que aguardam esta entrega.

10. **Como Testar (Plano de Teste Passo a Passo):**
    - Roteiro sequencial de validação para o desenvolvedor ou revisor executar via terminal, `pytest`, Docker ou navegador com múltiplas abas para comprovar o funcionamento.

11. **Definição de Pronto (Definition of Done - DoD):**
    - Critérios de qualidade técnica (tipagem estática Python/Pydantic, docstrings explicando mecanismos de SD, ausência de condições de corrida, commits rastreáveis no GitHub e zero regressões).

12. **Prioridade e Severidade:**
    - Prioridade de negócio/projeto (Alta, Média, Baixa) e Severidade técnica (Crítica, Alta, Média).

13. **Etiquetas (Labels):**
    - Tags de categorização para filtros no repositório (`backend`, `frontend`, `infraestrutura`, `ambiente`, `documentacao`, `websockets`, `concorrencia`, `victor-angelo`, `guilherme-magan`, etc.).

14. **Documentação Relacionada:**
    - Vínculos diretos com os Requisitos Funcionais (RF01 a RF15), Requisitos Não Funcionais (RNF01 a RNF08), Seções do Mini GDD (`mini_gdd_truco_distribu_do.md`) e Diretrizes da Disciplina (`Aplicacao Distribuida.pdf` e `Trabalho.md`).

15. **Estimativa:**
    - Complexidade avaliada em T-Shirt Size (S, M, L) e Story Points (1, 2, 3, 5, 8).

---

## 🎯 Matriz de Requisitos do Sistema (Mini GDD & Requisitos de Sistemas Distribuídos)

### Requisitos Funcionais (RF)
* **RF01 - Emparelhamento e Formação de Salas (2v2):** Fila de matchmaking (`JOIN_QUEUE`) que agrupa 4 clientes em uma sala (`ROOM_READY`) divididos em 2 duplas (`Dupla 1: J1+J3`, `Dupla 2: J2+J4`), com suporte a múltiplas salas concorrentes.
* **RF02 - Suporte a Bots para Testes Individuais:** Possibilidade de preencher vagas livres de uma sala com bots automatizados simples para testes rápidos e validação sem exigir 4 humanos simultâneos.
* **RF03 - Baralho Autoritativo, Vira e Manilhas:** Embaralhamento no servidor de baralho de 40 cartas, definição da carta *Vira* e cálculo dinâmico das 4 Manilhas (`Zap ♣ > Copas ♥ > Espadilha ♠ > Ouros ♦`).
* **RF04 - Distribuição Privada Unicast (`HAND_DEALT`):** Envio individualizado das 3 cartas de cada jogador exclusivamente para a sua própria conexão WebSocket, impedindo vazamento das mãos alheias.
* **RF05 - Turnos e Resolução de Vazadas (Melhor de 3):** Validação estrita de turno em sentido horário (`PLAY_CARD`), broadcast do estado da mesa (`TABLE_UPDATE`), comparação de força das cartas, tratamento de empates (*cangada*) e contabilização de pontos até 12.
* **RF06 - Escalonamento de Apostas (Truco / 6 / 9 / 12):** Pedidos de aumento de aposta (`TRUCO_REQUEST`) com bloqueio temporário de jogadas até a resposta da dupla adversária (`Aceitar`, `Aumentar` ou `Correr`).
* **RF07 - Regras de Mão de 10/11 e Mão de Ferro:** Suporte às regras especiais quando uma ou ambas as duplas atingem 11 pontos (visão da mão do parceiro na Mão de 11 e cartas cobertas na Mão de Ferro).
* **RF08 - Sinais Secretos da Dupla (8 Tipos):** Emissão assíncrona de 8 sinais exclusivos (`MANILHA_ZAP`, `MANILHA_COPAS`, `MANILHA_ESPADILHA`, `MANILHA_OUROS`, `HIGH_CARD_ACE`, `HIGH_CARD_2`, `HIGH_CARD_3`, `WEAK_HAND`) com limite de 2 sinais/mão por jogador e *cooldown* de 6 segundos.
* **RF09 - Roteamento Assimétrico com Falha Probabilística (20%):** Entrega do conteúdo exato do sinal ao parceiro em **80%** dos casos (`SECRET_SIGNAL_DELIVERED`) e **falha de entrega ao parceiro em 20%** dos casos; em **100%** dos envios (mesmo quando falha para o parceiro), os dois adversários recebem o alerta relâmpago (`OPPONENT_SIGNAL_ALERT`) e podem interceptar o sinal.
* **RF10 - Janela Relâmpago de Interceptação (`1.0s`) e Ruído Probabilístico:** Janela crítica de `1.0s` (+ tolerância configurável de rede, ex.: `150ms`) para clique/tecla `Space` (`INTERCEPT_CLICK`). Sucesso retorna `candidates` com **4 opções (1 real + 3 falsas)** em 90% dos casos ou **1 opção (100% real)** em 10% dos casos (`INTERCEPT_RESULT`).
* **RF11 - Chat Público da Mesa (Broadcast Aberto):** Envio de mensagens livres visíveis aos 4 jogadores da sala (`CHAT_MESSAGE` / `CHAT_BROADCAST`) com *rate limiting* (máx. 3 msgs a cada 5s e 140 caracteres).
* **RF12 - Interface Web Top-Down da Mesa e HUD:** Exibição clara de sala, placar, valor da mão, Vira/Manilhas, cartas privadas, cartas na mesa, painel de chat, botões de sinais secretos e alerta relâmpago de interceptação.
* **RF13 - Controles via Mouse e Atalhos de Teclado:** Suporte simultâneo a cliques na UI e atalhos (`1/2/3` cartas, `T` Truco, `Y/N` responder aposta, `Alt+1..8` sinais secretos, `Space` interceptar, `Enter` chat).
* **RF14 - Detecção de Falhas e Reconexão (`Heartbeat`):** Monitoramento periódico *ping/pong*, transição da sala para `PAUSED_RECONNECT` por 30 segundos em caso de queda de cliente e encerramento consistente (W.O.) após timeout.
* **RF15 - Auditoria de Eventos Distribuídos:** Registro estruturado em JSON (`seq`, `timestamp`, `room_id`, `type`, destinatários) de todas as ações e eventos críticos para demonstração e depuração.

### Requisitos Não Funcionais (RNF)
* **RNF01 - Comunicação entre Processos (Requisito Disciplina):** Uso real de WebSockets sobre TCP com protocolo JSON documentado combinando *unicast*, *multicast seletivo* e *broadcast*.
* **RNF02 - Controle de Concorrência e Atomicidade:** Serialização de eventos por sala via `asyncio.Lock` e número de sequência lógico (`seq`), prevenindo condições de corrida na janela de `1.0s`, apostas e jogadas simultâneas.
* **RNF03 - Autoridade e Segurança de Estado no Servidor:** Nenhuma regra de baralho, sorteio 90%/10%, validação de turno ou relógio de expiração de `1.0s` é confiada ao cliente, prevenindo *packet inspection* e trapaças.
* **RNF04 - Reprodutibilidade com Docker Compose:** Execução completa do servidor e cliente com um único comando (`docker compose up --build`) ou script local documentado.
* **RNF05 - Documentação de Código (Requisito Disciplina):** Docstrings e comentários técnicos explicando protocolo, locks, janela temporal, filtro de destinatários e tolerância a falhas.
* **RNF06 - `README.md` Completo (Requisito Disciplina):** Documentação na raiz com arquitetura, interface de serviço, fluxos principais, tecnologias e passo a passo de execução.
* **RNF07 - Rastreabilidade de Commits da Dupla (Requisito Disciplina):** Histórico Git no GitHub com contribuições balanceadas entre Victor Angelo e Guilherme Magan.
* **RNF08 - Demonstração em Vídeo de 10 Minutos (Requisito Disciplina):** Roteiro e gravação de 10 minutos cobrindo arquitetura, interface, código e execução ao vivo dos aspectos de SD.

---

## 📑 Índice Geral das 28 Issues por Grupo

> **Nota:** Todas as issues abaixo iniciam desmarcadas (`[ ]`) para acompanhamento ágil no GitHub Projects/Issues, com atribuição explícita entre **Victor Angelo** (Issues #01 a #14) e **Guilherme Magan** (Issues #15 a #28).

### 🏗️ Grupo 1: Infraestrutura, Repositório e Protocolo Base
- [x] **Issue #01:** `[Infraestrutura]` Estruturação do Repositório, Árvore de Diretórios, `.gitignore` e Ambiente Python *(Victor Angelo)*
- [x] **Issue #02:** `[Backend]` Especificação e Implementação do Envelope de Mensagens JSON (`seq`, `timestamp` e Schemas Pydantic) *(Victor Angelo)*
- [x] **Issue #03:** `[Infraestrutura]` Containerização do Servidor e Cliente com `Dockerfile` e `docker-compose.yml` *(Victor Angelo)*
- [x] **Issue #04:** `[Ambiente]` Sistema de Logs Estruturados de Auditoria Distribuída (`events.jsonl` e Console) *(Victor Angelo)*

### 🌐 Grupo 2: Servidor WebSocket, Matchmaking e Controle de Concorrência
- [x] **Issue #05:** `[Backend]` Servidor WebSocket Assíncrono (`FastAPI`/`asyncio`) e Gerenciador de Conexões por Sessão *(Victor Angelo)*
- [x] **Issue #06:** `[Backend]` Gerenciador de Salas Concorrentes com Isolamento de Estado e `asyncio.Lock` por Mesa *(Victor Angelo)*
- [x] **Issue #07:** `[Backend]` Sistema de Fila de Matchmaking (`JOIN_QUEUE` / `ROOM_READY`), Criação de Salas e Formação de Duplas *(Victor Angelo)*
- [x] **Issue #08:** `[Backend]` Monitoramento de Falhas (*Heartbeat* Ping/Pong), Estado `PAUSED_RECONNECT` (30s) e W.O. *(Victor Angelo)*
- [x] **Issue #09:** `[Backend]` Implementação de Bots Automatizados Simples para Testes Individuais e Preenchimento de Mesa *(Victor Angelo)*

### 🃏 Grupo 3: Motor Autoritativo do Truco (Baralho, Turnos e Apostas)
- [x] **Issue #10:** `[Backend]` Modelo de Baralho de 40 Cartas, Embaralhamento Autoritativo, Vira e Hierarquia de Manilhas *(Victor Angelo)*
- [x] **Issue #11:** `[Backend]` Máquina de Estados da Mão, Distribuição Privada Unicast (`HAND_DEALT`) e Controle de Turnos (`PLAY_CARD`) *(Victor Angelo)*
- [x] **Issue #12:** `[Backend]` Resolução de Vazadas (Melhor de 3 Rodadas), Empates (*Cangada*) e Placar até 12 Pontos *(Victor Angelo)*
- [x] **Issue #13:** `[Backend]` Escalonamento de Apostas de Truco (3, 6, 9, 12), Bloqueio de Turno e Respostas (`Aceitar`/`Aumentar`/`Correr`) *(Victor Angelo)*
- [x] **Issue #14:** `[Backend]` Regras Especiais de Fim de Partida: Mão de 10/11 e Mão de Ferro *(Victor Angelo)*

### ⚡ Grupo 4: Canais Assimétricos, Sinais Secretos, Interceptação (`1.0s`) e Chat Público
- [ ] **Issue #15:** `[Backend]` Roteamento Assimétrico de Sinais Secretos (8 Tipos, Limite 2/Mão, Cooldown 6s e 20% de Falha para o Parceiro) *(Guilherme Magan)*
- [ ] **Issue #16:** `[Backend]` Janela Relâmpago de Interceptação (`1.0s` + Tolerância), Controle de Corrida e Sorteio 90%/10% *(Guilherme Magan)*
- [ ] **Issue #17:** `[Backend]` Canal de Chat Público da Mesa (`CHAT_MESSAGE` / `CHAT_BROADCAST`) com *Rate Limiting* *(Guilherme Magan)*
- [ ] **Issue #18:** `[Backend]` Validação de Precedência Temporal e Serialização Concorrente entre Chat, Sinal, Interceptação e Truco *(Guilherme Magan)*

### 🖥️ Grupo 5: Cliente Web da Mesa, HUD, Controles e Feedback Visual
- [ ] **Issue #19:** `[Frontend]` Camada de Comunicação WebSocket do Cliente, Reconexão Automática e Despacho de Eventos *(Guilherme Magan)*
- [ ] **Issue #20:** `[Frontend]` Tela de Lobby, Entrada na Fila de Matchmaking, Seleção de Sala e Modo com Bots *(Guilherme Magan)*
- [ ] **Issue #21:** `[Frontend]` Interface Top-Down da Mesa de Truco (Placar, Vira/Manilhas, Mão Privada, Centro e Cartas Ocultas) *(Guilherme Magan)*
- [ ] **Issue #22:** `[Frontend]` Controles de Jogada, Modal de Resposta de Truco (3/6/9/12) e Atalhos de Teclado (`1-3`, `T`, `Y/N`) *(Guilherme Magan)*
- [ ] **Issue #23:** `[Frontend]` Painel de Sinais Secretos (`Alt+1..8`), Banner do Parceiro e Alerta Relâmpago de Interceptação (`1.0s` / `Space`) *(Guilherme Magan)*
- [ ] **Issue #24:** `[Frontend]` Painel de Chat Público da Mesa (`Enter`), Histórico de Eventos do Sistema e Feedback de *Rate Limit* *(Guilherme Magan)*

### 🧪 Grupo 6: Testes de Concorrência, Documentação e Entrega da Disciplina
- [ ] **Issue #25:** `[Backend]` Suíte de Testes Unitários e de Concorrência (`pytest-asyncio`: Corrida de `1.0s`, Locks e Fluxo Completo) *(Guilherme Magan)*
- [ ] **Issue #26:** `[Infraestrutura]` Script de Simulação Multi-Cliente (4 Processos Simultâneos + Cenário de Queda e Reconexão) *(Guilherme Magan)*
- [ ] **Issue #27:** `[Documentação]` Elaboração do `README.md` Completo (Arquitetura, Protocolo, Fluxos, Tecnologias e Execução) *(Guilherme Magan)*
- [ ] **Issue #28:** `[Documentação]` Revisão de Docstrings, Auditoria de Commits da Dupla e Roteiro/Gravação do Vídeo de 10 Minutos *(Guilherme Magan)*

---

# 🏗️ Grupo 1: Infraestrutura, Repositório e Protocolo Base

### **Issue #01: [Infraestrutura] Estruturação do Repositório, Árvore de Diretórios, `.gitignore` e Ambiente Python**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo configurando a base do repositório no GitHub,
> **eu quero** padronizar a estrutura de diretórios (`server/`, `client/`, `tests/`, `scripts/`, `docs/`), configurar o `pyproject.toml` / `requirements.txt` e o `.gitignore`,
> **para que** ambos os integrantes desenvolvam em paralelo sem conflitos de merge e o projeto tenha dependências reproduzíveis em qualquer máquina.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o projeto será desenvolvido por 2 integrantes em paralelo, **quando** criada a árvore de diretórios, **então** devem existir pacotes isolados para `server/core/`, `server/protocol/`, `server/game/`, `server/network/`, `client/js/`, `client/css/`, `tests/` e `scripts/`.
* **Dado que** o projeto usa Python 3.11+ com ambiente virtual, **quando** executado `pip install -r requirements.txt`, **então** `fastapi`, `uvicorn[standard]`, `websockets`, `pydantic`, `pytest` e `pytest-asyncio` devem ser instalados sem erros.
* **Dado que** artefatos locais não devem poluir o GitHub, **quando** executado `git status`, **então** `.venv/`, `__pycache__/`, `.pytest_cache/` e `logs/*.jsonl` devem ser ignorados pelo `.gitignore`.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```powershell
New-Item -ItemType Directory -Force -Path `
  "server/core", "server/protocol", "server/game", "server/network", `
  "client/css", "client/js", "tests", "scripts", "logs"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
TrucoNet/
├── client/
│   ├── css/
│   ├── js/
│   └── index.html
├── logs/
├── scripts/
├── server/
│   ├── core/
│   ├── game/
│   ├── network/
│   ├── protocol/
│   └── main.py
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

**5. Componentes Envolvidos**
* `.gitignore`, `requirements.txt`, `server/__init__.py` e subpacotes.

**6. Considerações Técnicas e Arquitetura**
* A separação estrita entre `server/game/` + `server/protocol/` (Victor Angelo) e `client/` + `server/network/matchmaking.py` + `scripts/` (Victor Angelo) reduz conflitos de Git e garante clareza na avaliação individual de commits exigida no PDF da disciplina.

**7. Mockups ou Referências Visuais**
* N/A (Estrutura de diretórios exibida na seção 4).

**8. Dependências e Bloqueios**
* **Depende de:** Nenhuma (Issue fundacional).
* **Bloqueia:** Todas as issues subsequentes (#02 a #28).

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Clonar o repositório em um diretório limpo e criar o ambiente virtual Python 3.11+.
2. Executar `pip install -r requirements.txt` e rodar `python -c "import fastapi, websockets, pydantic, pytest; print('OK')"`.
3. Verificar via `git status` que `.venv/` e `__pycache__/` não aparecem como arquivos rastreados.

**10. Definição de Pronto (Definition of Done - DoD)**
* Árvore de pastas versionada no GitHub com `.gitignore` e `requirements.txt` fixados.
* Ambiente validado no Windows e Linux/Docker.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`infraestrutura`, `python`, `setup`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RNF04, RNF07.
* `Aplicacao Distribuida.pdf` (Slide 3 — Repositório no GitHub) e Seção 7.1 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** S (Small)
* **Story Points:** 1

---

### **Issue #02: [Backend] Especificação e Implementação do Envelope de Mensagens JSON (`seq`, `timestamp` e Schemas Pydantic)**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo definindo o contrato de comunicação entre processos,
> **eu quero** implementar os modelos Pydantic do envelope padrão (`type`, `room_id`, `player_id`, `seq`, `timestamp`, `payload`) e dos 11 tipos de mensagem do protocolo,
> **para que** servidor e clientes troquem dados estritamente validados, ordenáveis logicamente e imunes a payloads malformados.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** qualquer processo envia ou recebe uma mensagem via WebSocket, **quando** deserializada pelo servidor, **então** ela deve validar o envelope contendo `type` (enum `MessageType`), `room_id` (opcional antes do lobby), `player_id`, `seq` (inteiro monotônico por sala), `timestamp` (UTC ISO-8601) e `payload` (dicionário tipado).
* **Dado que** um cliente envia um payload inválido ou `type` desconhecido, **quando** o parser processar a mensagem, **então** o servidor não deve encerrar a conexão nem lançar exceção não tratada, retornando uma mensagem estruturada `ERROR` com código e descrição.
* **Dado que** os sinais secretos possuem exatamente 8 tipos válidos, **quando** validado `SecretSignalPayload`, **então** apenas `MANILHA_ZAP`, `MANILHA_COPAS`, `MANILHA_ESPADILHA`, `MANILHA_OUROS`, `HIGH_CARD_ACE`, `HIGH_CARD_2`, `HIGH_CARD_3` e `WEAK_HAND` devem ser aceitos.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/protocol/messages.py
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field

class MessageType(str, Enum):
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
    MANILHA_ZAP = "MANILHA_ZAP"
    MANILHA_COPAS = "MANILHA_COPAS"
    MANILHA_ESPADILHA = "MANILHA_ESPADILHA"
    MANILHA_OUROS = "MANILHA_OUROS"
    HIGH_CARD_ACE = "HIGH_CARD_ACE"
    HIGH_CARD_2 = "HIGH_CARD_2"
    HIGH_CARD_3 = "HIGH_CARD_3"
    WEAK_HAND = "WEAK_HAND"

class Envelope(BaseModel):
    type: MessageType
    room_id: Optional[str] = None
    player_id: str
    seq: int = 0
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    payload: dict[str, Any] = Field(default_factory=dict)
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
{
  "type": "INTERCEPT_RESULT",
  "room_id": "TRUC-04",
  "player_id": "P2",
  "seq": 45,
  "timestamp": "2026-12-07T23:39:10.812000+00:00",
  "payload": {
    "window_id": "WIN-09",
    "intercepted": true,
    "exact_match": false,
    "candidates": ["MANILHA_ZAP", "MANILHA_COPAS", "HIGH_CARD_3", "WEAK_HAND"]
  }
}
```

**5. Componentes Envolvidos**
* `server/protocol/messages.py`
* `server/protocol/payloads.py`

**6. Considerações Técnicas e Arquitetura**
* O campo `seq` funciona como relógio lógico por sala (*Lamport-like sequence counter*), garantindo ordenação determinística de eventos concorrentes no cliente e nos logs de auditoria.
* Define o contrato oficial entre Victor Angelo (Infra/Servidor/Motor) e Guilherme Magan (Canais Assimétricos/Cliente/Testes).

**7. Mockups ou Referências Visuais**
| Direção | Padrão de Entrega | Exemplos de `MessageType` |
| :--- | :--- | :--- |
| Cliente → Servidor | Unicast (Requisição) | `JOIN_QUEUE`, `PLAY_CARD`, `SECRET_SIGNAL`, `INTERCEPT_CLICK`, `CHAT_MESSAGE`, `TRUCO_REQUEST` |
| Servidor → 1 Cliente | Unicast (Privado) | `HAND_DEALT`, `SECRET_SIGNAL_DELIVERED`, `INTERCEPT_RESULT`, `ERROR` |
| Servidor → 2 Clientes | Multicast Seletivo | `OPPONENT_SIGNAL_ALERT` |
| Servidor → 4 Clientes | Broadcast na Sala | `ROOM_READY`, `TABLE_UPDATE`, `CHAT_BROADCAST`, `TRUCO_REQUEST`, `PLAYER_DISCONNECTED` |

**8. Dependências e Bloqueios**
* **Depende de:** Issue #01.
* **Bloqueia:** Issues #04, #05, #07, #11, #13, #15, #16, #17 e #19.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Executar testes unitários serializando e deserializando todos os `MessageType` válidos.
2. Enviar um JSON com `type: "INVALID_TYPE"` ou `signal: "FOO"` para o validador Pydantic e confirmar captura limpa via `ValidationError`.

**10. Definição de Pronto (Definition of Done - DoD)**
* Todos os 18 tipos de envelope/controle e payloads específicos documentados com docstrings e validados por testes unitários.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `protocolo`, `json`, `pydantic`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RNF01, RNF03, RNF05.
* Seção 7.2 (*Especificação do Protocolo de Mensagens*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #03: [Infraestrutura] Containerização do Servidor e Cliente com `Dockerfile` e `docker-compose.yml`**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo responsável pela orquestração e facilidade de execução,
> **eu quero** empacotar o servidor WebSocket/HTTP do TrucoNet em um `Dockerfile` leve e orquestrá-lo via `docker-compose.yml`,
> **para que** o professor e a equipe possam subir toda a aplicação distribuída com um único comando sem problemas de versão de Python ou dependências locais.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o Docker está instalado na máquina hospedeira, **quando** executado `docker compose up --build`, **então** o container `truconet-server` deve iniciar o `uvicorn` na porta `8000` servindo tanto o endpoint WebSocket (`/ws`) quanto os arquivos estáticos do cliente Web (`/`).
* **Dado que** o servidor grava logs de auditoria distribuída, **quando** o container estiver em execução, **então** o diretório `./logs` deve estar montado como volume persistente no host.
* **Dado que** parâmetros como tolerância de rede da janela de `1.0s` ou timeout de reconexão podem precisar de ajuste na apresentação, **quando** definidos via variáveis de ambiente (`INTERCEPT_WINDOW_MS`, `INTERCEPT_GRACE_MS`, `RECONNECT_TIMEOUT_S`), **então** o container deve lê-los corretamente.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```yaml
# docker-compose.yml
services:
  truconet-server:
    build: .
    container_name: truconet-server
    ports:
      - "8000:8000"
    environment:
      - INTERCEPT_WINDOW_MS=1000
      - INTERCEPT_GRACE_MS=150
      - RECONNECT_TIMEOUT_S=30
      - LOG_PATH=/app/logs/events.jsonl
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[+] Running 1/1
 ✔ Container truconet-server  Started
truconet-server | INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
truconet-server | [BOOT] TrucoNet Server pronto | WS: ws://0.0.0.0:8000/ws | Web Client: http://localhost:8000
```

**5. Componentes Envolvidos**
* `Dockerfile`, `.dockerignore`, `docker-compose.yml`.

**6. Considerações Técnicas e Arquitetura**
* Utiliza imagem base `python:3.11-slim` para build rápido e tamanho reduzido.
* Servir o cliente Web estático pela mesma origem HTTP/WS elimina problemas de CORS durante a demonstração local com 4 janelas do navegador.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #01.
* **Bloqueia:** Issue #26 e Issue #27.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Executar `docker compose up --build -d`.
2. Acessar `http://localhost:8000/health` e confirmar retorno HTTP `200 OK` com `{"status": "ok"}`.
3. Encerrar com `docker compose down` e confirmar que `./logs/events.jsonl` foi preservado no host.

**10. Definição de Pronto (Definition of Done - DoD)**
* `Dockerfile` e `docker-compose.yml` funcionais e testados com subida limpa em menos de 30 segundos.

**11. Prioridade e Severidade**
* **Prioridade:** Média.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`infraestrutura`, `docker`, `devops`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisito RNF04.
* Seção 7.2 e 8.1 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** S (Small)
* **Story Points:** 2

---

### **Issue #04: [Ambiente] Sistema de Logs Estruturados de Auditoria Distribuída (`events.jsonl` e Console)**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo preparando a observabilidade do sistema para a apresentação de 10 minutos,
> **eu quero** um módulo de auditoria que registre todos os eventos distribuídos em formato JSON Lines (`logs/events.jsonl`) e em saída legível no console,
> **para que** possamos comprovar ao vivo ao professor a ordenação lógica (`seq`), o roteamento assimétrico (*unicast* vs. *multicast* vs. *broadcast*) e o tratamento de condições de corrida.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** qualquer evento relevante ocorre em uma sala (jogada, sinal secreto, clique de interceptação, chat, truco ou desconexão), **quando** `audit_logger.log_event(...)` é chamado, **então** uma linha JSON válida deve ser gravada em `logs/events.jsonl` contendo `timestamp`, `room_id`, `seq`, `event_type`, `actor`, `delivery_mode` (`UNICAST`/`MULTICAST`/`BROADCAST`), `targets` e `details`.
* **Dado que** o servidor processa múltiplas salas concorrentemente, **quando** o terminal do servidor é observado durante a apresentação, **então** o console deve exibir logs resumidos e padronizados destacando sala, sequência lógica, modo de entrega e latência da janela de `1.0s`.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/core/audit.py
audit_logger.log_event(
    room_id="TRUC-04",
    seq=45,
    event_type="INTERCEPT_RESULT",
    actor="P2",
    delivery_mode="UNICAST",
    targets=["P2"],
    details={"window_id": "WIN-09", "elapsed_ms": 412, "exact_match": False, "candidates_count": 4}
)
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[23:39:10.812] [TRUC-04] [seq=45] [UNICAST -> P2] INTERCEPT_RESULT | window=WIN-09 elapsed=412ms exact=False (4 opcoes)
```
```json
{"timestamp":"2026-12-07T23:39:10.812Z","room_id":"TRUC-04","seq":45,"event_type":"INTERCEPT_RESULT","actor":"P2","delivery_mode":"UNICAST","targets":["P2"],"details":{"window_id":"WIN-09","elapsed_ms":412,"exact_match":false,"candidates_count":4}}
```

**5. Componentes Envolvidos**
* `server/core/audit.py`
* `logs/events.jsonl`

**6. Considerações Técnicas e Arquitetura**
* Evita bloqueio do *event loop* do `asyncio` mantendo escrita enxuta com flush seguro e opcionalmente rotação simples por sessão.
* Essencial para o trecho `6:00 – 9:15` do roteiro de apresentação (demonstrar nos logs do servidor a consistência sob concorrência).

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #01 e Issue #02.
* **Bloqueia:** Issues #06, #08, #15, #16, #17 e #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Invocar `audit_logger.log_event` com 3 eventos distintos (`UNICAST`, `MULTICAST`, `BROADCAST`).
2. Validar que cada linha em `logs/events.jsonl` é parseável com `json.loads()` e contém todos os campos obrigatórios.

**10. Definição de Pronto (Definition of Done - DoD)**
* Módulo `server/core/audit.py` implementado, tipado, documentado e integrado ao pipeline de eventos do servidor.

**11. Prioridade e Severidade**
* **Prioridade:** Média.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`ambiente`, `observabilidade`, `logs`, `auditoria`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RF15, RNF05.
* Seções 7.2, 8.1 e 8.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** S (Small)
* **Story Points:** 2

---

# 🌐 Grupo 2: Servidor WebSocket, Matchmaking e Controle de Concorrência

### **Issue #05: [Backend] Servidor WebSocket Assíncrono (`FastAPI`/`asyncio`) e Gerenciador de Conexões por Sessão**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo construindo a camada de transporte de rede do sistema distribuído,
> **eu quero** implementar o servidor WebSocket assíncrono em FastAPI/Uvicorn com um `ConnectionManager` capaz de mapear `player_id` para sockets ativos e oferecer primitivas de `send_unicast`, `send_multicast` e `broadcast_room`,
> **para que** múltiplos processos clientes se comuniquem em tempo real sobre TCP com entrega seletiva garantida pelo servidor.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o servidor está escutando em `/ws/{player_id}`, **quando** um cliente estabelece o handshake WebSocket, **então** o `ConnectionManager` deve registrar a sessão ativa e iniciar o loop assíncrono de leitura de envelopes JSON.
* **Dado que** 4 clientes estão conectados na mesma sala, **quando** o servidor invocar `send_unicast(target_id, msg)`, `send_multicast(target_ids, msg)` ou `broadcast_room(room_id, msg)`, **então** apenas os destinatários autorizados devem receber o payload JSON na rede.
* **Dado que** um socket fecha abruptamente (`WebSocketDisconnect`), **quando** uma operação de envio falhar para aquele cliente, **então** o erro deve ser isolado sem derrubar o envio para os demais jogadores da sala.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/network/connection_manager.py
class ConnectionManager:
    async def send_unicast(self, player_id: str, envelope: Envelope) -> None: ...
    async def send_multicast(self, player_ids: list[str], envelope: Envelope) -> None: ...
    async def broadcast_room(self, room_players: list[str], envelope: Envelope) -> None: ...
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[WS] Conexao aceita: player_id=P1 (total_conectados=1)
[WS] Conexao aceita: player_id=P2 (total_conectados=2)
[WS] send_multicast -> ['P2', 'P4'] | type=OPPONENT_SIGNAL_ALERT | status=OK
```

**5. Componentes Envolvidos**
* `server/main.py`
* `server/network/connection_manager.py`

**6. Considerações Técnicas e Arquitetura**
* Utiliza `asyncio.gather(..., return_exceptions=True)` em operações de *multicast* e *broadcast* para evitar que um cliente lento ou desconectado bloqueie a entrega aos demais processos.
* Expõe também endpoint HTTP `GET /health` e montagem de arquivos estáticos (`StaticFiles`) para o cliente Web em `client/`.

**7. Mockups ou Referências Visuais**
```plaintext
                 +------------------------------+
                 |   FastAPI / WebSocket Server |
                 |      ConnectionManager       |
                 +------+-------+-------+-------+
                        |       |       |       |
            Unicast     |       |       |       | Broadcast / Multicast
            (HAND_DEALT)|       |       |       | (TABLE_UPDATE / ALERT)
                        v       v       v       v
                      [P1]    [P2]    [P3]    [P4]
                    (Dupla 1)(Dupla 2)(Dupla 1)(Dupla 2)
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #01 e Issue #02.
* **Bloqueia:** Issues #06, #07, #08, #11, #15, #16, #17 e #19.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Iniciar o servidor via `uvicorn server.main:app --reload`.
2. Abrir 2 conexões WebSocket simultâneas (via script Python `websockets` ou extensão de testes WS) em `ws://localhost:8000/ws/P1` e `ws://localhost:8000/ws/P2`.
3. Enviar uma mensagem de teste e verificar entrega isolada (*unicast*) e coletiva (*broadcast*).

**10. Definição de Pronto (Definition of Done - DoD)**
* Servidor WebSocket funcional, com tratamento de desconexões limpo, docstrings e cobertura de testes de conexão/envio.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `websockets`, `asyncio`, `rede`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisito RNF01.
* `Aplicacao Distribuida.pdf` (Slide 3 — Comunicação entre processos) e Seção 7.1/7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #06: [Backend] Gerenciador de Salas Concorrentes com Isolamento de Estado e `asyncio.Lock` por Mesa**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo garantindo consistência de estado em um servidor multi-sala,
> **eu quero** implementar o `RoomManager` e a classe `GameRoom` equipada com um `asyncio.Lock` dedicado e um contador lógico `seq` por sala,
> **para que** eventos concorrentes dentro de uma mesa sejam serializados atomicamente sem bloquear partidas independentes em outras salas.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** existem duas salas ativas (`TRUC-01` e `TRUC-02`), **quando** múltiplos jogadores enviam eventos simultaneamente em ambas, **então** o lock de `TRUC-01` não deve bloquear o processamento de `TRUC-02` (paralelismo entre salas).
* **Dado que** 2 eventos chegam no mesmo milissegundo na mesma sala (`TRUC-01`), **quando** processados por `room.dispatch_event(envelope)`, **então** o `asyncio.Lock` da sala deve garantir exclusão mútua e atribuir números `seq` estritamente crescentes e sem duplicatas (`seq = 1, 2, 3...`).
* **Dado que** uma partida termina ou todos os jogadores saem, **quando** a sala for encerrada, **então** o `RoomManager` deve liberar recursos e cancelar tarefas em segundo plano (timers de interceptação/reconexão).

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/core/room_manager.py
class GameRoom:
    def __init__(self, room_id: str, players: list[str]) -> None:
        self.room_id = room_id
        self.lock = asyncio.Lock()
        self._seq: int = 0

    def next_seq(self) -> int:
        self._seq += 1
        return self._seq

    async def process_locked(self, handler, *args, **kwargs):
        async with self.lock:
            return await handler(*args, **kwargs)
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[ROOM] Sala TRUC-01 criada | Dupla 1: [P1, P3] | Dupla 2: [P2, P4]
[LOCK] TRUC-01 adquiriu lock -> seq=12 (PLAY_CARD por P1)
[LOCK] TRUC-01 liberou lock  -> tempo critico: 0.4ms
```

**5. Componentes Envolvidos**
* `server/core/room_manager.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* O uso de granularidade fina de lock (*per-room lock*) evita gargalo global e demonstra domínio prático de controle de concorrência em sistemas distribuídos.
* Nenhuma operação de rede demorada deve manter o lock preso indefinidamente; o estado é mutado dentro da seção crítica e os pacotes são preparados atomicamente.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #02, Issue #04 e Issue #05.
* **Bloqueia:** Issues #07, #08, #11, #13, #15, #16, #17, #18 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Criar um teste `pytest-asyncio` que dispara 20 corrotinas concorrentes (`asyncio.gather`) chamando `room.process_locked` na mesma sala.
2. Verificar que os números `seq` gerados formam exatamente o conjunto `{1..20}` sem duplicações ou corrupção de estado.

**10. Definição de Pronto (Definition of Done - DoD)**
* `RoomManager` e `GameRoom` implementados com `asyncio.Lock`, contador `seq` monotônico e limpeza de timers ao destruir sala.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `concorrencia`, `lock`, `arquitetura`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisito RNF02.
* `Aplicacao Distribuida.pdf` (Slide 3 — Concorrência entre processos) e Seção 7.1/7.3 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #07: [Backend] Sistema de Fila de Matchmaking (`JOIN_QUEUE` / `ROOM_READY`), Criação de Salas e Formação de Duplas**

**1. História de Usuário (User Story)**
> **Como** jogador conectando ao servidor TrucoNet,
> **eu quero** entrar em uma fila de emparceiramento ou em uma sala específica por código,
> **para que** o servidor agrupe automaticamente 4 processos em 2 duplas (`J1+J3` contra `J2+J4`) e inicie a partida assim que a mesa estiver completa.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** 3 jogadores estão aguardando na fila (`JOIN_QUEUE`), **quando** o 4º jogador enviar `JOIN_QUEUE`, **então** o servidor deve criar uma nova `GameRoom` (ex.: `TRUC-01`), parear `Dupla 1 (assentos 0 e 2)` e `Dupla 2 (assentos 1 e 3)` e enviar `ROOM_READY` em *broadcast* para os 4 clientes.
* **Dado que** um jogador informa um `room_code` opcional no `JOIN_QUEUE` (ex.: `"MESA-DEMO"`), **quando** 4 clientes entrarem com o mesmo código, **então** eles devem ser colocados na mesma mesa (facilitando a demonstração ao vivo).
* **Dado que** um jogador desconecta enquanto ainda está na fila de espera, **quando** o socket for fechado, **então** ele deve ser removido automaticamente da fila para evitar "jogadores fantasmas".

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "JOIN_QUEUE",
  "player_id": "P1",
  "payload": {
    "nickname": "Victor",
    "room_code": "TRUC-04",
    "fill_with_bots": false
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
{
  "type": "ROOM_READY",
  "room_id": "TRUC-04",
  "player_id": "SERVER",
  "seq": 1,
  "timestamp": "2026-12-07T23:30:00.120Z",
  "payload": {
    "players": [
      {"player_id": "P1", "nickname": "Victor", "seat": 0, "team": 1},
      {"player_id": "P2", "nickname": "Ana", "seat": 1, "team": 2},
      {"player_id": "P3", "nickname": "Lucas", "seat": 2, "team": 1},
      {"player_id": "P4", "nickname": "Bia", "seat": 3, "team": 2}
    ]
  }
}
```

**5. Componentes Envolvidos**
* `server/network/matchmaking.py`
* `server/main.py`

**6. Considerações Técnicas e Arquitetura**
* O acesso à fila global de matchmaking também deve ser protegido por `asyncio.Lock` para impedir que 5 jogadores simultâneos criem salas inconsistentes com 3 ou 5 participantes.
* A disposição dos assentos `0, 1, 2, 3` em sentido horário garante que parceiros fiquem sentados frente a frente (`0` com `2`; `1` com `3`), conforme o Truco tradicional.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #05 e Issue #06.
* **Bloqueia:** Issues #09, #20 e #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Conectar 4 clientes enviando `JOIN_QUEUE`.
2. Confirmar que os 3 primeiros recebem status `WAITING_PLAYERS (n/4)` e ao entrar o 4º todos recebem `ROOM_READY` com assentos e duplas válidos.
3. Testar entrada e saída de 1 cliente na fila antes de completar 4 e confirmar limpeza correta.

**10. Definição de Pronto (Definition of Done - DoD)**
* Matchmaking automático e por código de sala funcionando com proteção contra concorrência e remoção de desconectados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Alta.

**12. Etiquetas (Labels)**
`backend`, `matchmaking`, `lobby`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisito RF01.
* `Aplicacao Distribuida.pdf` (Slide 4 — Emparceiramento pelo servidor) e Seção 6/7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #08: [Backend] Monitoramento de Falhas (*Heartbeat* Ping/Pong), Estado `PAUSED_RECONNECT` (30s) e W.O.**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo implementando tolerância a falhas na aplicação distribuída,
> **eu quero** monitorar a saúde de cada cliente via *heartbeat* periódico (`PING`/`PONG`), pausar a sala no estado `PAUSED_RECONNECT` por 30 segundos em caso de queda e permitir reconexão transparente (ou declarar W.O. ao expirar),
> **para que** uma queda momentânea de rede não corrompa o estado da mesa e o comportamento sob falha possa ser demonstrado ao vivo.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** uma partida está em andamento, **quando** o servidor envia `PING` a cada 5 segundos e um cliente não responde `PONG` (ou fecha o socket TCP), **então** o servidor deve marcar o jogador como desconectado, pausar a sala em `PAUSED_RECONNECT` e enviar `PLAYER_DISCONNECTED` em *broadcast* informando `timeout_seconds: 30`.
* **Dado que** a sala está em `PAUSED_RECONNECT`, **quando** o jogador desconectado reconectar com o mesmo `player_id` e `room_id` dentro de 30 segundos, **então** o servidor deve restaurar a sessão, reenviar o snapshot atualizado da mesa (`TABLE_UPDATE` + `HAND_DEALT` privado) e retomar a partida.
* **Dado que** o temporizador de 30 segundos expira sem retorno do cliente, **quando** o timeout dispara, **então** o servidor deve encerrar a partida de forma consistente declarando vitória por W.O. para a dupla adversária e liberando a sala.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "PLAYER_DISCONNECTED",
  "room_id": "TRUC-04",
  "player_id": "SERVER",
  "seq": 62,
  "timestamp": "2026-12-07T23:42:00.000Z",
  "payload": {
    "disconnected_player_id": "P3",
    "room_status": "PAUSED_RECONNECT",
    "timeout_seconds": 30
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[HEARTBEAT] P3 sem resposta na sala TRUC-04 -> Estado alterado para PAUSED_RECONNECT (30s)
[RECONNECT] P3 reconectado em 8.4s -> Snapshot privado reenviado | Sala TRUC-04 retomada!
```

**5. Componentes Envolvidos**
* `server/network/heartbeat.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* Enquanto `room.status == "PAUSED_RECONNECT"`, ações de jogo (`PLAY_CARD`, `TRUCO_REQUEST`) são rejeitadas com mensagem explicativa, preservando a consistência do turno.
* A reconexão reenvia **exclusivamente** as cartas privadas daquele jogador via `HAND_DEALT` (*unicast*), mantendo o sigilo das demais mãos.

**7. Mockups ou Referências Visuais**
```plaintext
[ PLAYING ] --(Queda TCP / Timeout Ping)--> [ PAUSED_RECONNECT (30s) ]
     ^                                            |              |
     |---------(Reconecta <= 30s)-----------------|              |
                                                          (Expirou > 30s)
                                                                 v
                                                        [ FINISHED_WO ]
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #05 e Issue #06.
* **Bloqueia:** Issues #19, #25 e #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Iniciar partida com 4 clientes conectados.
2. Fechar a aba/processo do `P3` no meio de uma rodada e confirmar o broadcast `PLAYER_DISCONNECTED` nos outros 3 clientes.
3. Reabrir `P3` antes de 30s e validar retomada com as mesmas cartas; repetir deixando expirar 30s para validar W.O.

**10. Definição de Pronto (Definition of Done - DoD)**
* Heartbeat ativo, pausa de 30s, reconexão com reidratação de estado e encerramento por W.O. validados e auditados nos logs.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Alta.

**12. Etiquetas (Labels)**
`backend`, `tolerancia-a-falhas`, `heartbeat`, `reconexao`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RF14, RNF02.
* Seção 7.2 e 7.3 (Item 3 — *Detecção de Falhas / Heartbeat*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #09: [Backend] Implementação de Bots Automatizados Simples para Testes Individuais e Preenchimento de Mesa**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo testando a interface da mesa sozinho ou demonstrando o jogo rapidamente,
> **eu quero** um módulo de bots automatizados simples que preencham vagas vazias em uma sala, joguem cartas válidas no seu turno, respondam a pedidos de Truco e ocasionalmente enviem sinais/mensagens,
> **para que** seja possível jogar uma partida completa de 4 jogadores mesmo com apenas 1 ou 2 clientes humanos conectados.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** um jogador envia `JOIN_QUEUE` com `fill_with_bots: true`, **quando** a requisição é processada, **então** o servidor deve instanciar 3 bots (`BOT-1`, `BOT-2`, `BOT-3`) e iniciar imediatamente a partida `ROOM_READY`.
* **Dado que** é o turno de um bot, **quando** o estado da mesa é atualizado, **então** o bot deve aguardar um delay humanizado (`0.8s` a `1.5s`) e enviar uma jogada `PLAY_CARD` válida passando pelo mesmo pipeline autoritativo (`room.process_locked`) que um cliente real.
* **Dado que** um humano pede Truco contra um bot, **quando** a aposta aguarda resposta, **então** o bot deve responder (`ACEITAR` ou `CORRER`) em até `1.5s` sem travar a sala.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/game/bot.py
class SimpleBot:
    async def on_turn(self, room: GameRoom, hand: list[Card]) -> None:
        await asyncio.sleep(random.uniform(0.8, 1.4))
        chosen_card = hand[0]
        await room.handle_play_card(self.player_id, chosen_card.code)
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[BOT] Sala TRUC-BOT-01 iniciada com 1 humano (P1) + 3 bots (BOT-2, BOT-3, BOT-4)
[BOT] BOT-2 jogou carta K♠ após 1.1s
```

**5. Componentes Envolvidos**
* `server/game/bot.py`
* `server/network/matchmaking.py`

**6. Considerações Técnicas e Arquitetura**
* Bots devem ser desacoplados e nunca contornar o `asyncio.Lock` da sala ou ler mãos privadas de outros jogadores.
* Opcionalmente, um bot pode emitir sinais secretos ocasionais para que um jogador solo consiga testar o alerta relâmpago de `1.0s` na interface.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #07, Issue #11 e Issue #13.
* **Bloqueia:** Issue #20.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Abrir 1 cliente no navegador, marcar "Preencher com Bots" e iniciar partida.
2. Jogar uma mão completa até a atualização do placar verificando que nenhum turno trava.

**10. Definição de Pronto (Definition of Done - DoD)**
* Bots jogam cartas válidas, respondem Truco e encerram corrotinas corretamente quando a sala termina.

**11. Prioridade e Severidade**
* **Prioridade:** Média.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`backend`, `bots`, `testabilidade`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisito RF02.
* Seção 2 (*Características Gerais — suporte a bots simples para testes individuais*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

# 🃏 Grupo 3: Motor Autoritativo do Truco (Baralho, Turnos e Apostas)

### **Issue #10: [Backend] Modelo de Baralho de 40 Cartas, Embaralhamento Autoritativo, Vira e Hierarquia de Manilhas**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo implementando a lógica autoritativa do Truco Paulista no servidor,
> **eu quero** modelar o baralho de 40 cartas (`4, 5, 6, 7, Q, J, K, A, 2, 3` nos 4 naipes), o embaralhamento criptograficamente seguro no servidor, a definição da *Vira* e a função de comparação de força com Manilhas dinâmicas,
> **para que** o resultado de qualquer comparação de cartas seja determinístico, auditável e 100% livre de manipulação pelo cliente.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o Truco Paulista utiliza baralho sujo de 40 cartas (sem 8, 9, 10 e Coringas), **quando** um novo `Deck` é instanciado e embaralhado, **então** ele deve conter exatamente 40 cartas únicas usando `secrets.SystemRandom` (ou `random.SystemRandom`).
* **Dado que** a carta *Vira* sorteada é `7♠` (valor `7`), **quando** calculada a *Manilha* da mão, **então** o valor imediatamente superior na ordem cíclica (`4 < 5 < 6 < 7 < Q < J < K < A < 2 < 3 < 4`) deve ser `Q`, gerando a hierarquia estrita `Q♣ (Zap) > Q♥ (Copas) > Q♠ (Espadilha) > Q♦ (Ouros) > 3 > 2 > A > K > J > Q(não-manilha) > 7 > 6 > 5 > 4`.
* **Dado que** a *Vira* é `3♥`, **quando** calculada a *Manilha*, **então** o ciclo deve dar a volta corretamente e definir `4♣ > 4♥ > 4♠ > 4♦` como as Manilhas da mão.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/game/deck.py
RANK_ORDER = ["4", "5", "6", "7", "Q", "J", "K", "A", "2", "3"]
MANILHA_SUIT_ORDER = {"D": 1, "S": 2, "H": 3, "C": 4}  # Ouros < Espadilha < Copas < Zap

def card_strength(card: Card, vira: Card) -> int:
    manilha_rank = RANK_ORDER[(RANK_ORDER.index(vira.rank) + 1) % len(RANK_ORDER)]
    if card.rank == manilha_rank:
        return 100 + MANILHA_SUIT_ORDER[card.suit]
    return RANK_ORDER.index(card.rank)
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[DECK] Vira: 7S | Manilhas da mao: QC (Zap=104), QH (Copas=103), QS (Espadilha=102), QD (Ouros=101)
[COMPARE] QC (104) vs 3H (9) -> Vencedor: QC
[COMPARE] 3H (9) vs 3D (9)   -> Empate (Cangada)
```

**5. Componentes Envolvidos**
* `server/game/deck.py`
* `server/game/models.py`

**6. Considerações Técnicas e Arquitetura**
* Cartas não-manilhas de mesmo valor (ex.: `3♥` e `3♦`) possuem exatamente a mesma força numérica, permitindo detecção natural de empates (*cangada*) na rodada.
* Código puro e sem I/O para facilitar testes unitários exaustivos.

**7. Mockups ou Referências Visuais**
```plaintext
Ordem de Forca (Menor -> Maior):
[4] < [5] < [6] < [7] < [Q] < [J] < [K] < [A] < [2] < [3] < [♦ Ouros] < [♠ Espadilha] < [♥ Copas] < [♣ Zap]
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #01.
* **Bloqueia:** Issues #11, #12, #14 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Rodar `pytest tests/test_deck.py` validando baralho de 40 cartas únicas, cálculo de Manilha para todas as 10 faces possíveis (incluindo wrap-around de `3 -> 4`) e comparações de força.

**10. Definição de Pronto (Definition of Done - DoD)**
* Módulo `deck.py` com 100% de cobertura de testes unitários para força de cartas e geração de mãos sem repetição.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `truco`, `regras`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RF03, RNF03.
* Seção 1.2 e Seção 6 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #11: [Backend] Máquina de Estados da Mão, Distribuição Privada Unicast (`HAND_DEALT`) e Controle de Turnos (`PLAY_CARD`)**

**1. História de Usuário (User Story)**
> **Como** Victor Angelo controlando o fluxo de cada mão no servidor autoritativo,
> **eu quero** distribuir 3 cartas privadas por jogador via *unicast* (`HAND_DEALT`), controlar o turno em sentido horário e validar cada `PLAY_CARD` antes de emitir `TABLE_UPDATE` em *broadcast*,
> **para que** nenhum cliente consiga jogar fora da vez, repetir cartas, jogar cartas que não possui ou inspecionar cartas dos outros jogadores na rede.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** uma nova mão é iniciada na sala, **quando** o servidor distribui as cartas, **então** cada um dos 4 jogadores deve receber um pacote `HAND_DEALT` individual contendo apenas a *Vira* pública, a lista de *Manilhas* e **exclusivamente** suas próprias 3 cartas.
* **Dado que** é o turno do `P1` (assento 0), **quando** `P2` envia `PLAY_CARD`, **então** o servidor deve rejeitar a ação com `ERROR (code: NOT_YOUR_TURN)` sem alterar o estado da mesa.
* **Dado que** `P1` envia `PLAY_CARD` com uma carta válida de sua mão, **quando** validada dentro do lock da sala, **então** a carta é removida de `hands["P1"]`, colocada no centro da mesa, o turno avança para `P2` e um `TABLE_UPDATE` é enviado em *broadcast* para os 4 jogadores (com a contagem de cartas restantes de cada jogador, nunca o conteúdo das mãos).

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "PLAY_CARD",
  "room_id": "TRUC-04",
  "player_id": "P1",
  "payload": {
    "card": "3H",
    "face_down": false
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
{
  "type": "TABLE_UPDATE",
  "room_id": "TRUC-04",
  "player_id": "SERVER",
  "seq": 14,
  "timestamp": "2026-12-07T23:32:15.200Z",
  "payload": {
    "hand_number": 5,
    "trick_number": 1,
    "vira": "7S",
    "manilhas": ["QC", "QH", "QS", "QD"],
    "current_turn": "P2",
    "table_cards": [{"player_id": "P1", "card": "3H", "face_down": false}],
    "hand_sizes": {"P1": 2, "P2": 3, "P3": 3, "P4": 3},
    "score": {"team_1": 6, "team_2": 4},
    "hand_value": 1
  }
}
```

**5. Componentes Envolvidos**
* `server/game/engine.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* Suporta opcionalmente o flag `face_down: true` (jogar carta encoberta na 2ª ou 3ª rodada, recurso tradicional do Truco Paulista onde a carta tem força `-1`).
* A ausência absoluta das cartas alheias no payload de `TABLE_UPDATE` implementa o pilar de *Assimetria de Informação Justa* e impede trapaça via *DevTools / Network Inspector*.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #05, Issue #06 e Issue #10.
* **Bloqueia:** Issues #09, #12, #13, #14, #21 e #22.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Iniciar sala com 4 clientes e inspecionar o tráfego WebSocket de `P1`, verificando que ele recebe apenas 3 cartas no `HAND_DEALT`.
2. Tentar enviar `PLAY_CARD` com `P2` no turno de `P1` e confirmar retorno `NOT_YOUR_TURN`.
3. Enviar `PLAY_CARD` com carta inexistente na mão de `P1` e confirmar retorno `INVALID_CARD`.

**10. Definição de Pronto (Definition of Done - DoD)**
* Distribuição *unicast*, validação estrita de turno/posse e broadcast de `TABLE_UPDATE` implementados e testados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `truco`, `unicast`, `broadcast`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RF04, RF05, RNF03.
* Seção 1.2, Seção 2 e Seção 7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #12: [Backend] Resolução de Vazadas (Melhor de 3 Rodadas), Empates (*Cangada*) e Placar até 12 Pontos**

**1. História de Usuário (User Story)**
> **Como** jogador disputando uma queda de Truco até 12 pontos,
> **eu quero** que o servidor resolva automaticamente cada vazada assim que a 4ª carta é baixada, aplique as regras oficiais de empate (*cangada*), some os pontos da mão e inicie a próxima mão até que uma dupla alcance 12 pontos,
> **para que** o placar e a sequência de partidas funcionem sem intervenção manual ou inconsistências entre os clientes.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** 4 cartas foram jogadas na vazada atual, **quando** o servidor compara as forças, **então** vence a dupla dona da carta mais forte; se as maiores cartas de cada dupla tiverem a mesma força, a rodada é marcada como empate (`TIE`).
* **Dado que** ocorrem empates (*cangada*) nas rodadas de uma mão, **quando** aplicadas as regras oficiais do Truco Paulista:
  - Empate na 1ª rodada → vence a mão quem ganhar a 2ª rodada (ou a 3ª, se a 2ª também empatar).
  - Empate na 2ª ou 3ª rodada → vence a mão quem ganhou a 1ª rodada.
  - Empate nas 3 rodadas → ninguém pontua e uma nova mão é iniciada (ou vence o pé/mão conforme regra documentada).
* **Dado que** uma dupla vence 2 rodadas (ou cumpre critério de empate), **quando** a mão é encerrada, **então** o servidor adiciona `hand_value` (1, 3, 6, 9 ou 12) ao placar da dupla vencedora; se o placar atingir `>= 12`, encerra a partida com `MATCH_FINISHED`, caso contrário rotaciona o jogador inicial (*mão*) e inicia a próxima mão automaticamente após breve pausa (`2.0s`).

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/game/engine.py
def resolve_hand_winner(trick_winners: list[Optional[int]]) -> Optional[int]:
    """Resolve vencedor da mao (1 ou 2) a partir dos resultados das vazadas (1, 2 ou None=Empate)."""
    ...
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[TRICK] Sala TRUC-04 | Rodada 1 vencida por Dupla 1 (carta QC de P1)
[TRICK] Sala TRUC-04 | Rodada 2 empatada (3H vs 3D) -> Dupla 1 vence a mao por vantagem da 1a rodada!
[SCORE] Sala TRUC-04 | Placar: Dupla 1 [09] x [04] Dupla 2 (+3 pts)
```

**5. Componentes Envolvidos**
* `server/game/engine.py`

**6. Considerações Técnicas e Arquitetura**
* Quem vence a vazada inicia jogando a vazada seguinte (em caso de empate na vazada, mantém-se o iniciador daquela vazada).
* A cada nova mão, o iniciador (*mão*) gira em sentido horário (`(dealer_seat + 1) % 4`).

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #10 e Issue #11.
* **Bloqueia:** Issues #13, #14 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Rodar testes unitários cobrindo todas as combinações de vazadas: `[1, 1]`, `[1, 2, 1]`, `[None, 2]`, `[1, None]`, `[2, 1, None]` e `[None, None, None]`.
2. Verificar que ao atingir 12 pontos o estado muda para `MATCH_FINISHED` e novas jogadas são bloqueadas.

**10. Definição de Pronto (Definition of Done - DoD)**
* Todas as regras de vazadas, empates (*cangada*), rotação de *mão* e vitória em 12 pontos implementadas e cobertas por testes.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `truco`, `pontuacao`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisito RF05.
* Seção 1.1 e Seção 6 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #13: [Backend] Escalonamento de Apostas de Truco (3, 6, 9, 12), Bloqueio de Turno e Respostas (`Aceitar`/`Aumentar`/`Correr`)**

**1. História de Usuário (User Story)**
> **Como** jogador blefando ou pressionando os adversários durante a mão,
> **eu quero** pedir Truco (3), Seis (6), Nove (9) ou Doze (12), bloqueando o descarte de cartas até que a dupla adversária responda (`ACCEPT`, `RAISE` ou `FOLD`),
> **para que** o escalonamento de apostas siga fielmente as regras do Truco sem permitir que a mesma dupla aumente duas vezes seguidas.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o valor atual da mão é `1` e é o turno de um jogador da Dupla 1, **quando** ele envia `TRUCO_REQUEST`, **então** o servidor trava novas jogadas (`bet_pending = True`, `proposed_value = 3`, `waiting_team = 2`) e faz *broadcast* de `TRUCO_REQUEST` para a sala.
* **Dado que** a aposta está pendente para a Dupla 2, **quando** um jogador da Dupla 2 responde `TRUCO_RESPONSE (action: "ACCEPT")`, **então** `hand_value` passa a `3`, `last_raiser_team` torna-se `1`, `bet_pending` volta a `False` e o turno é desbloqueado.
* **Dado que** a aposta está pendente para a Dupla 2, **quando** um jogador da Dupla 2 responde `TRUCO_RESPONSE (action: "FOLD")`, **então** a mão encerra imediatamente dando os pontos anteriores (`1`, `3`, `6` ou `9`) à Dupla 1.
* **Dado que** a aposta está pendente para a Dupla 2, **quando** um jogador da Dupla 2 responde `TRUCO_RESPONSE (action: "RAISE")`, **então** o valor proposto sobe para o próximo degrau (`3 -> 6 -> 9 -> 12`) e a decisão inverte para a Dupla 1.
* **Dado que** `last_raiser_team == 1`, **quando** a Dupla 1 tentar pedir aumento novamente sem a Dupla 2 ter pedido antes, **então** o servidor deve rejeitar com `ERROR (code: CANNOT_RAISE_CONSECUTIVELY)`.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "TRUCO_RESPONSE",
  "room_id": "TRUC-04",
  "player_id": "P2",
  "payload": {
    "action": "RAISE"
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
{
  "type": "TRUCO_REQUEST",
  "room_id": "TRUC-04",
  "player_id": "P2",
  "seq": 31,
  "timestamp": "2026-12-07T23:35:02.410Z",
  "payload": {
    "proposed_value": 6,
    "current_value": 3,
    "requested_by_team": 2,
    "waiting_team": 1
  }
}
```

**5. Componentes Envolvidos**
* `server/game/engine.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* Se os dois jogadores da dupla desafiada enviarem `TRUCO_RESPONSE` quase simultaneamente (ex.: `P2` clica em `ACCEPT` e `P4` clica em `FOLD`), o `asyncio.Lock` da sala garante que apenas a **primeira resposta** processada tem efeito e a segunda é descartada limpidamente (`BET_ALREADY_RESOLVED`).
* O chat público continua liberado enquanto `bet_pending == True` para que os parceiros possam conversar abertamente (ex.: *"aceita?"*).

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #11 e Issue #12.
* **Bloqueia:** Issues #09, #14, #18, #22 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Testar sequência completa `1 -> 3 (RAISE) -> 6 (ACCEPT)` e validar que `hand_value == 6`.
2. Testar `PLAY_CARD` enquanto `bet_pending == True` e confirmar rejeição (`BET_PENDING`).
3. Testar corrida com `P2` e `P4` respondendo simultaneamente e confirmar apenas 1 resolução válida.

**10. Definição de Pronto (Definition of Done - DoD)**
* Escalonamento completo `3/6/9/12`, trava de turno, proteção contra aumento consecutivo e resolução atômica implementados e testados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Alta.

**12. Etiquetas (Labels)**
`backend`, `truco`, `apostas`, `concorrencia`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RF06, RNF02.
* Seção 1.2, Seção 6 e Seção 7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #14: [Backend] Regras Especiais de Fim de Partida: Mão de 10/11 e Mão de Ferro**

**1. História de Usuário (User Story)**
> **Como** jogador disputando os pontos decisivos do Truco,
> **eu quero** que o servidor aplique automaticamente as regras de **Mão de 11** (quando apenas uma dupla está com 11 pontos) e **Mão de Ferro** (quando ambas as duplas estão empatadas em 11x11),
> **para que** o jogo entregue a experiência autêntica prometida no Mini GDD.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** apenas uma dupla está com `11` pontos no início da mão (*Mão de 11*), **quando** o servidor distribui as cartas (`HAND_DEALT`), **então** os dois jogadores da dupla com 11 pontos devem receber também as cartas do parceiro (`partner_cards`), a mão vale inicialmente `3` pontos se aceita, pedidos de Truco ficam bloqueados (ou resultam em derrota da dupla que trucar) e a dupla de 11 pode decidir `ACCEPT_MAO_11` ou `FOLD_MAO_11` (dando 1 ponto ao adversário).
* **Dado que** ambas as duplas estão com `11 x 11` (*Mão de Ferro*), **quando** a mão inicia, **então** o servidor envia `HAND_DEALT` com `is_mao_de_ferro: true` e cartas mascaradas (`["??", "??", "??"]`) para os clientes (mantendo as cartas reais apenas no servidor), proibindo pedidos de Truco e revelando cada carta apenas no momento em que é jogada na mesa.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "HAND_DEALT",
  "room_id": "TRUC-04",
  "player_id": "P1",
  "seq": 88,
  "payload": {
    "mode": "MAO_DE_FERRO",
    "vira": "7S",
    "cards": ["HIDDEN_0", "HIDDEN_1", "HIDDEN_2"],
    "partner_cards": null
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[SPECIAL_HAND] Sala TRUC-04 entrou em MAO DE FERRO (11 x 11) -> Cartas mascaradas no envio unicast!
[PLAY] P1 jogou HIDDEN_0 -> Servidor revelou carta real: QC (Zap)
```

**5. Componentes Envolvidos**
* `server/game/engine.py`
* `server/protocol/payloads.py`

**6. Considerações Técnicas e Arquitetura**
* Na Mão de Ferro, mascarar as cartas reais no servidor enviando apenas slots (`HIDDEN_0..2`) garante que mesmo inspecionando pacotes WebSocket nenhum jogador consiga ver suas próprias cartas antes de baixá-las — excelente demonstração de servidor autoritativo.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #11, Issue #12 e Issue #13.
* **Bloqueia:** Issue #21 e Issue #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Configurar via teste unitário placar `11 x 8` e verificar envio de `partner_cards` apenas para a dupla de 11 e opção de aceitar/correr.
2. Configurar placar `11 x 11` e verificar que nenhum cliente recebe os códigos reais das cartas antes do `PLAY_CARD`.

**10. Definição de Pronto (Definition of Done - DoD)**
* Mão de 11 e Mão de Ferro implementadas no motor autoritativo com testes unitários dedicados.

**11. Prioridade e Severidade**
* **Prioridade:** Média.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`backend`, `truco`, `regras-especiais`, `seguranca`, `victor-angelo`.

**13. Documentação Relacionada**
* Requisitos RF07, RNF03.
* Seção 1.1 (*com suporte a Mão de 10/11 e Mão de Ferro*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

# ⚡ Grupo 4: Canais Assimétricos, Sinais Secretos, Interceptação (`1.0s`) e Chat Público

### **Issue #15: [Backend] Roteamento Assimétrico de Sinais Secretos (8 Tipos, Limite 2/Mão, Cooldown 6s e 20% de Falha para o Parceiro)**

**1. História de Usuário (User Story)**
> **Como** jogador querendo informar ao meu parceiro qual Manilha, qual carta alta (`Ás`, `2` ou `3`) ou mão fraca eu possuo assumindo o risco real de comunicação,
> **eu quero** disparar um dos 8 sinais secretos assíncronos para que o servidor valide minhas cotas (máx. 2/mão e cooldown de 6s), aplique uma chance autoritativa de **20% de falha na entrega ao parceiro** (80% de sucesso em `SECRET_SIGNAL_DELIVERED`) e envie **sempre** o alerta relâmpago sem conteúdo aos adversários (`OPPONENT_SIGNAL_ALERT`),
> **para que** o jogo demonstre comunicação assíncrona com visibilidade assimétrica e falha probabilística de entrega (onde os oponentes ainda podem interceptar mesmo quando o parceiro não recebe o sinal).

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** `P1` (Dupla 1) envia `SECRET_SIGNAL` com qualquer um dos 8 tipos válidos (`MANILHA_ZAP`, `MANILHA_COPAS`, `MANILHA_ESPADILHA`, `MANILHA_OUROS`, `HIGH_CARD_ACE`, `HIGH_CARD_2`, `HIGH_CARD_3`, `WEAK_HAND`), **quando** o servidor valida a ação dentro do lock da sala, **então**:
  - O servidor sorteia `partner_delivered = (rng.random() >= 0.20)` (80% entrega, 20% falha).
  - Se `partner_delivered == True`, apenas `P3` (parceiro) recebe `SECRET_SIGNAL_DELIVERED` contendo `from_player: "P1"` e `signal_type`.
  - Se `partner_delivered == False` (20% de falha), `P3` **não** recebe `SECRET_SIGNAL_DELIVERED` (o evento é auditado no servidor com `partner_delivered: false`), mas a cota da mão e o cooldown de 6s de `P1` ainda são consumidos.
  - Em **100% dos casos** (independentemente de `partner_delivered`), apenas `P2` e `P4` (adversários) recebem `OPPONENT_SIGNAL_ALERT` contendo `window_id` e `expires_at`, **sem** revelar `from_player` nem `signal_type`, mantendo a janela de interceptação de `1.0s` totalmente ativa para os oponentes descobrirem o sinal real.
* **Dado que** `P1` já enviou 1 sinal há 3 segundos, **quando** tentar enviar outro sinal antes de completar 6 segundos, **então** o servidor deve rejeitar com `ERROR (code: SIGNAL_COOLDOWN, retry_after_ms)`.
* **Dado que** `P1` já enviou 2 sinais na mão atual, **quando** tentar enviar o 3º sinal na mesma mão, **então** o servidor deve rejeitar com `ERROR (code: SIGNAL_HAND_LIMIT_REACHED)`.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "SECRET_SIGNAL",
  "room_id": "TRUC-04",
  "player_id": "P1",
  "payload": {
    "signal_type": "MANILHA_COPAS"
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
// Entregue EXCLUSIVAMENTE a P3 (Unicast):
{
  "type": "SECRET_SIGNAL_DELIVERED",
  "room_id": "TRUC-04",
  "player_id": "P3",
  "seq": 44,
  "timestamp": "2026-12-07T23:39:10.400Z",
  "payload": {
    "from_player": "P1",
    "signal_type": "MANILHA_COPAS"
  }
}
```
```json
// Entregue EXCLUSIVAMENTE a P2 e P4 (Multicast Seletivo):
{
  "type": "OPPONENT_SIGNAL_ALERT",
  "room_id": "TRUC-04",
  "player_id": "SERVER",
  "seq": 44,
  "timestamp": "2026-12-07T23:39:10.400Z",
  "payload": {
    "window_id": "WIN-09",
    "duration_ms": 1000,
    "expires_at": "2026-12-07T23:39:11.400Z"
  }
}
```

**5. Componentes Envolvidos**
* `server/game/signals.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* O jogador pode blefar no sinal secreto (ex.: sinalizar `MANILHA_ZAP` mesmo sem possuir o Zap, ou enviar sinal a qualquer momento da mão), portanto o servidor **não** bloqueia o sinal por posse da carta, apenas valida cota (`<= 2/mão`) e cooldown (`6.0s`).
* Os contadores de sinais por mão são zerados automaticamente no início de cada nova mão.

**7. Mockups ou Referências Visuais**
```plaintext
[ P1 ] --SECRET_SIGNAL(HIGH_CARD_3)--> [ SERVIDOR AUTORITATIVO ]
                                            |                 |
                80%: Unicast (conteudo real)|                 | 100%: Multicast Seletivo (so alerta)
                20%: Falha (nao entregue)   v                 v
                                         [ P3 ]         [ P2 ] & [ P4 ]
                                      (Parceiro)   (Adversarios podem interceptar!)
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #02, Issue #04, Issue #05 e Issue #06.
* **Bloqueia:** Issues #16, #18, #23 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Disparar `SECRET_SIGNAL` de `P1` (com RNG fixado para sucesso 80%) e verificar que `P3` recebeu o sinal, enquanto `P2` e `P4` receberam apenas `window_id` sem `signal_type` ou `from_player`.
2. Fixar o RNG para o caso de falha (20%) e verificar que `P3` **não** recebe `SECRET_SIGNAL_DELIVERED`, mas `P2` e `P4` **recebem** `OPPONENT_SIGNAL_ALERT` e conseguem interceptar o sinal real normalmente dentro de `1.0s`.
3. Disparar segundo sinal após 2s e validar erro `SIGNAL_COOLDOWN`; aguardar 6s, disparar o 2º sinal (sucesso), aguardar 6s e tentar o 3º sinal na mesma mão (erro `SIGNAL_HAND_LIMIT_REACHED`).

**10. Definição de Pronto (Definition of Done - DoD)**
* Os 8 tipos de sinal, limite de 2/mão, cooldown de 6s, falha probabilística de 20% para o parceiro e roteamento assimétrico rigoroso implementados, auditados em log e testados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica (diferencial central do projeto).

**12. Etiquetas (Labels)**
`backend`, `sinais-secretos`, `multicast`, `assimetria`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF08, RF09, RNF01, RNF03.
* Seção 1.2, Seção 5.1 e Seção 7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #16: [Backend] Janela Relâmpago de Interceptação (`1.0s` + Tolerância), Controle de Corrida e Sorteio 90%/10%**

**1. História de Usuário (User Story)**
> **Como** adversário atento à mesa tentando flagrar um sinal secreto rival,
> **eu quero** clicar/apertar `Space` em até `1.0s` (`INTERCEPT_CLICK`) e receber do servidor — exclusivamente em *unicast* — um conjunto embaralhado de **4 sinais candidatos (1 real + 3 ruídos)** em 90% das vezes ou **apenas 1 sinal (100% real)** em 10% das vezes,
> **para que** a mecânica de reflexo e dedução funcione com temporização autoritativa e sem vazamento de dados no cliente.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** uma janela `WIN-09` foi aberta em `created_at` (relógio monotônico `time.monotonic()` no servidor), **quando** um adversário elegível (`P2` ou `P4`) envia `INTERCEPT_CLICK(window_id: "WIN-09")` com tempo decorrido `<= 1000ms + INTERCEPT_GRACE_MS` (padrão `150ms`), **então** o servidor deve aceitar a interceptação e responder via *unicast* (`INTERCEPT_RESULT`).
* **Dado que** a interceptação foi aceita no prazo, **quando** executada a rolagem probabilística autoritativa no servidor:
  - Em **90% dos casos** (`exact_match: false`): o servidor sorteia 3 tipos falsos distintos do sinal real dentre os 7 restantes, mistura com o sinal real e retorna `candidates` com **4 itens embaralhados**.
  - Em **10% dos casos** (`exact_match: true`): o servidor retorna `candidates` com **apenas 1 item** (o sinal verdadeiro) indicando *Leitura Perfeita*.
* **Dado que** `P2` e `P4` clicam simultaneamente dentro da janela de `1.0s`, **quando** processados sob o `asyncio.Lock` da sala, **então** cada adversário pode interceptar no máximo 1 vez por `window_id` (cliques duplicados do mesmo jogador retornam `ALREADY_ATTEMPTED`) e cada um recebe sua própria rolagem independente.
* **Dado que** nenhum adversário clicou antes de `expires_at` (ou um clique chega após o prazo), **quando** a janela expira, **então** cliques tardios recebem `INTERCEPT_RESULT (intercepted: false, reason: "EXPIRED")` e o timer de expiração encerra a janela silenciosamente (`INTERCEPT_EXPIRED`).

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/game/signals.py
def roll_intercept_candidates(true_signal: SignalType, rng: random.Random) -> tuple[bool, list[str]]:
    if rng.random() < 0.10:
        return True, [true_signal.value]
    decoys = [s.value for s in SignalType if s != true_signal]
    picked = rng.sample(decoys, 3) + [true_signal.value]
    rng.shuffle(picked)
    return False, picked
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
// Caso 10% (Leitura Limpa):
{
  "type": "INTERCEPT_RESULT",
  "room_id": "TRUC-04",
  "player_id": "P2",
  "seq": 46,
  "payload": {
    "window_id": "WIN-09",
    "intercepted": true,
    "exact_match": true,
    "elapsed_ms": 380,
    "candidates": ["MANILHA_COPAS"]
  }
}
```

**5. Componentes Envolvidos**
* `server/game/signals.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* Usar `time.monotonic()` para validar a duração de `1.0s + grace_ms` evita bugs causados por ajustes de NTP no relógio do sistema operacional.
* A função `roll_intercept_candidates` recebe `rng` injetável para permitir testes determinísticos em `pytest` validando tanto a distribuição 90%/10% quanto o caso exato.
* Um jogador da própria dupla do emissor (`P1` ou `P3`) que tentar enviar `INTERCEPT_CLICK` deve ser rejeitado com `NOT_ELIGIBLE_INTERCEPTOR`.

**7. Mockups ou Referências Visuais**
```plaintext
t = 0.00s : P1 envia SECRET_SIGNAL -> Servidor abre WIN-09 (deadline = 1.00s + 0.15s)
t = 0.42s : P2 envia INTERCEPT_CLICK -> Lock adquirido -> <= 1.15s? SIM -> 90% (4 opcoes) / 10% (1 opcao)
t = 0.65s : P4 envia INTERCEPT_CLICK -> Lock adquirido -> <= 1.15s? SIM -> Rolagem propria para P4
t = 1.25s : Clique tardio            -> Lock adquirido -> <= 1.15s? NAO -> INTERCEPT_RESULT (expired)
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #06 e Issue #15.
* **Bloqueia:** Issues #18, #23 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Rodar teste estatístico de 10.000 chamadas a `roll_intercept_candidates` verificando ~10% de `len == 1` (contendo o sinal real) e ~90% de `len == 4` (sempre contendo o sinal real + 3 falsos únicos).
2. Testar clique em `t = 0.3s` (aceito), clique duplicado do mesmo jogador (rejeitado) e clique em `t = 1.3s` (expirado).

**10. Definição de Pronto (Definition of Done - DoD)**
* Janela autoritativa de `1.0s`, tolerância configurável, proteção contra corrida/duplicidade e sorteio 90%/10% implementados e testados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `interceptacao`, `concorrencia`, `temporizacao`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF10, RNF02, RNF03.
* Seção 1.2, Seção 5.2 e Seção 7.3 (Item 1 — *Condição de Corrida na Janela de 1 Segundo*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #17: [Backend] Canal de Chat Público da Mesa (`CHAT_MESSAGE` / `CHAT_BROADCAST`) com *Rate Limiting***

**1. História de Usuário (User Story)**
> **Como** jogador querendo provocar os adversários, blefar ou perguntar abertamente ao meu parceiro *"faz essa?"*,
> **eu quero** enviar mensagens de texto livre no chat público da mesa que sejam distribuídas em *broadcast* para os 4 participantes com controle de *flood* (máx. 3 msgs a cada 5s e 140 caracteres),
> **para que** o jogo tenha interação social realista sem permitir spam ou travamento da sala.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** qualquer jogador da sala envia `CHAT_MESSAGE` com texto válido (`1` a `140` caracteres após `strip()`), **quando** o *rate limiter* aprova a mensagem, **então** o servidor atribui `seq` lógico e envia `CHAT_BROADCAST` para todos os 4 jogadores da sala contendo `sender_id`, `nickname`, `text` e `timestamp`.
* **Dado que** um jogador enviou 3 mensagens nos últimos 5 segundos (janela deslizante), **quando** enviar a 4ª mensagem antes de completar 5s da mais antiga, **então** o servidor deve rejeitar com `ERROR (code: CHAT_RATE_LIMITED, retry_after_ms)` apenas para o remetente, sem poluir o broadcast.
* **Dado que** um jogador envia texto vazio ou acima de 140 caracteres, **quando** validado no servidor, **então** a mensagem deve ser rejeitada (ou truncada/validada com erro `CHAT_INVALID_LENGTH`) e sanitizada contra injeção de HTML no cliente.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```json
{
  "type": "CHAT_MESSAGE",
  "room_id": "TRUC-04",
  "player_id": "P1",
  "payload": {
    "text": "E ai parceiro, faz essa rodada?"
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```json
{
  "type": "CHAT_BROADCAST",
  "room_id": "TRUC-04",
  "player_id": "SERVER",
  "seq": 47,
  "timestamp": "2026-12-07T23:39:15.100Z",
  "payload": {
    "sender_id": "P1",
    "nickname": "Victor",
    "text": "E ai parceiro, faz essa rodada?"
  }
}
```

**5. Componentes Envolvidos**
* `server/game/chat.py`
* `server/core/room.py`

**6. Considerações Técnicas e Arquitetura**
* Utiliza `collections.deque` por jogador armazenando timestamps `time.monotonic()` das últimas 3 mensagens para *rate limiting* $O(1)$.
* O chat permanece ativo mesmo durante `bet_pending == True` ou janela de interceptação aberta, reforçando a demonstração de canais paralelos.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #02, Issue #04, Issue #05 e Issue #06.
* **Bloqueia:** Issues #18, #24 e #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Enviar 3 mensagens seguidas via `P1` e confirmar `CHAT_BROADCAST` recebido pelos 4 clientes.
2. Enviar a 4ª mensagem imediatamente e confirmar erro `CHAT_RATE_LIMITED`.
3. Aguardar 5 segundos e confirmar que novas mensagens voltam a ser aceitas.

**10. Definição de Pronto (Definition of Done - DoD)**
* Broadcast de chat, limite de 140 caracteres e *rate limit* de 3 msgs/5s implementados e testados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`backend`, `chat`, `broadcast`, `rate-limit`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF11, RNF01.
* Seção 5.3 e Seção 7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #18: [Backend] Validação de Precedência Temporal e Serialização Concorrente entre Chat, Sinal, Interceptação e Truco**

**1. História de Usuário (User Story)**
> **Como** Guilherme Magan integrando todos os fluxos assíncronos da sala,
> **eu quero** garantir regras explícitas de precedência temporal e serialização sob `asyncio.Lock` quando chat, sinal secreto, clique de interceptação, pedido de Truco e jogada de carta ocorrem simultaneamente,
> **para que** não existam estados corrompidos, *deadlocks* ou violações de ordenação causal em nenhum cenário de alta concorrência.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** `P1` pede Truco (`TRUCO_REQUEST`) e no mesmo instante `P2` envia `PLAY_CARD` e `P3` envia `CHAT_MESSAGE`, **quando** o servidor serializa os 3 eventos no `asyncio.Lock` da sala, **então**:
  - Se `TRUCO_REQUEST` adquirir o lock primeiro, `PLAY_CARD` de `P2` é rejeitado (`BET_PENDING`), enquanto `CHAT_MESSAGE` de `P3` é entregue normalmente em *broadcast* com `seq` subsequente.
  - Se `PLAY_CARD` adquirir o lock primeiro, a carta é validada e só então `TRUCO_REQUEST` é avaliado sobre o novo estado da mesa.
* **Dado que** uma janela de interceptação (`WIN-09`) está aberta enquanto uma rodada é resolvida ou um Truco é pedido, **quando** um adversário envia `INTERCEPT_CLICK` dentro de `1.0s`, **então** o clique continua sendo avaliado normalmente sem ser bloqueado pelo estado de `bet_pending`.
* **Dado que** uma mão termina (`HAND_FINISHED`), **quando** a transição de mão ocorre, **então** quaisquer janelas de interceptação ainda pendentes da mão anterior são invalidadas limpidamente sem lançar exceções nos callbacks de timer.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```python
# server/core/room.py — Dispatcher centralizado com precedencia explicita
async def handle_envelope(self, envelope: Envelope) -> None:
    async with self.lock:
        if self.status == RoomStatus.PAUSED_RECONNECT and envelope.type not in ALLOWED_WHILE_PAUSED:
            await self._send_error(envelope.player_id, "ROOM_PAUSED")
            return
        # Despacho deterministico por tipo com atribuicao atomica de self.next_seq()
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[TRUC-04] [seq=50] TRUCO_REQUEST (P1) -> bet_pending=True (valor proposto: 3)
[TRUC-04] [seq=51] PLAY_CARD (P2)     -> REJEITADO (BET_PENDING)
[TRUC-04] [seq=52] CHAT_BROADCAST (P3)-> "Aceita logo!" (permitido durante aposta)
[TRUC-04] [seq=53] INTERCEPT_CLICK(P4)-> ACEITO (janela WIN-09 aberta, elapsed=510ms)
```

**5. Componentes Envolvidos**
* `server/core/room.py`
* `server/core/dispatcher.py`

**6. Considerações Técnicas e Arquitetura**
* Define uma tabela explícita de permissões por estado da sala (`PLAYING`, `BET_PENDING`, `PAUSED_RECONNECT`, `MATCH_FINISHED`) evitando condicionais espalhadas e bugs de estado inválido.
* Garante que nenhum *background task* (ex.: timer de expiração de `1.0s` ou timer de 30s de reconexão) mute o estado da sala sem adquirir `self.lock`.

**7. Mockups ou Referências Visuais**
| Estado da Sala | `PLAY_CARD` | `TRUCO_REQUEST` | `TRUCO_RESPONSE` | `SECRET_SIGNAL` / `INTERCEPT_CLICK` | `CHAT_MESSAGE` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `PLAYING` | Permitido (turno) | Permitido | Rejeitado | Permitido | Permitido |
| `BET_PENDING` | Bloqueado | Bloqueado | Permitido (alvo) | Permitido | Permitido |
| `PAUSED_RECONNECT` | Bloqueado | Bloqueado | Bloqueado | Bloqueado | Permitido |
| `MATCH_FINISHED` | Bloqueado | Bloqueado | Bloqueado | Bloqueado | Permitido |

**8. Dependências e Bloqueios**
* **Depende de:** Issues #06, #08, #13, #15, #16 e #17.
* **Bloqueia:** Issue #25.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Disparar rajada concorrente (`asyncio.gather`) misturando `TRUCO_REQUEST`, `PLAY_CARD`, `SECRET_SIGNAL`, `INTERCEPT_CLICK` e `CHAT_MESSAGE` na mesma sala.
2. Verificar invariantes: `seq` sem buracos/duplicatas, zero exceções não tratadas e matriz de permissões respeitada.

**10. Definição de Pronto (Definition of Done - DoD)**
* Matriz de estados/precedência implementada no dispatcher central da sala com 100% de proteção por `asyncio.Lock`.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`backend`, `concorrencia`, `maquina-de-estados`, `serializacao`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisito RNF02.
* Seção 1.3 e Seção 7.3 (Item 2 — *Concorrência entre Chat, Sinal e Pedido de Truco*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

# 🖥️ Grupo 5: Cliente Web da Mesa, HUD, Controles e Feedback Visual

### **Issue #19: [Frontend] Camada de Comunicação WebSocket do Cliente, Reconexão Automática e Despacho de Eventos**

**1. História de Usuário (User Story)**
> **Como** Guilherme Magan construindo o cliente Web leve do TrucoNet,
> **eu quero** um módulo JavaScript (`client/js/wsClient.js`) que encapsule a conexão WebSocket, responda automaticamente aos `PING`s de *heartbeat* com `PONG`, gerencie reconexão com o mesmo `player_id` e despache eventos recebidos para a UI via padrão Observer,
> **para que** a interface gráfica fique totalmente desacoplada dos detalhes de rede e sobreviva a quedas rápidas de conexão.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o usuário abre o cliente Web em `http://localhost:8000`, **quando** `wsClient.connect(playerId)` é chamado, **então** ele deve conectar dinamicamente em `ws://<host>/ws/<playerId>` (ou `wss://` sob HTTPS) e atualizar o indicador de status de conexão na tela.
* **Dado que** o servidor envia `{ "type": "PING" }`, **quando** o cliente recebe a mensagem, **então** `wsClient` deve responder imediatamente `{ "type": "PONG" }` sem interferir na renderização da mesa.
* **Dado que** o socket cai inesperadamente durante uma partida, **quando** o evento `onclose` dispara, **então** o cliente deve exibir um banner de reconexão e tentar reconectar automaticamente com *backoff* curto (`1s`, `2s`, `3s`) dentro da janela de `30s` usando o mesmo `player_id` e `room_id`.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```javascript
// client/js/wsClient.js
export class TrucoWSClient extends EventTarget {
  send(type, payload = {}) {
    const envelope = {
      type,
      room_id: this.roomId,
      player_id: this.playerId,
      seq: 0,
      timestamp: new Date().toISOString(),
      payload,
    };
    this.socket.send(JSON.stringify(envelope));
  }
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[CLIENT-WS] Conectado em ws://localhost:8000/ws/P1
[CLIENT-WS] Recebido seq=14 type=TABLE_UPDATE -> Evento despachado para HUD
[CLIENT-WS] PING recebido -> PONG enviado (RTT estimado: 4ms)
```

**5. Componentes Envolvidos**
* `client/js/wsClient.js`
* `client/js/state.js`

**6. Considerações Técnicas e Arquitetura**
* Usar `EventTarget` nativo do navegador elimina dependências externas (zero build step obrigatório, abre direto no navegador).
* Armazenar `player_id` e `room_id` em `sessionStorage` permite que o usuário dê `F5` na aba durante a demonstração e reconecte automaticamente na mesma vaga da sala!

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issue #02, Issue #05 e Issue #08.
* **Bloqueia:** Issues #20, #21, #22, #23 e #24.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Abrir `http://localhost:8000` com o DevTools na aba *Network -> WS*.
2. Confirmar handshake `101 Switching Protocols`, troca automática de `PING`/`PONG` e envio de envelopes JSON válidos.
3. Simular desconexão (reiniciar servidor ou recarregar aba) e verificar reconexão automática.

**10. Definição de Pronto (Definition of Done - DoD)**
* Cliente WS implementado com suporte a *heartbeat*, despacho por `EventTarget`, reconexão via `sessionStorage` e tratamento de `ERROR`.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`frontend`, `websockets`, `javascript`, `reconexao`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF14, RNF01.
* Seção 7.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #20: [Frontend] Tela de Lobby, Entrada na Fila de Matchmaking, Seleção de Sala e Modo com Bots**

**1. História de Usuário (User Story)**
> **Como** jogador acessando o TrucoNet no navegador,
> **eu quero** uma tela inicial de Lobby limpa onde eu informe meu apelido, escolha entrar na fila pública, entrar em uma sala por código (ex.: `TRUC-04`) ou jogar imediatamente com bots,
> **para que** seja rápido e intuitivo conectar 4 janelas lado a lado durante os testes e a apresentação ao professor.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o jogador acessa a página inicial, **quando** preenche o campo `Apelido` (obrigatório) e clica em **Entrar na Mesa**, **então** o cliente conecta ao WebSocket e envia `JOIN_QUEUE` com `nickname`, `room_code` (opcional) e `fill_with_bots` (checkbox).
* **Dado que** menos de 4 jogadores entraram na sala, **quando** o servidor envia status de espera, **então** o Lobby deve exibir em tempo real o contador de participantes conectados (`2/4 jogadores aguardando...`) e a lista de apelidos na sala.
* **Dado que** o servidor emite `ROOM_READY`, **quando** o cliente recebe o evento, **então** o Lobby transita automaticamente para a tela da Mesa de Jogo exibindo a composição das duas duplas.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```html
<!-- Trecho de client/index.html (Tela de Lobby) -->
<section id="lobby-screen" class="panel">
  <h1>TrucoNet: Blefe &amp; Sinal</h1>
  <input id="input-nickname" type="text" maxlength="20" placeholder="Seu apelido (ex: Jogador 1)" required />
  <input id="input-room-code" type="text" maxlength="12" placeholder="Codigo da sala (opcional, ex: TRUC-04)" />
  <label><input id="chk-bots" type="checkbox" /> Preencher vagas com Bots (teste solo)</label>
  <button id="btn-join">Entrar na Mesa</button>
  <p id="lobby-status">Desconectado</p>
</section>
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[LOBBY] Conectado como "Victor" -> Aguardando jogadores na sala TRUC-04 (3/4)...
[LOBBY] ROOM_READY recebido! Dupla 1: Victor + Lucas | Dupla 2: Ana + Bia -> Abrindo mesa.
```

**5. Componentes Envolvidos**
* `client/index.html`
* `client/js/lobby.js`
* `client/css/styles.css`

**6. Considerações Técnicas e Arquitetura**
* Suporta parâmetros via URL (`?nick=P1&room=TRUC-04&auto=1`) para permitir que o script de apresentação abra 4 abas já posicionadas e prontas na mesma sala em segundos.

**7. Mockups ou Referências Visuais**
```plaintext
+--------------------------------------------------+
|             TRUCONET: BLEFE & SINAL              |
|   Sistema Distribuido de Truco 2v2 (UTFPR)       |
|                                                  |
|  Apelido: [ Victor              ]                |
|  Sala:    [ TRUC-04 (opcional)  ]                |
|  [ ] Preencher vagas com Bots                    |
|                                                  |
|             [   ENTRAR NA MESA   ]               |
|  Status: Aguardando jogadores (3/4)...           |
+--------------------------------------------------+
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #07, Issue #09 e Issue #19.
* **Bloqueia:** Issue #21 e Issue #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Abrir 4 abas do navegador com `?nick=Jog1&room=DEMO` até `Jog4`.
2. Verificar o incremento `1/4 -> 2/4 -> 3/4 -> 4/4` e a transição simultânea para a mesa de jogo.
3. Abrir 1 aba com "Preencher vagas com Bots" marcado e confirmar início imediato.

**10. Definição de Pronto (Definition of Done - DoD)**
* Tela de Lobby responsiva, suporte a query params para demo rápida e transição limpa ao receber `ROOM_READY`.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`frontend`, `lobby`, `ui`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF01, RF02, RF12.
* Seção 6 e Seção 8.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #21: [Frontend] Interface Top-Down da Mesa de Truco (Placar, Vira/Manilhas, Mão Privada, Centro e Cartas Ocultas)**

**1. História de Usuário (User Story)**
> **Como** jogador participando de uma partida de TrucoNet,
> **eu quero** visualizar a mesa em perspectiva Top-Down fiel ao mockup do Mini GDD — com cabeçalho de sala/placar/valor da mão/Vira/Manilhas, meu parceiro no topo, adversários nas laterais com verso de cartas, centro da mesa e minhas 3 cartas privadas na base,
> **para que** toda informação tática seja legível mesmo quando 4 janelas estiverem abertas lado a lado na tela durante a apresentação.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o cliente recebe `ROOM_READY`, `HAND_DEALT` e `TABLE_UPDATE`, **quando** a mesa é renderizada, **então** ela deve rotacionar os assentos relativamente ao jogador local (jogador local sempre na base, parceiro no topo, adversários à esquerda e à direita).
* **Dado que** a *Vira* é `7♠`, **quando** o cabeçalho é atualizado, **então** deve exibir `VIRA: [7♠]` e destacar visualmente as 4 Manilhas (`Q♣ Zap`, `Q♥ Copas`, `Q♠ Espadilha`, `Q♦ Ouros`), aplicando um destaque dourado especial sobre qualquer Manilha presente na mão privada do jogador.
* **Dado que** é o turno do jogador local, **quando** `current_turn == playerId`, **então** um indicador visual claro (borda pulsante + texto `"SUA VEZ"`) deve destacar o turno ativo.
* **Dado que** a sala entra em `MAO_DE_FERRO` ou `PAUSED_RECONNECT`, **quando** o estado é recebido, **então** as cartas da Mão de Ferro devem aparecer viradas para baixo (clicáveis por slot) e o estado de pausa deve exibir um overlay com contagem regressiva de 30s.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```javascript
// client/js/tableView.js
export function mapRelativeSeats(players, myPlayerId) {
  const mySeat = players.find(p => p.player_id === myPlayerId).seat;
  return {
    bottom: players.find(p => p.seat === mySeat),
    left:   players.find(p => p.seat === (mySeat + 1) % 4),
    top:    players.find(p => p.seat === (mySeat + 2) % 4),
    right:  players.find(p => p.seat === (mySeat + 3) % 4),
  };
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[UI-TABLE] Mesa renderizada para P1 (bottom) | Parceiro: P3 (top) | Adversarios: P2 (left), P4 (right)
[UI-TABLE] Placar: Nos [06] x [04] Eles | Mao: 3 PTS | Vira: 7♠
```

**5. Componentes Envolvidos**
* `client/index.html`
* `client/js/tableView.js`
* `client/css/table.css`

**6. Considerações Técnicas e Arquitetura**
* Layout em CSS Grid responsivo projetado especificamente para ficar legível tanto em janela maximizada quanto em 4 quadrantes (`960x540` cada em monitor Full HD) durante o vídeo de demonstração.
* Naipes estilizados com cores de alto contraste (vermelho para `♥/♦`, escuro/branco para `♣/♠`) sobre feltro verde-escuro de mesa de baralho.

**7. Mockups ou Referências Visuais**
* Referência direta ao mockup da **Seção 3 do Mini GDD** (`mini_gdd_truco_distribu_do.md`, linhas 58–86).

**8. Dependências e Bloqueios**
* **Depende de:** Issue #11, Issue #14, Issue #19 e Issue #20.
* **Bloqueia:** Issues #22, #23 e #24.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Abrir 4 janelas na mesma sala e verificar que em cada janela o respectivo jogador aparece na base e seu parceiro no topo.
2. Confirmar que cada janela exibe apenas suas próprias 3 cartas e o verso (`🂠`) das cartas dos demais.
3. Redimensionar as 4 janelas em grade 2x2 e validar ausência de sobreposição de elementos.

**10. Definição de Pronto (Definition of Done - DoD)**
* Mesa Top-Down completa, responsiva em modo 4-janelas, com destaque de Manilhas, turno ativo, vazadas ganhas e estados especiais.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Alta.

**12. Etiquetas (Labels)**
`frontend`, `hud`, `ui`, `css`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisito RF12.
* Seção 3 (*Mockup Anotado da Interface da Mesa*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #22: [Frontend] Controles de Jogada, Modal de Resposta de Truco (3/6/9/12) e Atalhos de Teclado (`1-3`, `T`, `Y/N`)**

**1. História de Usuário (User Story)**
> **Como** jogador operando a partida com agilidade via mouse ou teclado,
> **eu quero** clicar nas minhas cartas ou pressionar `1`, `2`, `3` para baixá-las, pressionar `T` (ou botão) para pedir/aumentar Truco e usar `Y`/`N` (ou modal) para Aceitar, Aumentar ou Correr,
> **para que** o jogo tenha resposta imediata e cumpra integralmente o esquema de entradas especificado no Mini GDD.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** é o turno do jogador e o foco **não** está no campo de texto do chat, **quando** o jogador clica na carta `1`, `2` ou `3` (ou pressiona as teclas `1`, `2`, `3`), **então** o cliente envia `PLAY_CARD` com o código da carta correspondente.
* **Dado que** é o turno do jogador e o botão de Truco está habilitado, **quando** o jogador clica em **Pedir Truco / 6 / 9 / 12** (ou tecla `T`), **então** o cliente envia `TRUCO_REQUEST`.
* **Dado que** a dupla adversária pediu Truco (`waiting_team == myTeam`), **quando** o evento `TRUCO_REQUEST` chega, **então** um modal destacado deve aparecer exibindo os botões **Aceitar (`Y`)**, **Aumentar (`T`)** (se `< 12`) e **Correr (`N`)**, disparando `TRUCO_RESPONSE` imediatamente ao acionar.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```javascript
// client/js/controls.js
window.addEventListener("keydown", (e) => {
  if (document.activeElement?.id === "chat-input") return;
  if (["1", "2", "3"].includes(e.key)) playCardByIndex(Number(e.key) - 1);
  if (e.key.toLowerCase() === "t") requestOrRaiseTruco();
  if (e.key.toLowerCase() === "y") respondTruco("ACCEPT");
  if (e.key.toLowerCase() === "n") respondTruco("FOLD");
});
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[INPUT] Atalho '1' acionado -> Enviando PLAY_CARD (card=QC)
[INPUT] Modal de Truco (3 PTS) exibido -> Atalho 'Y' -> Enviando TRUCO_RESPONSE (ACCEPT)
```

**5. Componentes Envolvidos**
* `client/js/controls.js`
* `client/js/tableView.js`

**6. Considerações Técnicas e Arquitetura**
* Verificação obrigatória `document.activeElement === chatInput` impede que digitar `"t"`, `"y"`, `"n"` ou números no chat acione jogadas ou respostas de Truco acidentalmente.
* Botões indisponíveis no momento (ex.: fora do turno ou aumento bloqueado pela regra de aumento consecutivo) ficam visualmente desabilitados (`disabled`) com tooltip explicativo.

**7. Mockups ou Referências Visuais**
* Referência à tabela de atalhos da **Seção 4 do Mini GDD** (`1/2/3`, `T`, `Y/N`).

**8. Dependências e Bloqueios**
* **Depende de:** Issue #11, Issue #13 e Issue #21.
* **Bloqueia:** Issue #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Jogar uma carta clicando com o mouse e outra usando a tecla `1`.
2. Pressionar `T` para pedir Truco e responder na janela do adversário usando `Y` (Aceitar) e em outra mão `N` (Correr).
3. Digitar `"123 t y n"` dentro do input do chat e confirmar que nenhuma ação de jogo é disparada.

**10. Definição de Pronto (Definition of Done - DoD)**
* Paridade completa Mouse + Teclado para cartas e apostas, modal de Truco funcional e proteção de foco do chat validada.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`frontend`, `controles`, `ux`, `atalhos`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF06, RF13.
* Seção 4 (*Esquema de Entradas e Controles*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #23: [Frontend] Painel de Sinais Secretos (`Alt+1..8`), Banner do Parceiro e Alerta Relâmpago de Interceptação (`1.0s` / `Space`)**

**1. História de Usuário (User Story)**
> **Como** jogador utilizando a mecânica assinatura de *TrucoNet: Blefe & Sinal*,
> **eu quero** um painel com os 8 botões de sinais secretos (`Alt+1` a `Alt+8`) mostrando cooldown/cota restante, um banner privado destacando o sinal recebido do meu parceiro (quando entregue com sucesso nos 80%) e um botão/alerta relâmpago com barra regressiva de `1.0s` (ativável por clique ou `Space`) que exibe os 4 candidatos (90%) ou a leitura limpa de 1 sinal (10%),
> **para que** o diferencial distribuído do projeto brilhe visualmente durante o jogo e no vídeo de demonstração.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o jogador quer sinalizar ao parceiro, **quando** clica em um dos 8 botões (`Zap ♣`, `Copas ♥`, `Espadilha ♠`, `Ouros ♦`, `Ás`, `2`, `3`, `Mão Fraca`) ou usa `Alt+1` a `Alt+8`, **então** o cliente envia `SECRET_SIGNAL`, inicia o contador visual de cooldown (`6s`) e decrementa o indicador de cota da mão (`2 -> 1 -> 0`).
* **Dado que** o parceiro recebe `SECRET_SIGNAL_DELIVERED` (80% de sucesso), **quando** o evento chega no cliente, **então** um banner destacado (`★ PARCEIRO SINALIZOU: COPAS (Q♥)! ★` ou `★ PARCEIRO SINALIZOU: CARTA 3! ★`) deve aparecer apenas na tela do parceiro por 5 segundos; quando ocorrer a falha de 20%, nenhum banner é exibido ao parceiro.
* **Dado que** um adversário recebe `OPPONENT_SIGNAL_ALERT`, **quando** o evento chega, **então** o botão relâmpago (`⚡ ALGO ACONTECEU NA MESA! CLIQUE / SPACE AGORA!`) deve surgir com barra de progresso animada de `1.0s` a `0.0s`; ao clicar ou apertar `Space`, envia `INTERCEPT_CLICK(window_id)`.
* **Dado que** o cliente recebe `INTERCEPT_RESULT`, **quando** `intercepted: true`, **então**:
  - Se `exact_match: false`, exibe os **4 badges de suspeita** (`Suspeitas: [Zap ♣] [Copas ♥] [Carta 3] [Fraca]`).
  - Se `exact_match: true`, exibe o destaque especial dourado **★ LEITURA PERFEITA (10%): [Copas ♥] ★**.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```javascript
// client/js/signalsView.js
export function showInterceptAlert({ window_id, duration_ms }) {
  activeWindowId = window_id;
  alertBtn.classList.remove("hidden");
  startCountdownBar(duration_ms); // Animacao de 100% -> 0% em 1000ms
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[SIGNAL-UI] Alerta relampago aberto (window=WIN-09, 1000ms)
[SIGNAL-UI] Tecla Space pressionada em 340ms -> Enviando INTERCEPT_CLICK
[SIGNAL-UI] INTERCEPT_RESULT recebido -> Modo 90%: 4 suspeitas exibidas na tela
```

**5. Componentes Envolvidos**
* `client/js/signalsView.js`
* `client/css/signals.css`
* `client/js/controls.js`

**6. Considerações Técnicas e Arquitetura**
* O temporizador visual de `1.0s` no cliente é apenas cosmético para feedback de urgência; a aceitação real sempre depende do relógio autoritativo do servidor (`INTERCEPT_RESULT`).
* O alerta sonoro curto via Web Audio API (beep sintético sem precisar de arquivos MP3 externos) aumenta muito a percepção do reflexo de `1.0s` durante a demo!

**7. Mockups ou Referências Visuais**
```plaintext
[⚡] ALGO ACONTECEU NA MESA! [ CLIQUE / SPACE AGORA! (0.6s) ]
[██████████████░░░░░░░░░░]
-------------------------------------------------------------
Resultado (90%): Suspeitas: [Zap ♣] [Copas ♥] [Carta 3] [Fraca]
Resultado (10%): ★ LEITURA PERFEITA! Sinal Real: [Copas ♥] ★
```

**8. Dependências e Bloqueios**
* **Depende de:** Issue #15, Issue #16 e Issue #21.
* **Bloqueia:** Issue #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Na janela de `P1`, apertar `Alt+2` (Copas).
2. Confirmar que na janela de `P3` surge o banner privado de Copas, enquanto em `P2` e `P4` surge o alerta relâmpago de `1.0s`.
3. Pressionar `Space` em `P2` rapidamente e confirmar exibição dos 4 candidatos (ou 1 candidato nos 10%), deixando expirar em `P4` para confirmar o desaparecimento silencioso.

**10. Definição de Pronto (Definition of Done - DoD)**
* Painel de 8 sinais, atalhos `Alt+1..8`, banner do parceiro, alerta relâmpago `1.0s` (`Space`/clique) e renderização diferenciada de 4 opções vs. 1 opção implementados e testados.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`frontend`, `sinais-secretos`, `interceptacao`, `ux`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF08, RF09, RF10, RF12, RF13.
* Seção 3, Seção 4, Seção 5.1 e Seção 5.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #24: [Frontend] Painel de Chat Público da Mesa (`Enter`), Histórico de Eventos do Sistema e Feedback de *Rate Limit***

**1. História de Usuário (User Story)**
> **Como** jogador querendo conversar, provocar e blefar abertamente na mesa,
> **eu quero** um painel lateral de Chat Público sempre visível com atalho `Enter`, auto-scroll, mensagens de sistema (ex.: *"Mão #5 iniciada!"*, *"Jogador 4 pediu TRUCO!"*) e aviso discreto se eu atingir o *rate limit*,
> **para que** o canal de *broadcast* aberto seja intuitivo e claro para todos os participantes e espectadores do vídeo.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o jogador digita uma mensagem no campo do chat e pressiona `Enter` (ou clica em **Enviar**), **então** o cliente envia `CHAT_MESSAGE`, limpa o campo de entrada e devolve o foco de forma fluida.
* **Dado que** o cliente recebe `CHAT_BROADCAST`, **quando** a mensagem é adicionada ao painel, **então** o texto deve ser inserido via `textContent` (prevenção de XSS) com cor diferenciada por dupla (`Dupla 1` vs. `Dupla 2`) e auto-scroll para a mensagem mais recente.
* **Dado que** o servidor retorna `ERROR (code: CHAT_RATE_LIMITED)`, **quando** o cliente recebe o erro, **então** uma notificação discreta (`"Aguarde alguns segundos antes de enviar outra mensagem"`) deve aparecer no rodapé do chat.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```javascript
// client/js/chatView.js
export function appendChatMessage({ sender_id, nickname, text, isSystem = false }) {
  const line = document.createElement("div");
  line.className = isSystem ? "chat-msg system" : "chat-msg";
  line.textContent = isSystem ? `[Sistema]: ${text}` : `[${nickname}]: ${text}`;
  chatLog.appendChild(line);
  chatLog.scrollTop = chatLog.scrollHeight;
}
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[CHAT-UI] [Sistema]: Mao #5 iniciada!
[CHAT-UI] [Victor]: E ai parceiro, faz?
[CHAT-UI] [Lucas]: Nao tenho certeza...
```

**5. Componentes Envolvidos**
* `client/js/chatView.js`
* `client/css/chat.css`

**6. Considerações Técnicas e Arquitetura**
* O uso estrito de `textContent` (nunca `innerHTML`) para mensagens de usuários garante proteção contra XSS por padrão.
* Limita o atributo HTML `maxlength="140"` para espelhar a regra do servidor.

**7. Mockups ou Referências Visuais**
* Referência à coluna direita do mockup da **Seção 3 do Mini GDD** (`CHAT PÚBLICO DA MESA (4/4)`).

**8. Dependências e Bloqueios**
* **Depende de:** Issue #17, Issue #19 e Issue #21.
* **Bloqueia:** Issue #26.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Enviar mensagem da janela `P1` com `Enter` e confirmar exibição instantânea nas 4 janelas.
2. Enviar 4 mensagens rápidas seguidas e confirmar aviso visual de *rate limit* apenas para `P1`.
3. Enviar texto `<script>alert(1)</script>` e confirmar renderização literal como texto seguro.

**10. Definição de Pronto (Definition of Done - DoD)**
* Painel de chat funcional, seguro contra XSS, integrado a eventos de sistema e com feedback visual de *rate limit*.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`frontend`, `chat`, `broadcast`, `seguranca`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF11, RF12, RF13.
* Seção 3 e Seção 5.3 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

# 🧪 Grupo 6: Testes de Concorrência, Documentação e Entrega da Disciplina

### **Issue #25: [Backend] Suíte de Testes Unitários e de Concorrência (`pytest-asyncio`: Corrida de `1.0s`, Locks e Fluxo Completo)**

**1. História de Usuário (User Story)**
> **Como** Guilherme Magan validando a corretude do núcleo distribuído antes da apresentação,
> **eu quero** uma suíte automatizada de testes com `pytest` e `pytest-asyncio` cobrindo regras do Truco, distribuição privada, condição de corrida na janela de `1.0s`, sorteio 90%/10%, concorrência entre chat/Truco/sinal e reconexão após queda,
> **para que** possamos comprovar objetivamente que o servidor mantém consistência sob carga concorrente e zero regressões.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o desenvolvedor executa `pytest -v`, **quando** a suíte conclui, **então** devem existir testes automatizados passando para:
  - `tests/test_deck.py`: 40 cartas, Vira/Manilhas (incluindo wrap `3 -> 4`) e empates (*cangada*).
  - `tests/test_engine.py`: turnos, vazadas, Truco `3/6/9/12`, Mão de 11 e Mão de Ferro.
  - `tests/test_signals_concurrency.py`: roteamento assimétrico dos 8 tipos, falha probabilística de 20% para o parceiro mantendo interceptação ativa para adversários, corrida simultânea de `P2` e `P4` na janela de `1.0s`, expiração `> 1.0s + grace`, distribuição estatística 90%/10% e serialização sob `asyncio.Lock`.
  - `tests/test_chat_and_reconnect.py`: *rate limit* 3 msgs/5s, queda de socket para `PAUSED_RECONNECT` e retomada.
* **Dado que** todos os testes rodam em CI ou localmente, **quando** executados repetidamente, **então** 100% dos testes devem passar de forma determinística em menos de 10 segundos.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```powershell
.\.venv\Scripts\Activate.ps1
pytest -v --asyncio-mode=auto
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
tests/test_deck.py::test_manilha_wrap_around_three_to_four PASSED              [ 12%]
tests/test_engine.py::test_truco_escalation_and_concurrent_response PASSED     [ 37%]
tests/test_signals_concurrency.py::test_race_condition_two_interceptors PASSED [ 62%]
tests/test_signals_concurrency.py::test_90_10_probability_distribution PASSED  [ 75%]
tests/test_chat_and_reconnect.py::test_pause_and_reconnect_restores_hand PASSED[100%]
======================== 16 passed in 3.42s ========================
```

**5. Componentes Envolvidos**
* `tests/test_deck.py`
* `tests/test_engine.py`
* `tests/test_signals_concurrency.py`
* `tests/test_chat_and_reconnect.py`

**6. Considerações Técnicas e Arquitetura**
* Utiliza *fakes* de relógio/RNG injetáveis para testar a janela de `1.0s` sem precisar de `sleep` longos, além de ao menos 1 teste real de integração com `asyncio.gather` validando exclusão mútua no `asyncio.Lock`.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issues #06, #08, #10, #12, #13, #14, #15, #16, #17 e #18.
* **Bloqueia:** Issue #27 e Issue #28.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Executar `pytest -v` na raiz do repositório.
2. Confirmar que todos os testes passam sem warnings críticos e sem deixar processos/sockets abertos.

**10. Definição de Pronto (Definition of Done - DoD)**
* Suíte `pytest-asyncio` completa passando 100% no ambiente local e no container Docker.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Alta.

**12. Etiquetas (Labels)**
`backend`, `testes`, `pytest`, `concorrencia`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF03–RF14, RNF02, RNF03.
* Seção 7.3 e Seção 8.1 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** L (Large)
* **Story Points:** 5

---

### **Issue #26: [Infraestrutura] Script de Simulação Multi-Cliente (4 Processos Simultâneos + Cenário de Queda e Reconexão)**

**1. História de Usuário (User Story)**
> **Como** Guilherme Magan preparando a demonstração ao vivo dos aspectos de Sistemas Distribuídos,
> **eu quero** um script utilitário (`scripts/demo_launcher.py` ou `scripts/simulate_clients.py`) que suba 4 processos clientes simultâneos (ou abra 4 abas do navegador já preenchidas na mesma sala) e ofereça um modo de teste automatizado de queda/reconexão e rajada concorrente,
> **para que** possamos demonstrar facilmente concorrência real entre processos durante o vídeo de 10 minutos sem perder tempo configurando janelas manualmente.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o servidor TrucoNet está rodando em `localhost:8000`, **quando** executado `python scripts/demo_launcher.py --mode browser --room DEMO`, **então** o script deve abrir 4 URLs do cliente (`?nick=Jog1&room=DEMO` até `Jog4`) prontas para pareamento imediato.
* **Dado que** o avaliador quer observar concorrência pura entre processos no terminal, **quando** executado `python scripts/simulate_clients.py --scenario race`, **então** 4 processos/clientes WebSocket reais devem conectar, disparar um sinal secreto, disputar a janela de `1.0s` concorrentemente, enviar mensagens no chat e simular a queda e reconexão de 1 cliente exibindo o log resultante.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```powershell
python scripts/simulate_clients.py --server ws://localhost:8000/ws --room DEMO-SD --scenario full
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[SIM] 4 processos clientes conectados na sala DEMO-SD (ROOM_READY)
[SIM] P1 enviou SECRET_SIGNAL(MANILHA_ZAP) -> P3 confirmou recebimento privado
[SIM] P2 e P4 dispararam INTERCEPT_CLICK concorrentemente (120ms e 145ms) -> Ambos receberam candidatos
[SIM] Simulando queda de P3 -> Sala entrou em PAUSED_RECONNECT -> P3 reconectou em 3.0s -> OK!
```

**5. Componentes Envolvidos**
* `scripts/demo_launcher.py`
* `scripts/simulate_clients.py`

**6. Considerações Técnicas e Arquitetura**
* Utiliza conexões WebSocket reais (`websockets.connect`), validando o sistema ponta a ponta sobre a pilha TCP real do sistema operacional.

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Issues #03, #04, #07, #08, #20, #22, #23 e #24.
* **Bloqueia:** Issue #28.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Subir o servidor (`docker compose up` ou `uvicorn`).
2. Executar `python scripts/simulate_clients.py --scenario full` e verificar saída de sucesso e registros correspondentes em `logs/events.jsonl`.
3. Executar `python scripts/demo_launcher.py --mode browser` e confirmar abertura das 4 instâncias na mesma mesa.

**10. Definição de Pronto (Definition of Done - DoD)**
* Scripts de demonstração e simulação ponta a ponta funcionais e documentados no `README.md`.

**11. Prioridade e Severidade**
* **Prioridade:** Média.
* **Severidade:** Média.

**12. Etiquetas (Labels)**
`infraestrutura`, `simulacao`, `demo`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RF15, RNF01, RNF08.
* Seção 8.2 (*Execução ao Vivo Demonstrando Aspectos de SD*) do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #27: [Documentação] Elaboração do `README.md` Completo (Arquitetura, Protocolo, Fluxos, Tecnologias e Execução)**

**1. História de Usuário (User Story)**
> **Como** Guilherme Magan consolidando a documentação oficial exigida pelo professor no GitHub,
> **eu quero** redigir um `README.md` completo na raiz do repositório contendo visão geral, diagrama de arquitetura, especificação da interface de serviço/protocolo JSON, fluxos principais, tecnologias usadas, guia passo a passo de execução (Docker e local) e divisão da equipe,
> **para que** o projeto atenda integralmente aos critérios de avaliação descritos em `Trabalho.md` e `Aplicacao Distribuida.pdf`.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o professor acessa o repositório no GitHub, **quando** lê o `README.md`, **então** deve encontrar claramente estruturadas todas as seções exigidas em `Trabalho.md`:
  1. Descrição do projeto (*TrucoNet: Blefe & Sinal*) e equipe (2 integrantes + divisão de responsabilidades).
  2. Arquitetura distribuída (diagrama Mermaid ou ASCII destacando Cliente-Servidor Autoritativo, *Unicast*, *Multicast Seletivo* e *Broadcast*).
  3. Interface de serviço e protocolo de mensagens JSON (tabela de eventos, envelope `seq`/`timestamp` e tratamento de erros).
  4. Fluxos principais (Matchmaking, Rodada/Truco, Sinais Secretos + Janela de `1.0s` 90%/10%, Chat Público e Reconexão *Heartbeat*).
  5. Tecnologias utilizadas.
  6. Como executar (via `docker compose up --build`, via Python local `uvicorn`, como rodar `pytest` e como rodar a simulação de 4 clientes).

**3. Exemplo de Requisição (Código/Payload/CLI)**
```markdown
# 🃏 TrucoNet: Blefe & Sinal — Aplicação Distribuída de Truco 2v2
**Disciplina:** Sistemas Distribuídos — UTFPR Câmpus Campo Mourão (Prof. Dr. Rodrigo Campiolo)
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
[README_CHECK] Arquitetura: OK | Interface/Protocolo: OK | Fluxos: OK | Tecnologias: OK | Execucao Docker/Local: OK
```

**5. Componentes Envolvidos**
* `README.md`

**6. Considerações Técnicas e Arquitetura**
* Deve refletir fielmente os endpoints, comandos e payloads realmente implementados no código (sem divergência entre documentação e implementação).

**7. Mockups ou Referências Visuais**
* Incluir diagrama Mermaid (`sequenceDiagram` ou `flowchart`) no `README.md` ilustrando o fluxo de *Sinal Secreto + Janela de 1.0s*.

**8. Dependências e Bloqueios**
* **Depende de:** Issues #03, #25 e #26.
* **Bloqueia:** Issue #28.

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Seguir literalmente os comandos de instalação e execução descritos no `README.md` em um diretório limpo e validar que tudo funciona sem etapas omitidas.
2. Visualizar o `README.md` renderizado no GitHub para checar diagramas Mermaid, tabelas e links.

**10. Definição de Pronto (Definition of Done - DoD)**
* `README.md` completo, revisado pelos dois integrantes e validado contra todos os requisitos de `Trabalho.md`.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica (exigência explícita de entrega).

**12. Etiquetas (Labels)**
`documentacao`, `readme`, `github`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisito RNF06.
* `Trabalho.md` (linha 7) e `Aplicacao Distribuida.pdf` (Slide 3).

**14. Estimativa**
* **T-Shirt Size:** M (Medium)
* **Story Points:** 3

---

### **Issue #28: [Documentação] Revisão de Docstrings, Auditoria de Commits da Dupla e Roteiro/Gravação do Vídeo de 10 Minutos**

**1. História de Usuário (User Story)**
> **Como** dupla finalizando o projeto para submissão até 10/12/2026,
> **eu quero** revisar a documentação de código (docstrings nos módulos críticos), auditar o histórico de commits de ambos os integrantes no GitHub e gravar o vídeo de 10 minutos seguindo o roteiro cronometrado do Mini GDD,
> **para que** todos os critérios de avaliação (especificação, implementação, documentação do código, participação da equipe e apresentação) alcancem nota máxima.

**2. Critérios de Aceitação (AC - Gherkin)**
* **Dado que** o código-fonte está pronto, **quando** revisados os módulos `server/core/room.py`, `server/game/engine.py`, `server/game/signals.py`, `server/network/heartbeat.py` e `client/js/wsClient.js`, **então** todos devem conter docstrings claras explicando locks, ordenação `seq`, janela de `1.0s`, sorteio 90%/10% e filtro de destinatários.
* **Dado que** a disciplina exige commits de todos os membros, **quando** executado `git shortlog -sn`, **então** ambos os integrantes (Victor Angelo e Guilherme Magan) devem apresentar histórico consistente e balanceado de commits no repositório público do GitHub.
* **Dado que** `Trabalho.md` exige um vídeo de 10 minutos, **quando** gravado o vídeo final, **então** ele deve cobrir dentro de ~10 minutos: (1) Arquitetura e protocolo, (2) Interface de serviço e regras, (3) Documentação do código e GitHub, (4) Execução ao vivo com 4 clientes demonstrando broadcast, multicast seletivo, janela de `1.0s` (90%/10%) e tolerância a falhas/concorrência nos logs.

**3. Exemplo de Requisição (Código/Payload/CLI)**
```powershell
git shortlog -sn --all
pytest -v
```

**4. Exemplo de Resposta (Saída esperada / Log de Terminal)**
```plaintext
    24  Victor Angelo <victor@alunos.utfpr.edu.br>
    22  Guilherme Magan <guilherme@alunos.utfpr.edu.br>
[CHECKLIST_FINAL] GitHub Publico: OK | README: OK | Docstrings: OK | Video 10min: OK
```

**5. Componentes Envolvidos**
* Todos os módulos em `server/` e `client/`.
* `README.md` (link opcional para o vídeo, se aplicável).
* Entrega no Moodle (link do GitHub + vídeo de 10 minutos).

**6. Considerações Técnicas e Arquitetura**
* Seguir rigorosamente o roteiro cronometrado da **Seção 8.2 do Mini GDD** (`0:00-2:00` Arquitetura, `2:00-4:00` Interface, `4:00-6:00` Código/GitHub, `6:00-9:15` Execução ao Vivo, `9:15-10:00` Conclusão).

**7. Mockups ou Referências Visuais**
* N/A.

**8. Dependências e Bloqueios**
* **Depende de:** Todas as issues anteriores (#01 a #27).
* **Bloqueia:** Entrega Oficial Final da Disciplina (10/12/2026, 23:59).

**9. Como Testar (Plano de Teste Passo a Passo)**
1. Conferir se o repositório no GitHub está acessível (público ou compartilhado com o professor).
2. Assistir ao vídeo gravado verificando áudio limpo, legibilidade das 4 janelas + terminal de logs e duração próxima a 10 minutos.
3. Submeter o link do repositório e o vídeo no ambiente da disciplina antes do prazo.

**10. Definição de Pronto (Definition of Done - DoD)**
* Docstrings revisadas, commits balanceados no GitHub, vídeo de 10 minutos gravado e entrega confirmada.

**11. Prioridade e Severidade**
* **Prioridade:** Alta.
* **Severidade:** Crítica.

**12. Etiquetas (Labels)**
`documentacao`, `entrega`, `video`, `auditoria`, `victor-angelo`, `guilherme-magan`.

**13. Documentação Relacionada**
* Requisitos RNF05, RNF07, RNF08.
* `Trabalho.md` (linhas 4–9), `Aplicacao Distribuida.pdf` (Slides 2–3) e Seção 8.2 do Mini GDD.

**14. Estimativa**
* **T-Shirt Size:** S (Small)
* **Story Points:** 2

---

## 📊 Resumo Quantitativo do Caderno de Issues — TrucoNet: Blefe & Sinal

| Grupo Temático | Quantidade de Issues | Intervalo | Story Points Totais | Escopo Principal Coberto |
| :--- | :---: | :---: | :---: | :--- |
| **Grupo 1: Infraestrutura, Repositório e Protocolo** | 4 | `#01` a `#04` | 8 SP | Estrutura Python, Envelope JSON/Pydantic (`seq`/`timestamp`), Docker Compose e Logs Estruturados (`events.jsonl`) |
| **Grupo 2: Servidor WS, Matchmaking e Concorrência** | 5 | `#05` a `#09` | 19 SP | `ConnectionManager` (Unicast/Multicast/Broadcast), `GameRoom` + `asyncio.Lock`, Matchmaking 2v2, Heartbeat/Reconexão (30s) e Bots |
| **Grupo 3: Motor Autoritativo do Truco** | 5 | `#10` a `#14` | 21 SP | Baralho 40 cartas + Vira/Manilhas, Distribuição Unicast, Turnos/Vazadas/Cangada, Truco `3/6/9/12`, Mão de 11 e Mão de Ferro |
| **Grupo 4: Canais Assimétricos, Sinais e Chat** | 4 | `#15` a `#18` | 18 SP | 8 Sinais Secretos (2/mão, 6s cooldown, 20% falha p/ parceiro), Janela Relâmpago `1.0s` + Sorteio 90%/10%, Chat Público (*Rate Limit*) e Serialização Concorrente |
| **Grupo 5: Cliente Web da Mesa, HUD e Controles** | 6 | `#19` a `#24` | 22 SP | Cliente WS + Reconexão, Lobby/Bots, Mesa Top-Down, Controles (`1-3`, `T`, `Y/N`), Sinais (`Alt+1..8`) + Alerta `1.0s` (`Space`) e Chat (`Enter`) |
| **Grupo 6: Testes, Simulação e Entrega Final** | 4 | `#25` a `#28` | 13 SP | Suíte `pytest-asyncio` de concorrência, Simulador de 4 Processos, `README.md` completo, Docstrings, Commits e Vídeo de 10 min |
| **TOTAL GERAL DO PROJETO** | **28 Issues** | **`#01` a `#28`** | **101 SP** | **Cobertura 100% do Mini GDD e Requisitos de Sistemas Distribuídos (UTFPR)** |

### 👥 Distribuição Balanceada da Equipe (50% / 50% em Issues)

| Integrante | Quantidade de Issues | Issues Atribuídas | Story Points | Foco de Responsabilidade |
| :--- | :---: | :--- | :---: | :--- |
| **Victor Angelo** | **14 Issues** | `#01` a `#14` *(Grupos 1, 2 e 3)* | 48 SP | Infraestrutura, Protocolo JSON/Pydantic, Docker, Logs de Auditoria, Servidor WS, Salas Concorrentes (`asyncio.Lock`), Matchmaking, Heartbeat/Reconexão, Bots e Motor Autoritativo do Truco |
| **Guilherme Magan** | **14 Issues** | `#15` a `#28` *(Grupos 4, 5 e 6)* | 53 SP | Canais Assimétricos (8 Sinais Secretos + 20% Falha + Janela `1.0s` 90%/10%), Chat Público, Serialização Concorrente, Cliente Web Completo (Lobby/Mesa/HUD/Sinais/Chat), Testes `pytest-asyncio`, Simulador, `README.md` e Vídeo |
