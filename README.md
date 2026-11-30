# ErgoVision

Protótipo local de monitoramento postural por webcam, pensado para TCC / apresentação em sala.

O código segue a especificação em [`docs/`](docs/). Se você só tem 5 minutos, leia este README. Para limiar, tabela ou tela, abra o arquivo correspondente em `docs/`.

---

## Como subir e parar

Na raiz do repositório, com Python 3.12:

```bash
./up
./down
```

`./up` cria o ambiente, baixa o modelo de pose (só na primeira vez), garante o Mock no banco se ainda não existir, sobe a dashboard em `http://127.0.0.1:8765` e abre o navegador. A câmera **não** inicia sozinha. A primeira execução demora por causa do download.

Na página:

- escolha o usuário no select (ou **Novo** / **Renomear** / **Excluir**);
- **Iniciar câmera** pergunta se quer notificações nos alertas (padrão desligado);
- na janela OpenCV: `c` calibra a postura neutra, `q` sai;
- **Parar câmera** na página também encerra o monitor.

`./down` encerra dashboard e monitor.

Para teste no terminal, com o ambiente já criado:

```bash
source .venv/bin/activate
python -m ergovision.dashboard
python -m ergovision.monitor --user davi --notify
```

## O que testar

A lógica (ângulos, alerta de 10 s, score, usuários e a API) já tem testes automáticos: `python -m pytest` dentro do ambiente.

O que ainda depende da sua webcam:

1. `./up`, na página escolha **Davi** e **Iniciar câmera** (ligue notificações se quiser).
2. Sente-se reto, ombros relaxados, e aperte `c`. Inclinação à frente, ombros elevados e proximidade deixam de dizer "não calibrado".
3. Incline o tronco/cabeça para a tela e segure >10 s. Deve aparecer alerta na janela; com notificações ligadas, também um aviso silencioso do sistema. Volte ao centro: `Postura corrigida`.
4. Encolha os dois ombros e olhe `% da calibração` no overlay; abaixo de ~96% por >10 s deve alertar. Depois levante só um ombro (assimetria) e aproxime o rosto (proximidade ≥ 1,20×).
5. Pare a câmera (`q` ou o botão na página) e confira **Davi → Hoje**.
6. Troque para **Mock → Semana** e **Mock → Meses**. Os números mudam e o Mock tem histórico, streak e badges.

## Onde está cada coisa

- `ergovision/analysis/` — ângulos, limiares e o timer de 10 s
- `ergovision/calibration/` — postura neutra (inclinação, ombros, proximidade)
- `ergovision/storage/` — schema SQLite e consultas da dashboard
- `ergovision/gamification/` — score, meta, streak e badges
- `ergovision/seed.py` — meses de dados só do usuário Mock
- `ergovision/pose/` — MediaPipe (modelo em `models/`, baixado pelo `./up`)
- `ergovision/capture/` e `ergovision/monitor_ui/` — webcam e janela
- `ergovision/dashboard_app/` e `dashboard/static/` — API e página
- `data/ergovision.db` — banco local, criado ao subir (não vai para o git)
- `docs/` — especificação
- `tests/` — testes sem webcam

## Em uma frase

A webcam vê você → o MediaPipe acha ombros/cabeça → regras geométricas marcam postura boa ou ruim → depois de 10 s ruins aparece um alerta → números vão para um SQLite → a dashboard local mostra Hoje / Semana / Meses, com uma pitada de gamificação.

## O que o app faz (e o que não faz)

**Faz**

- Detectar 5 problemas: inclinação lateral, inclinação à frente, assimetria dos ombros, ombros elevados, proximidade da tela
- Alertar só se o problema **durar 10 segundos** (evita alerta por um bocejo)
- Guardar métricas por usuário num banco local
- Mostrar histórico e um score simples

**Não faz**

- Diagnóstico médico
- Gravar ou enviar vídeo
- Medir distância em centímetros absolutos
- Pedir senha / subir nada para a nuvem

---

## Exemplo do dia a dia

1. Davi abre a dashboard, escolhe o usuário **Davi** e inicia a câmera.
2. Aperta `c` sentado reto, ombros relaxados, numa distância confortável.
3. Trabalha. Se sair do neutro na inclinação (|desvio| ≥ 8°) ou encolher os ombros por mais de 10 s, o overlay avisa.
4. No fim do dia, a dashboard já está em `http://127.0.0.1:8765` (ou suba de novo com `python -m ergovision.dashboard`).
5. Selecione **Davi → Hoje** e veja o dia real.
6. Troca para **Mock → Meses** e mostra a turma um histórico longo gerado para a demo.

Os dois usuários ficam no **mesmo** arquivo de banco, mas filtrados por `user_id`. Sem login: é só um seletor para a apresentação.

| Usuário | Para quê |
| --- | --- |
| `mock` | Semanas/meses inventados, para a dashboard não ficar vazia |
| `davi` | Um dia inteiro de captura real |

---

## Stack (quem faz o quê)

| Peça | Papel | Analogia rápida |
| --- | --- | --- |
| **OpenCV** | Abre a webcam, desenha o esqueleto e a janela do monitor | A “câmera + caneta” |
| **MediaPipe Pose** | Landmarks 2D + world 3D (ombros, orelhas, nariz; sem quadril) | O “detector de articulações”; **nós não treinamos** essa rede |
| **Nossas regras** | Ângulos e razões + limiares | O “árbitro” que diz bom/ruim |
| **SQLite** | Arquivo `data/ergovision.db` | Caderninho local de métricas |
| **FastAPI + HTML/JS** | Dashboard na máquina | Página web lendo o caderninho via API local |

