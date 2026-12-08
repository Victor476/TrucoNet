# UNIVERSIDADE TECNOLÓGICA FEDERAL DO PARANÁ (UTFPR)
**Câmpus Campo Mourão — Departamento Acadêmico de Computação (DACOM)**  
**Curso:** Bacharelado em Ciência da Computação  
**Disciplina:** Sistemas Distribuídos (Prof. Dr. Rodrigo Campiolo)  

# RELATÓRIO TÉCNICO DE ESPECIFICAÇÃO DE PROJETO (MINI GDD)
**Título Provisório:** *TrucoNet: Blefe & Sinal*  
**Gênero:** Jogo de Cartas Multiplayer / Estratégia e Dedução Social em Tempo Real  
**Perspectiva / Interface:** Mesa 2D Top-Down (Cliente Web/Desktop ou Terminal Interativo)  
**Arquitetura:** Cliente-Servidor Autoritativo com Comunicação Orientada a Eventos e Canais Assimétricos  

**Equipe Responsável (Dupla):**
* **Victor Angelo (Issues #01 a #14 — Grupos 1, 2 e 3):** Infraestrutura, Protocolo JSON, Docker, Logs de Auditoria, Servidor WebSocket, Salas Concorrentes (`asyncio.Lock`), Matchmaking, Heartbeat/Reconexão, Bots e Motor Autoritativo do Truco.
* **Guilherme Magan (Issues #15 a #28 — Grupos 4, 5 e 6):** Canais Assimétricos (Sinais Secretos + Falha 20% + Janela `1.0s`), Chat Público, Serialização Concorrente, Cliente Web (Lobby, Mesa/HUD, Controles, Sinais e Chat), Testes de Concorrência, Simulador, `README.md` e Apresentação.

---

## 1. VISÃO GERAL E CONCEITO PRINCIPAL

*TrucoNet: Blefe & Sinal* é uma adaptação distribuída do **Truco Paulista/Mineiro (2 contra 2)** projetada especificamente para explorar comunicação assíncrona, visibilidade assimétrica de informações e controle de concorrência entre múltiplos processos em rede.

Diferente de implementações tradicionais de jogos de cartas online onde toda comunicação é homogênea, o projeto separa explicitamente **dois canais de comunicação com garantias de visibilidade distintas**:
1. **Canal Secreto da Dupla (Assíncrono e Assimétrico):** Os jogadores podem enviar **sinais secretos** diretamente ao parceiro revelando exatamente **qual Manilha** possuem (Zap, Copas, Espadilha ou Ouros), exatamente **qual carta alta** possuem (**Ás**, **2** ou **3**) ou alertando que estão com a **mão muito fraca**. Há uma **chance de 20% de o sinal falhar para o parceiro** (o parceiro não recebe/percebe o sinal), mas isso **não impede** que a dupla adversária receba o alerta relâmpago de atividade suspeita e use a **janela de 1 segundo** para interceptar e descobrir qual sinal foi enviado.
2. **Chat Público da Mesa (Broadcast Aberto):** A mesa conta com um chat público integrado onde todos os 4 jogadores conversam, provocam, blefam e combinam jogadas abertamente (ex.: perguntar ao parceiro *"faz essa?"* ou *"aceita o truco?"*), deixando a interpretação e o blefe livres para todos os participantes.

### 1.1 Objetivo Principal e Estrutura de Conclusão
* **Objetivo da Partida:** Duas duplas (4 clientes conectados simultaneamente a uma sala no servidor) competem em melhor de quedas até atingir **12 pontos** (com suporte a *Mão de 10/11* e *Mão de Ferro*).
* **Estrutura de Mão e Rodadas:** Cada mão é composta por uma melhor de 3 rodadas (*vazadas*). A cada rodada, os jogadores jogam uma carta por vez em sentido horário, podendo intercalar ações assíncronas de **sinalização oculta**, **interceptação relâmpago de sinal**, **mensagens no chat público da mesa** e **pedidos de aumento de aposta** (Truco, Seis, Nove, Doze).

### 1.2 Loop Central de Jogabilidade (Core Loop)
1. **Distribuição e Observação de Mão:** O servidor embaralha, define a *Vira* (e consequentemente as *Manilhas* da mão: Zap/Paus, Copas, Espadilha e Ouros) e envia individualmente a cada cliente apenas as suas 3 cartas privadas.
2. **Sinalização Secreta e Chat da Mesa (Assíncrono):** Antes ou durante os turnos, um jogador pode:
   * Disparar um **Sinal Secreto** exclusivo para o parceiro especificando **qual Manilha** tem (`ZAP`, `COPAS`, `ESPADILHA`, `OUROS`), **qual carta alta** tem (`AS`, `2`, `3`) ou **mão muito fraca** (`MAO_FRACA`). Existe **20% de chance de falha na entrega ao parceiro**, porém o alerta de interceptação para os adversários ocorre sempre.
   * Enviar mensagens livres no **Chat Público da Mesa** (visível para os 4 jogadores) para coordenar jogadas ou blefar diante dos adversários.
3. **Janela Relâmpago de Interceptação (`1.0s`):** Ao ocorrer um sinal secreto, os adversários recebem um alerta imediato na tela e precisam clicar/apertar o botão de interceptação em **até 1 segundo**. Se conseguirem reagir a tempo, o sistema exibe **4 candidatos de sinal (apenas 1 verdadeiro e 3 ruídos)** — ou, em **10% dos casos**, exibe **apenas 1 sinal (certeza absoluta do sinal enviado)**.
4. **Resolução de Vazada e Apostas:** Os jogadores baixam suas cartas na ordem do turno ou escalam a aposta com pedidos de Truco; o servidor valida a precedência temporal, resolve o vencedor da rodada, atualiza o placar e inicia a próxima mão até uma dupla alcançar 12 pontos.

### 1.3 Proposta de Valor e Diferenciação
* **Separação Real entre Broadcast e Multicast Seletivo:** Demonstra na prática a diferença entre mensagens públicas em *broadcast* (chat da mesa e jogadas) e mensagens seletivas com vazamento controlado de metadados e ruído probabilístico (sinais secretos com janela estrita de reação de `1.0s`).
* **Concorrência Controlada e Auditável:** Múltiplas ações podem ocorrer quase simultaneamente (ex.: os dois adversários disputando o clique dentro da janela de `1.0s` enquanto outro jogador pede Truco ou envia mensagem no chat), exigindo serialização de eventos e ordenação lógica no servidor.

---

## 2. CARACTERÍSTICAS GERAIS E PILARES DE DESIGN (CORE PILLARS)

* **Formato:** Multiplayer Online (4 jogadores divididos em 2 duplas por sala; suporte a *bots* simples para testes individuais).
* **Duração Média da Partida:** 8 a 15 minutos por queda de 12 pontos.
* **Pilares de Design:**
  1. **Assimetria de Informação Justa:** Cada cliente enxerga apenas o que o protocolo autoriza (suas próprias cartas, cartas na mesa, chat público, sinais recebidos do parceiro e alertas relâmpago de sinais adversários).
  2. **Reflexo + Dedução com Incerteza:** A janela de **1 segundo** exige atenção constante na mesa, e mesmo quem reage rápido ainda precisa deduzir o sinal verdadeiro entre **4 opções** (exceto nos **10%** de leitura limpa em que apenas o sinal real aparece).
  3. **Liberdade Social no Chat da Mesa:** Um chat livre visível por todos reduz a complexidade da UI e reproduz o clima real de blefe e resenha do Truco.
  4. **Determinismo e Integridade no Servidor:** Nenhuma regra de baralho, turno, sorteio de candidatos de ruído ou expiração de `1.0s` é decidida no cliente, prevenindo trapaças (*packet inspection*) e dessincronização.

---

## 3. MOCKUP ANOTADO DA INTERFACE DA MESA (HUD)

```text
+----------------------------------------------------------------------+-----------------------------------+
| SALA: #TRUC-04 | PLACAR: Nós [ 06 ] x [ 04 ] Eles | MÃO: 3 PTS       |      CHAT PÚBLICO DA MESA (4/4)   |
| VIRA: [ 7♠ ]   | MANILHAS: [ Q♣ ] [ Q♥ ] [ Q♠ ] [ Q♦ ]               |-----------------------------------|
+----------------------------------------------------------------------+ [Sistema]: Mão #5 iniciada!       |
|                                                                      | [Jog. 1]: E aí parceiro, faz?     |
|                       [ PARCEIRO (Jogador 3) ]                       | [Jog. 3]: Não tenho certeza...    |
|                      Cartas: [🂠] [🂠] [🂠]                              | [Jog. 2]: Desce logo que eu mato! |
|         Sinal Recebido (Privado): ★ PARCEIRO SINALIZOU: COPAS (Q♥)! ★| [Jog. 4]: TRUCOOO!                |
|                                                                      | [Jog. 1]: E agora, aceita?        |
|  [ ADVERSÁRIO A (Jog. 2) ]                 [ ADVERSÁRIO B (Jog. 4) ] |                                   |
|    Cartas: [🂠] [🂠]                           Cartas: [🂠] [🂠]        |                                   |
|                                                                      |                                   |
|                 +-----------------------------------+                |                                   |
|                 |          CENTRO DA MESA           |                |                                   |
|                 |  Jog. 1: [ 3♥ ]   Jog. 2: [ K♠ ]  |                |                                   |
|                 |  Jog. 3: [ -- ]   Jog. 4: [ -- ]  |                |                                   |
|                 +-----------------------------------+                |                                   |
|                                                                      |                                   |
|  [⚡] ALGO ACONTECEU NA MESA! [ CLIQUE / SPACE AGORA! (0.7s) ]        |                                   |
|  (Após clique rápido -> Suspeitas: [Zap ♣] [Copas ♥] [Carta 3] [Fraca])|                                   |
|                                                                      |-----------------------------------|
+----------------------------------------------------------------------+ [ Digite no chat da mesa...     ] |
| SUA MÃO (Jogador 1):   [ 1: Q♣ (Zap) ]   [ 2: 2♦ ]   [ 3: 5♠ ]       | [ Enviar (Enter) ]                |
+----------------------------------------------------------------------+-----------------------------------+
| AÇÕES DE TURNO:   [ Jogar Carta ]   [ Pedir TRUCO / 6 / 9 / 12 ]   [ Correr ]                            |
| SINAIS SECRETOS:  [ Zap ♣ ] [ Copas ♥ ] [ Espadilha ♠ ] [ Ouros ♦ ] [ Ás ] [ 2 ] [ 3 ] [ Mão Fraca ]       |
+----------------------------------------------------------------------------------------------------------+
```

---

## 4. ESQUEMA DE ENTRADAS E CONTROLES

O cliente suporta operação tanto via **interface gráfica (mouse/clique)** quanto via **atalhos de teclado** (ou modo CLI para depuração distribuída):

| Categoria | Ação no Jogo | Atalho Teclado | Interação Interface (HUD) |
| :--- | :--- | :--- | :--- |
| **Jogada** | Jogar Carta 1, 2 ou 3 | Teclas `1`, `2`, `3` | Clique direto na carta da mão |
| **Aposta** | Pedir / Aumentar Truco (3/6/9/12) | Tecla `T` | Botão **Pedir Truco / Aumentar** |
| **Aposta** | Aceitar ou Correr do Truco | `Y` (Aceitar) / `N` (Correr) | Botões no modal de resposta de aposta |
| **Sinal Secreto** | Sinalizar **Manilha Específica** (Zap, Copas, Espadilha ou Ouros) | `Alt + 1` a `Alt + 4` | Botões **Zap ♣ / Copas ♥ / Espadilha ♠ / Ouros ♦** |
| **Sinal Secreto** | Sinalizar **Carta Alta Específica** (**Ás**, **2** ou **3**) | `Alt + 5` a `Alt + 7` | Botões **Ás / 2 / 3** |
| **Sinal Secreto** | Enviar sinal de **Mão Muito Fraca** | `Alt + 8` | Botão **Sinal Secreto: Mão Muito Fraca** |
| **Interceptação** | Reagir ao alerta relâmpago (`1.0s`) para interceptar | Tecla `Space` | Clique rápido no botão **Alerta de Sinal** |
| **Chat Público** | Focar / enviar mensagem para a mesa inteira | `Enter` | Campo de texto **Chat Público da Mesa** |

---

## 5. MECÂNICAS DETALHADAS DE SINAIS, INTERCEPTAÇÃO E CHAT

### 5.1 Sinais Secretos da Dupla (Informação Assimétrica)
* **Tipos de Sinal Secreto (8 opções distintas):**
  * **Manilhas Específicas (4 sinais individuais):**
    * `SIGNAL_MANILHA_ZAP`: Indica que o emissor possui o **Zap (Paus ♣)**.
    * `SIGNAL_MANILHA_COPAS`: Indica que o emissor possui a **Copas (♥)**.
    * `SIGNAL_MANILHA_ESPADILHA`: Indica que o emissor possui a **Espadilha (♠)**.
    * `SIGNAL_MANILHA_OUROS`: Indica que o emissor possui o **Ouros (♦)**.
  * **Cartas Altas Específicas (3 sinais individuais):**
    * `SIGNAL_HIGH_CARD_ACE`: Indica que o emissor possui **Ás (A)**.
    * `SIGNAL_HIGH_CARD_2`: Indica que o emissor possui **2**.
    * `SIGNAL_HIGH_CARD_3`: Indica que o emissor possui **3**.
  * `SIGNAL_WEAK_HAND`: Indica ao parceiro que o emissor está com uma **mão muito fraca** (sem manilhas nem cartas altas, sinalizando para o parceiro segurar o jogo ou evitar escalar Truco sem cobertura).
* **Roteamento no Servidor e Risco de Falha (20%):**
  * O servidor valida se o emissor ainda não atingiu o limite de sinais da mão (máx. **2 sinais secretos por jogador por mão**, com *cooldown* de 6 segundos).
  * O servidor realiza uma rolagem autoritativa de entrega ao parceiro:
    * **80% de sucesso:** o payload completo é entregue **exclusivamente** ao socket/sessão do parceiro (`SECRET_SIGNAL_DELIVERED`).
    * **20% de falha para o parceiro:** o sinal **falha e não é entregue ao parceiro** (simulando falha de percepção/ruído no canal secreto da dupla, registrada nos logs de auditoria com `partner_delivered: false`).
  * **Independentemente de o sinal ter chegado ou falhado para o parceiro**, o servidor **sempre** envia simultaneamente aos dois adversários o alerta relâmpago (`OPPONENT_SIGNAL_ALERT`), abrindo a janela de `1.0s` para que os oponentes ainda possam interceptar e descobrir qual sinal era.

### 5.2 Mecânica de Interceptação Relâmpago (`1.0s`) e Ruído Probabilístico
A interceptação foi projetada para recompensar reflexo rápido sem entregar o jogo de graça:
1. **Janela Crítica de 1 Segundo (`T = 1.0s`):** Assim que o sinal secreto é emitido, o servidor registra o timestamp de criação (`created_at`) e define o prazo máximo `expires_at = created_at + 1.0s` (com pequena tolerância de latência de rede configurável, ex.: `+150ms`).
2. **Ação Única de Reflexo:** Ao ver o alerta visual/sonoro na tela, o adversário precisa apenas **clicar no botão de interceptação ou apertar `Space` antes de completar 1 segundo**.
3. **Resultado da Interceptação Bem-Sucedida (90% vs. 10%):**
   * **Caso Padrão (90% de probabilidade):** O servidor sorteia **3 sinais falsos (ruído)** dentre os outros 7 tipos disponíveis, mistura com o **1 sinal verdadeiro** e exibe os **4 sinais embaralhados** apenas para o jogador que interceptou (ex.: `["Zap ♣", "Copas ♥", "Carta 3", "Mão Muito Fraca"]`). O jogador sabe que o sinal real está entre esses 4, mas precisa usar a leitura da mesa e das cartas já jogadas para deduzir qual é o verdadeiro.
   * **Leitura Limpa / Crítica (10% de probabilidade):** O servidor envia **apenas 1 sinal** na resposta de interceptação — que é garantidamente o **sinal verdadeiro** enviado pelo adversário (ex.: `["Copas ♥"]` com indicador de *Leitura Perfeita!*).
4. **Falha por Lentidão (`> 1.0s`):** Se nenhum adversário clicar dentro da janela de 1 segundo, a oportunidade se encerra silenciosamente (`INTERCEPT_EXPIRED`) e o sinal passa despercebido pela dupla rival.

### 5.3 Chat Público da Mesa (Broadcast Aberto)
* **Visibilidade Total:** Qualquer mensagem enviada no chat é entregue em *broadcast* pelo servidor para todos os 4 jogadores da sala, acompanhada do identificador do remetente (`[Jog. 1]`) e timestamp lógico.
* **Função Tática no Jogo:** Substitui sinais públicos fixos, permitindo perguntas diretas e blefes abertos (ex.: *"Parceiro, faz essa rodada?"*, *"Não tenho certeza"*, *"Pode aceitar esse Truco"* ou mesmo blefar para enganar os adversários).
* **Controle de Flood:** O servidor aplica *rate limiting* simples (ex.: máx. 3 mensagens a cada 5 segundos e limite de 140 caracteres por mensagem) para manter o fluxo limpo.

---

## 6. FLUXOGRAMA DE ESTADOS DA PARTIDA E EVENTOS

```text
[ INÍCIO ]
    │
    ▼
[ LOBBY / MATCHMAKING ] ──► Agrupa 4 jogadores em Sala (Dupla 1: J1+J3 | Dupla 2: J2+J4)
    │
    ▼
[ INÍCIO DA MÃO ] ──► Embaralha, define Vira/Manilhas, distribui 3 cartas privadas por cliente
    │
    ▼
[ LOOP DA RODADA (1 a 3) ] ◄──────────────────────────────────────────┐
    │                                                                  │
    ├──► (Assíncrono) Sinal Secreto (Manilha / Ás / 2 / 3 / Fraca) ──► 80%: Parceiro vê | 20%: Falha p/ parceiro
    │         └──► Adversários SEMPRE recebem Alerta (Janela 1.0s)     │
    │                   └──► Clique <= 1.0s? ──(Sim)──► 90%: 4 sinais (1 real + 3 falsos)
    │                                              └──► 10%: 1 sinal (100% verdadeiro)
    │                                                                  │
    ├──► (Assíncrono) Chat Público da Mesa ──► Broadcast para os 4 jogadores da sala
    │                                                                  │
    ├──► (Turno) Pedido de Truco / 6 / 9 / 12 ──► Resposta Adversária (Aceita / Aumenta / Corre)
    │                                                                  │
    └──► (Turno) Jogador baixa carta ──► 4 cartas na mesa? ──(Não)─────┘
                                              │
                                            (Sim)
                                              ▼
                                 [ RESOLUÇÃO DA RODADA ]
                                 Compara força (Zap > Copas > Espadilha > Ouros > 3 > 2 > A > K > J > Q > 7 > 6 > 5 > 4)
                                              │
                                 Dupla venceu 2 rodadas? ──(Não)──► Próxima Rodada
                                              │
                                            (Sim)
                                              ▼
                                 [ ATUALIZAÇÃO DE PLACAR ]
                                 Alguém atingiu 12 pontos? ──(Não)──► Próxima Mão
                                              │
                                            (Sim)
                                              ▼
                                 [ FIM DE PARTIDA / VITÓRIA ]
```

---

## 7. ESPECIFICAÇÃO TÉCNICA DE SISTEMAS DISTRIBUÍDOS (REQUISITOS DA DISCIPLINA)

Esta seção mapeia diretamente todos os requisitos estabelecidos pelo **Prof. Dr. Rodrigo Campiolo** na especificação do projeto de Sistemas Distribuídos (`Aplicacao Distribuida.pdf`).

### 7.1 Atendimento aos Requisitos Obrigatórios

| Requisito Exigido pelo Professor | Como é Implementado no Projeto |
| :--- | :--- |
| **Repositório no GitHub** | Repositório público/compartilhado contendo código-fonte modularizado, scripts de execução, diagramas e `README.md` detalhado. |
| **Arquivo README com descrição básica** | Documentação completa com arquitetura, protocolo de mensagens, fluxos principais, tecnologias e instruções passo a passo para subir servidor e clientes. |
| **Commits de todos os membros da equipe** | Histórico Git com divisão clara entre os 2 integrantes (**Victor Angelo** nas Issues #01–#14: Infraestrutura, Servidor WS/Matchmaking e Motor do Truco; **Guilherme Magan** nas Issues #15–#28: Canais Assimétricos/Sinais/Chat, Cliente Web, Testes e Documentação). |
| **Comunicação entre processos** | Comunicação bidirecional em tempo real via **WebSockets (TCP)** ou **Sockets TCP com framing JSON**, combinando *unicast* (cartas/sinal ao parceiro e resultado da interceptação), *multicast seletivo* (alerta relâmpago aos adversários) e *broadcast* (jogadas e chat público). |
| **Concorrência ou colaboração entre processos** | 4 processos clientes + 1 processo servidor multi-sala operando concorrentemente; tratamento de ações simultâneas (chat, sinal secreto, clique de interceptação dentro de `1.0s` e pedido de Truco ocorrendo ao mesmo tempo) via filas de eventos e locks por sala (`asyncio.Lock` / mutex). |
| **Documentação do código** | Docstrings/comentários explicando validação de estado, controle de concorrência, janela temporal de `1.0s`, sorteio autoritativo dos candidatos (90%/10%), serialização de mensagens e tratamento de desconexões. |

### 7.2 Arquitetura Distribuída e Protocolo de Aplicação
* **Modelo Arquitetural:** **Cliente-Servidor Autoritativo Orientado a Eventos** com suporte a múltiplas salas concorrentes.
* **Stack Tecnológica Sugerida:**
  * **Backend / Servidor Distribuído:** Python 3.11+ (`asyncio` + `websockets` ou `FastAPI/WebSockets`) ou Node.js (`ws`), empacotado com **Docker / Docker Compose**.
  * **Cliente de Jogo:** Interface Web leve (HTML5/JS/CSS conectado via WebSocket) ou cliente desktop/terminal Python para facilitar abrir 4 instâncias lado a lado na apresentação.
  * **Persistência / Estado Compartilhado (Opcional):** Redis para armazenamento de estado de salas ativas e logs de auditoria de eventos.

#### Especificação do Protocolo de Mensagens (JSON sobre WebSocket/TCP)
Toda mensagem trafegada entre cliente e servidor segue um envelope padronizado com **número de sequência lógico (`seq`)** e **timestamp UTC** para ordenação e auditoria:

```json
{
  "type": "INTERCEPT_RESULT",
  "room_id": "TRUC-04",
  "player_id": "P2",
  "seq": 45,
  "timestamp": "2026-12-07T23:39:10.812Z",
  "payload": {
    "window_id": "WIN-09",
    "intercepted": true,
    "exact_match": false,
    "candidates": ["MANILHA_ZAP", "MANILHA_COPAS", "HIGH_CARD_3", "WEAK_HAND"]
  }
}
```

| Tipo de Mensagem (`type`) | Direção | Destinatários | Descrição e Regra Distribuída |
| :--- | :--- | :--- | :--- |
| `JOIN_QUEUE` / `ROOM_READY` | Cliente ↔ Servidor | Todos da sala | Registra jogador na fila de matchmaking e notifica quando 4 processos formam uma mesa. |
| `HAND_DEALT` | Servidor → Cliente | Individual (Unicast) | Envia a *Vira* pública e as 3 cartas privadas **apenas** ao dono da mão. |
| `PLAY_CARD` / `TABLE_UPDATE` | Cliente ↔ Servidor | Broadcast na sala | Valida turno e carta na mão; atualiza a mesa para todos os 4 processos. |
| `SECRET_SIGNAL` | Cliente → Servidor | Servidor | Solicita envio de sinal (`MANILHA_ZAP`, `MANILHA_COPAS`, `MANILHA_ESPADILHA`, `MANILHA_OUROS`, `HIGH_CARD_ACE`, `HIGH_CARD_2`, `HIGH_CARD_3` ou `WEAK_HAND`) ao parceiro. |
| `SECRET_SIGNAL_DELIVERED` | Servidor → Cliente | Apenas Parceiro (80%) | Entrega o significado exato do sinal exclusivamente ao parceiro da dupla (possui **20% de chance de falha**, caso em que não é entregue ao parceiro). |
| `OPPONENT_SIGNAL_ALERT` | Servidor → Cliente | Apenas Adversários (100%) | Notifica que algo aconteceu na mesa e abre a janela de **1.0 segundo** (`window_id`, `expires_at`), **mesmo quando o sinal falha para o parceiro (20%)**. |
| `INTERCEPT_CLICK` | Cliente → Servidor | Servidor | Adversário envia clique rápido (`window_id`) tentando capturar o sinal antes de completar `1.0s`. |
| `INTERCEPT_RESULT` | Servidor → Cliente | Apenas Interceptador | Se dentro de `1.0s`, retorna `candidates` com **4 sinais** (90% dos casos: 1 real + 3 falsos) ou **1 sinal** (10% dos casos: 100% real). Se `> 1.0s`, retorna `expired`. |
| `CHAT_MESSAGE` / `CHAT_BROADCAST` | Cliente ↔ Servidor | Broadcast na sala | Recebe texto livre de um jogador, aplica *rate limit* e distribui em *broadcast* para todos os 4 clientes da mesa. |
| `TRUCO_REQUEST` / `TRUCO_RESPONSE` | Cliente ↔ Servidor | Broadcast na sala | Gerencia escalonamento de aposta (3, 6, 9, 12) e bloqueia jogadas até a resposta. |
| `PLAYER_DISCONNECTED` | Servidor → Cliente | Broadcast na sala | Detecta queda de socket via *heartbeat/ping-pong*, pausa a sala por timeout de reconexão e encerra de forma consistente se não houver retorno. |

### 7.3 Cenários Críticos de Concorrência e Tolerância a Falhas
1. **Condição de Corrida na Janela de 1 Segundo:** Se os dois adversários (`Jogador 2` e `Jogador 4`) clicarem para interceptar o mesmo `window_id` dentro do intervalo de `1.0s`, o lock da sala no servidor garante serialização atômica: cada jogador elegível que clicar dentro do prazo recebe sua própria rolagem de candidatos (4 sinais ou 1 sinal), enquanto cliques após `expires_at` são rejeitados determinísticamente pelo relógio autoritativo do servidor.
2. **Concorrência entre Chat, Sinal e Pedido de Truco:** Mensagens de chat continuam fluindo em *broadcast* mesmo enquanto um pedido de Truco aguarda resposta ou uma janela de interceptação está aberta, ordenadas pelo servidor por sequência lógica.
3. **Detecção de Falhas (*Heartbeat*):** O servidor mantém *ping/pong* periódico com cada cliente; caso um processo caia no meio da partida, a sala entra em estado `PAUSED_RECONNECT` por 30 segundos antes de declarar W.O.

---

## 8. DIVISÃO DE TAREFAS DA EQUIPE E ROTEIRO DE APRESENTAÇÃO (10 MINUTOS)

### 8.1 Divisão de Responsabilidades (Commits Balanceados no GitHub)

| Integrante | Área Principal | Entregáveis e Commits Esperados |
| :--- | :--- | :--- |
| **Victor Angelo** | **Infraestrutura, Rede & Motor do Truco (Issues #01–#14)** | Estrutura do repositório, protocolo JSON/Pydantic, Docker Compose, logs de auditoria, servidor WebSocket, gerenciador de salas concorrentes (`asyncio.Lock`), matchmaking, heartbeat/reconexão, bots e motor completo do Truco (baralho, turnos, vazadas, apostas e mãos especiais). |
| **Guilherme Magan** | **Canais Assimétricos, Cliente Web & Entrega (Issues #15–#28)** | Roteamento assimétrico de 8 sinais secretos (com 20% de falha para o parceiro), janela relâmpago de `1.0s` + sorteio 90%/10%, chat público com *rate limit*, serialização concorrente, interface Web completa (Lobby, Mesa/HUD, controles, sinais e chat), testes `pytest-asyncio`, simulador, `README.md` e vídeo. |

### 8.2 Roteiro Cronometrado para o Vídeo de Apresentação (10 Minutos)
1. **0:00 – 2:00 | Arquitetura e Protocolo de Rede:** Explicação da topologia cliente-servidor autoritativa, diferença entre *broadcast* (chat/jogadas) e *multicast seletivo* (sinais secretos e candidatos de interceptação), formato das mensagens JSON e controle de concorrência.
2. **2:00 – 4:00 | Interface de Serviço e Regras do Jogo:** Apresentação da interface da mesa (4 clientes conectados), fluxo de matchmaking, cartas privadas, sinais secretos e chat público da mesa.
3. **4:00 – 6:00 | Documentação do Código e Repositório GitHub:** Navegação pelo repositório, `README.md`, histórico de commits dos dois integrantes e trechos críticos do código (lock de sala, validação de `1.0s` no servidor, rolagem 90%/10% e filtro de destinatários).
4. **6:00 – 9:15 | Execução ao Vivo Demonstrando Aspectos de SD:**
   * Subir servidor e 4 clientes em janelas visíveis;
   * Demonstrar o **chat público** em *broadcast* com os jogadores combinando jogadas e blefando;
   * Demonstrar um **sinal secreto** (ex.: indicando **Copas** ou **Mão Muito Fraca**) chegando apenas ao parceiro enquanto os adversários recebem o alerta relâmpago de **1 segundo**, mostrando o clique rápido revelando **4 opções (1 real + 3 falsas)** e o caso raro de **10% (apenas o sinal verdadeiro)**;
   * Simular **concorrência / queda de cliente** e mostrar nos logs do servidor como o sistema mantém a consistência.
5. **9:15 – 10:00 | Conclusão e Trade-offs:** Resumo das decisões técnicas tomadas e encerramento.