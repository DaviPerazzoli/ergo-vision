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

`./up` cria o ambiente virtual, instala as dependências, baixa o modelo de pose (só na primeira vez), cria `data/ergovision.db` com o histórico do usuário Mock se ele ainda não existir, abre a dashboard em `http://127.0.0.1:8765` e pergunta quem está na câmera. A primeira execução demora por causa do download.

No monitor:

- `c` calibra a proximidade (sente-se na distância boa e aperte uma vez)
- `q` fecha só o monitor. A dashboard continua em `http://127.0.0.1:8765` até você rodar `./down`

`./down` encerra os dois processos se a janela ainda estiver aberta ou se a dashboard tiver ficado no ar.

Para a apresentação em dois terminais, com o ambiente já criado:

```bash
source .venv/bin/activate
python -m ergovision.dashboard
python -m ergovision.monitor --user davi
```

## O que testar

A lógica (ângulos, alerta de 10 s, score, isolamento Mock/Davi e a API) já tem testes automáticos: `python -m pytest` dentro do ambiente.

O que ainda depende da sua webcam:

1. `./up` e escolha **Davi**.
2. Sente-se bem e aperte `c`. A linha de proximidade deixa de dizer "não calibrado".
3. Incline o pescoço e segure por mais de 10 s. Deve aparecer `ALERTA: Pescoço`. Volte ao centro: `Postura corrigida`.
4. Levante um ombro e repita. Depois aproxime o rosto da câmera até a proximidade passar de 1,35× a calibração.
5. Aperte `q`. Abra de novo só a dashboard (`python -m ergovision.dashboard`) e confira **Davi → Hoje**.
6. Troque para **Mock → Semana** e **Mock → Meses**. Os números mudam e o Mock tem histórico, streak e badges. O Davi não mostra os meses do Mock.

## Onde está cada coisa

- `ergovision/analysis/` — ângulos, limiares e o timer de 10 s
- `ergovision/calibration/` — referência de proximidade do usuário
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

- Detectar 3 problemas: pescoço inclinado, ombros desalinhados, rosto perto demais da tela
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

1. Davi abre o monitor e escolhe o usuário **Davi** (não o Mock).
2. Clica em **Calibrar** sentado numa distância confortável da tela.
3. Trabalha. Se o pescoço ficar > 20° por mais de 10 s, o overlay avisa.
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
| **MediaPipe Pose** | Rede pré-treinada que devolve landmarks (ombros, orelhas…) | O “detector de articulações”; **nós não treinamos** essa rede |
| **Nossas regras** | Ângulos e razões + limiares | O “árbitro” que diz bom/ruim |
| **SQLite** | Arquivo `data/ergovision.db` | Caderninho local de métricas |
| **FastAPI + HTML/JS** | Dashboard na máquina | Página web lendo o caderninho via API local |

A dashboard **não** abre o `.db` direto no navegador (sql.js). O Python lê o banco e a página só pede JSON. Isso evita gambiarra de `file://` e WebAssembly.

---

## As 3 anomalias (com exemplo)

Detalhe e bibliografia: [`docs/05-anomalias.md`](docs/05-anomalias.md).

### 1. Pescoço — inadequado se \|ângulo\| > 20°

Exemplo: você baixa o queixo para ler o notebook no colo. O ângulo passa de 20°. Se isso continuar **10 s**, alerta.

Por quê 20°? RULA aumenta o score de flexão acima de 20°; uma revisão em *Ergonomics* aponta 20° como corte com mais evidência para risco cervical ocupacional.

### 2. Ombros — inadequado se desnível L/R > 5°

Exemplo: um ombro fica bem mais alto que o outro (telefone no ombro, mesa torta). Acima de 5° por 10 s → alerta.

Por quê 5°? Em pessoas assintomáticas o desnível médio é ~1° (Raine & Twomey, 1997). 5° fica acima da variação típica. Isso **não** é o mesmo que “braço levantado” do RULA/REBA.

### 3. Proximidade — inadequado se escala ≥ 1,35× a calibração

Exemplo: você calibratou afastado. Depois encosta o rosto na tela; a cabeça parece ~35% maior no frame → alerta após 10 s.

Por quê não em cm? Webcam monocular não dá cm confiáveis sem calibração métrica pesada. A ISO 9241-303 fala em faixa de escritório (~40–75 cm); usamos calibração + razão como *proxy*.

---

## O que entra no banco (exemplo mental)

Imagine 1 minuto em que você ficou 40 s ok, 15 s com pescoço ruim e 5 s sem pose detectada:

- `seconds_monitored = 60`
- `seconds_pose_valid = 55`
- `seconds_good_overall = 40`
- `seconds_bad_neck = 15`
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

Exemplo de leitura na apresentação: “No Mock, a segunda-feira de manhã costuma piorar; no Davi, hoje foram X alertas de pescoço.”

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