A dashboard **não** abre o `.db` direto no navegador (sql.js). O Python lê o banco e a página só pede JSON. Isso evita gambiarra de `file://` e WebAssembly.

---

## As 5 anomalias (v1.1)

Detalhe e bibliografia: [`docs/05-anomalias.md`](docs/05-anomalias.md).

### 1. Inclinação lateral — \|ângulo\| > 20° (2D)

Cabeça torta no plano da foto. RULA / revisão em *Ergonomics* apontam 20° como corte ocupacional. Não mede a “corcunda”.

### 2. Inclinação à frente — |desvio| ≥ 8° do zero calibrado (3D)

Curvar em direção à tela. Usa `pose_world_landmarks`. O zero é a postura reta na tecla `c`, para a tela inclinada do notebook não marcar corpo reto como ruim. Não é CVA clínico.

### 3. Assimetria dos ombros — desnível L/R > 5°

Um ombro mais alto que o outro. Raine & Twomey (1997): média ~1° em assintomáticos.

### 4. Ombros elevados — razão nariz–ombro ≤ 0,96× a calibração (imagem)

Os dois ombros sobem juntos (headphone). Medido em pixels (nariz → ombros); o 4% é corte relativo à postura neutra. O overlay mostra `% da calibração`.

### 5. Proximidade — escala ≥ 1,20× a calibração

Rosto perto demais da tela. Proxy geométrico alinhado à ISO 9241-303; sem cm absolutos.

---

## O que entra no banco (exemplo mental)

Imagine 1 minuto em que você ficou 40 s ok, 15 s inclinado à frente e 5 s sem pose:

- `seconds_monitored = 60`
- `seconds_pose_valid = 55`
- `seconds_good_overall = 40`
- `seconds_bad_forward_lean = 15`
- …

Tabelas: `users`, `sessions`, `minute_stats`, `alerts`, `calibration`, `daily_scores`, `badges_earned`.

Nunca grava frame/vídeo. Schema completo: [`docs/06-persistencia.md`](docs/06-persistencia.md).

---

## Dashboard: o que aparece na tela

Com usuário + período (**Hoje | Semana | Meses**):

- Cards: tempo monitorado, % boa postura, score, alertas, qualidade da medição (% do tempo com pose válida)
- Gráficos: tempo ruim por anomalia; por hora do dia (ou por semana em Meses); tendência
- Lista dos últimos alertas
- Faixa de gamificação: score, streak, meta do dia, badges

Exemplo de leitura na apresentação: “No Mock, a segunda-feira de manhã costuma piorar; no Davi, hoje foram X alertas de inclinação à frente.”

Telas/API: [`docs/07-dashboard.md`](docs/07-dashboard.md).

---

## Gamificação (simples)

| Mecânica | Regra em português |
| --- | --- |
| Score 0–100 | Começa no % de boa postura; −2 por alerta longo (>30 s), até −30 |
| Meta do dia | ≥ 70% bom **e** ≥ 30 min monitorados |
| Streak | Dias seguidos batendo a meta (dia sem monitorar não quebra nem aumenta) |
| Badges | Primeira sessão ≥15 min; dia com meta e zero alerta de proximidade; streak 5 |

Exemplo: 80% de boa postura e 2 alertas de 40 s → score ≈ 80 − 4 = **76**. Meta ok se também tiver ≥30 min.

Detalhe: [`docs/08-gamificacao.md`](docs/08-gamificacao.md).

---

## Estrutura do código

```text
ergovision/
  capture/ pose/ analysis/ calibration/ storage/
  monitor_ui/ gamification/ dashboard_app/
dashboard/static/          # HTML/CSS/JS
data/ergovision.db         # criado em runtime (não versionar)
docs/                      # especificação (já existe)
```

Arquitetura e fluxo: [`docs/02-arquitetura.md`](docs/02-arquitetura.md).

---

## Pasta `docs/` — mapa rápido

| Arquivo | Quando abrir |
| --- | --- |
| [docs/README.md](docs/README.md) | Índice |
| [01-visao-produto.md](docs/01-visao-produto.md) | Escopo do produto |
| [02-arquitetura.md](docs/02-arquitetura.md) | Módulos e fluxo |
| [03-stack-e-bibliotecas.md](docs/03-stack-e-bibliotecas.md) | OpenCV, MediaPipe, FastAPI… |
| [04-pipeline-pose.md](docs/04-pipeline-pose.md) | Loop da webcam |
| [05-anomalias.md](docs/05-anomalias.md) | Limiares + referências |
| [06-persistencia.md](docs/06-persistencia.md) | Schema SQLite |
| [07-dashboard.md](docs/07-dashboard.md) | UI e API |
| [08-gamificacao.md](docs/08-gamificacao.md) | Score/meta/streak/badges |
| [09-privacidade-e-limites.md](docs/09-privacidade-e-limites.md) | O que não fazemos |
| [10-apresentacao-e-dados-demo.md](docs/10-apresentacao-e-dados-demo.md) | Roteiro Mock vs Davi |

Há também o plano da disciplina (`ErgoVision - Plano de Projeto.md`) e um espelho curto em [`resumo-docs.md`](resumo-docs.md). Em caso de dúvida, prevalece `docs/` + este README.

---

## Como contribuir / revisar

1. Leia este README e marque o que discorda (limiar, tela, tabela, gamificação).
2. Abra o arquivo em `docs/` correspondente e proponha a mudança.
3. Quando formos codar: **toda mudança de comportamento atualiza a docs na mesma tarefa** (rule em `.cursor/rules/update-docs-on-code-change.mdc`).

Status atual: **documentação pronta para revisão do grupo; implementação ainda não iniciada.**
