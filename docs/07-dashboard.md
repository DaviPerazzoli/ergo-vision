# Dashboard

## Como sobe

A dashboard é a **porta de entrada** da aplicação. O caminho simples:

```bash
./up
```

Só sobe o servidor e abre o navegador. A câmera **não** inicia sozinha.

Sozinha:

```bash
python -m ergovision.dashboard
```

- FastAPI/Uvicorn em `http://127.0.0.1:8765`.
- Lê `data/ergovision.db` no servidor (mesmo arquivo do monitor).
- Front estático em `dashboard/static/` consome endpoints JSON.
- `./down` encerra dashboard e monitor (se a câmera tiver sido ligada pela página).

Não usar sql.js, file picker de `.db` nem hospedagem remota.

## Usuários na página

Barra superior:

- seletor de usuário (`display_name`);
- **Novo** — modal com um nome; `POST /api/users` cria `kind=real` e gera `slug` único;
- **Renomear** — muda só o nome (`PATCH /api/users/{id}`); o `slug` permanece;
- **Excluir** — confirma e apaga o usuário e o histórico dele (`DELETE /api/users/{id}`).

Mock e Davi só são inseridos quando a tabela `users` está vazia (banco novo). Se alguém apagar um deles, não voltam sozinhos.

## Câmera pela página

Faixa **Iniciar câmera** / **Parar câmera**:

1. O select define quem está na frente da câmera.
2. **Iniciar câmera** abre um passo com a opção **Enviar notificações nos alertas** (padrão desligado).
3. `POST /api/monitor/start` com `{ user_id, notify }` sobe o processo OpenCV em segundo plano.
4. O texto `ALERTA` na janela da câmera aparece sempre; a notificação silenciosa do sistema só sai se `notify` for verdadeiro.
5. **Parar câmera** ou `q` na janela OpenCV encerra o monitor.

Um segundo start enquanto o monitor está no ar responde **409**.

## Estados da UI

### Sem métricas no período

Mensagem clara. No Mock, abrir Semana ou Meses. Em usuário real, iniciar a câmera primeiro.

### Com dados

Abas **Hoje | Semana | Meses**, botão Atualizar, faixa de gamificação, cards, gráficos e tabela de alertas — filtrados pelo usuário do select.

## Cards do período

| Card | Conteúdo |
| --- | --- |
| Tempo monitorado | Soma de `seconds_monitored` no recorte |
| % boa postura | `seconds_good_overall / seconds_pose_valid` |
| Score | Hoje = `daily_scores.score_0_100`; Semana/Meses = média ponderada por `monitored_minutes` |
| Alertas | Quantidade + duração média dos episódios |
| Qualidade da medição | `seconds_pose_valid / seconds_monitored` |

## Gráficos e tabela

1. **Barras por anomalia** — tempo inadequado das cinco anomalias no período.
2. **Distribuição temporal** — Hoje e Semana: % boa postura por hora; Meses: por semana.
3. **Tendência** — Hoje: % do dia vs média da semana; Semana: por dia; Meses: por semana.
4. **Últimos alertas** — até 20 linhas (hora, tipo, duração).

## API

- `GET /api/users`
- `POST /api/users` — `{ display_name }`
- `PATCH /api/users/{id}` — `{ display_name }`
- `DELETE /api/users/{id}`
- `GET /api/monitor/status`
- `POST /api/monitor/start` — `{ user_id, notify }`
- `POST /api/monitor/stop`
- `GET /api/summary?user_id=&period=today|week|months`
- `GET /api/anomalies?user_id=&period=`
- `GET /api/distribution?user_id=&period=`
- `GET /api/trend?user_id=&period=`
- `GET /api/alerts?user_id=&period=&limit=20`
- `GET /api/gamification?user_id=`

Todos os dados de métricas filtrados pelo `user_id` pedido.
