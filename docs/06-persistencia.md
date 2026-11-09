# Persistência (SQLite)

## Arquivo

`data/ergovision.db` — um banco local, sem servidor. Não versionar o arquivo no git (apenas o schema e, se útil, um script de seed).

**Nunca gravar:** frames, screenshots, vídeo, landmarks frame a frame, senhas, dados fora da máquina.

Unidade temporal principal do histórico: **minuto** (`minute_stats`), não frame.

## Tabelas

### `users`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `slug` | TEXT UNIQUE NOT NULL | `mock`, `davi` |
| `display_name` | TEXT NOT NULL | Nome na UI |
| `kind` | TEXT NOT NULL | `real` ou `mock` |
| `created_at` | TEXT NOT NULL | ISO local |

Seed inicial cria os dois usuários de demonstração.

### `sessions`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `user_id` | INTEGER NOT NULL | FK → `users.id` |
| `started_at` | TEXT NOT NULL | |
| `ended_at` | TEXT | |
| `source` | TEXT NOT NULL | `live` ou `mock` |

Toda métrica de monitoramento amarra-se a uma sessão (e portanto a um usuário).

### `minute_stats`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `session_id` | INTEGER NOT NULL | FK → `sessions.id` |
| `minute_start` | TEXT NOT NULL | `YYYY-MM-DDTHH:MM` local |
| `seconds_monitored` | INTEGER | 0–60 |
| `seconds_pose_valid` | INTEGER | Pose detectada |
| `seconds_good_overall` | INTEGER | Pose válida e as 3 vertentes adequadas |
| `seconds_bad_neck` | INTEGER | |
| `seconds_bad_shoulders` | INTEGER | |
| `seconds_bad_proximity` | INTEGER | |
| `avg_neck_angle` | REAL NULL | Média no minuto |
| `avg_shoulder_delta` | REAL NULL | |
| `avg_proximity_ratio` | REAL NULL | |
| `alerts_started` | INTEGER | Alertas que **iniciaram** nesse minuto |

UNIQUE (`session_id`, `minute_start`).

Os segundos “ruins” **podem se sobrepor** (pescoço e ombros ao mesmo tempo). Não formam partição de 100%. A dashboard mostra cada anomalia em separado.

`% boa postura` = `seconds_good_overall / seconds_pose_valid` (0 se não houve pose válida).

### `alerts`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `session_id` | INTEGER NOT NULL | |
| `anomaly` | TEXT NOT NULL | `neck`, `shoulders` ou `proximity` |
| `started_at` | TEXT NOT NULL | Momento em que os 10 s se completaram |
| `ended_at` | TEXT | |
| `duration_s` | REAL | Duração total do episódio inadequado (inclui os 10 s iniciais) |

### `calibration`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `user_id` | INTEGER NOT NULL | |
| `created_at` | TEXT NOT NULL | |
| `proximity_reference` | REAL NOT NULL | Escala de referência |
| `is_active` | INTEGER NOT NULL | 1 = vigente; no máximo uma ativa por usuário |

### `daily_scores`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `user_id` | INTEGER NOT NULL | |
| `date` | TEXT NOT NULL | `YYYY-MM-DD` |
| `score_0_100` | INTEGER | |
| `good_posture_pct` | REAL | |
| `alerts_total` | INTEGER | |
| `monitored_minutes` | REAL | |
| `streak_after` | INTEGER | Streak no fim daquele dia |
| `meta_atingida` | INTEGER | 0/1 |

PRIMARY KEY (`user_id`, `date`).

### `badges_earned`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `user_id` | INTEGER NOT NULL | |
| `badge_id` | TEXT NOT NULL | Ver `08-gamificacao.md` |
| `earned_at` | TEXT NOT NULL | |
| `date` | TEXT NOT NULL | Dia em que conquistou |

PRIMARY KEY (`user_id`, `badge_id`) — cada badge uma vez por usuário.

## Períodos da dashboard (consultas)

Sempre filtrar por `user_id` (via `sessions` ou `daily_scores`):

- **Hoje:** data local corrente.
- **Semana:** últimos 7 dias corridos incluindo hoje.
- **Meses:** do primeiro dia do mês atual até hoje, mais meses anteriores presentes no banco (o seed do `mock` cobre vários meses).

## Mock vs live

- Sessões `source = mock` alimentam o usuário `mock`.
- Sessões `source = live` alimentam `davi` (e futuros usuários reais).
- O seed importa agregados já em formato de `minute_stats` / `alerts` / `daily_scores`; não mistura com a sessão ao vivo do dia da apresentação.
