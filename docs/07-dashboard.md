# Dashboard

## Como sobe

O caminho simples é `./up` na raiz, que sobe este servidor junto com o monitor. Sozinha:

```bash
python -m ergovision.dashboard
```

- FastAPI/Uvicorn em `http://127.0.0.1:8765`.
- Abre o navegador (o `./up` usa `--no-browser` e abre a página uma vez).
- Lê `data/ergovision.db` no servidor (mesmo arquivo do monitor).
- Front estático em `dashboard/static/` consome endpoints JSON.
- `./down` encerra o processo.

Não usar sql.js, file picker de `.db` nem hospedagem remota.

## Estados da UI

### Sem banco / banco vazio

Mensagem clara: ainda não há dados (ou o arquivo não existe). Orientar a rodar o monitor ou o seed.

### Com dados

Barra superior:

- título ErgoVision;
- seletor de usuário (`display_name` de `users`);
- abas **Hoje | Semana | Meses**;
- botão Atualizar (refaz as queries).

Faixa de gamificação (usuário selecionado):

- score do período (regra em `08-gamificacao.md`);
- streak atual (dias);
- meta do dia (atingida ou não + % atual do dia);
- badges conquistados.

## Cards do período

| Card | Conteúdo |
| --- | --- |
| Tempo monitorado | Soma de `seconds_monitored` no recorte |
| % boa postura | `seconds_good_overall / seconds_pose_valid` |
| Score | Hoje = `daily_scores.score_0_100`; Semana/Meses = média ponderada por `monitored_minutes` |
| Alertas | Quantidade + duração média dos episódios |
| Qualidade da medição | `seconds_pose_valid / seconds_monitored` |

## Gráficos e tabela

1. **Barras por anomalia** — tempo inadequado de inclinação lateral, inclinação à frente, assimetria, ombros elevados e proximidade no período.
2. **Distribuição temporal** — Hoje e Semana: % boa postura por hora do dia; Meses: por semana.
3. **Tendência** — Hoje: % do dia vs média da semana do mesmo usuário; Semana: um ponto por dia; Meses: um ponto por semana.
4. **Últimos alertas** — até 20 linhas (hora, tipo, duração) no período.

Trocar usuário ou período só refaz consultas. Não há tela de comparação lado a lado entre usuários (a troca no seletor já separa a narrativa da apresentação).

## API mínima prevista

Contratos a detalhar na implementação; nomes sugeridos:

- `GET /api/users`
- `GET /api/summary?user_id=&period=today|week|months`
- `GET /api/anomalies?user_id=&period=`
- `GET /api/hourly?user_id=&period=` (ou weekly para meses)
- `GET /api/trend?user_id=&period=`
- `GET /api/alerts?user_id=&period=&limit=20`
- `GET /api/gamification?user_id=`

Todos os dados de métricas filtrados pelo `user_id` pedido.
