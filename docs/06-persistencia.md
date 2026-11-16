# Persistência (SQLite)

## Arquivo

`data/ergovision.db` — um banco local, sem servidor. Não versionar o arquivo no git (apenas o schema e, se útil, um script de seed).

**Nunca gravar:** frames, screenshots, vídeo, landmarks frame a frame, senhas, dados fora da máquina.

Unidade temporal principal do histórico: **minuto** (`minute_stats`), não frame.

Schema version: `PRAGMA user_version = 4`. Bancos v1 são migrados ao abrir (renomeia anomalias `neck`→`head_lateral`, `shoulders`→`shoulder_asymmetry` e acrescenta colunas novas). Na v3, a calibração ativa perde o zero da inclinação e a razão de elevação (troca 3D→pixels). Na v4, só a razão de elevação é zerada de novo (orelha–ombro → nariz–ombro); inclinação e proximidade permanecem. Nova tecla `c` grava a razão nova.

## Tabelas

### `users`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `slug` | TEXT UNIQUE NOT NULL | Gerado a partir do nome; estáveis: `mock`, `davi` |
| `display_name` | TEXT NOT NULL | Nome na UI (editável) |
| `kind` | TEXT NOT NULL | `real` ou `mock` |
| `created_at` | TEXT NOT NULL | ISO local |

Em banco novo (tabela `users` vazia), o seed cria Mock e Davi. Usuários novos vêm da dashboard (`kind=real`). Renomear muda só `display_name`. Excluir remove sessões, minutos, alertas, calibração, scores e badges daquele `user_id`.

### `sessions`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `user_id` | INTEGER NOT NULL | FK → `users.id` |
| `started_at` | TEXT NOT NULL | |
| `ended_at` | TEXT | |
| `source` | TEXT NOT NULL | `live` ou `mock` |

### `minute_stats`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `session_id` | INTEGER NOT NULL | FK → `sessions.id` |
| `minute_start` | TEXT NOT NULL | `YYYY-MM-DDTHH:MM` local |
| `seconds_monitored` | INTEGER | 0–60 |
| `seconds_pose_valid` | INTEGER | Pose detectada |
| `seconds_good_overall` | INTEGER | Pose válida e nenhuma anomalia ativa ruim |
| `seconds_bad_head_lateral` | INTEGER | |
| `seconds_bad_forward_lean` | INTEGER | |
| `seconds_bad_shoulder_asymmetry` | INTEGER | |
| `seconds_bad_shoulder_elevation` | INTEGER | |
| `seconds_bad_proximity` | INTEGER | |
| `avg_head_lateral_deg` | REAL NULL | |
| `avg_forward_lean_delta_deg` | REAL NULL | Desvio vs zero calibrado |
| `avg_shoulder_asymmetry_deg` | REAL NULL | |
| `avg_ear_shoulder_ratio` | REAL NULL | |
| `avg_proximity_ratio` | REAL NULL | |
| `alerts_started` | INTEGER | Alertas que **iniciaram** nesse minuto |

UNIQUE (`session_id`, `minute_start`).

Os segundos “ruins” **podem se sobrepor**. Não formam partição de 100%.

`% boa postura` = `seconds_good_overall / seconds_pose_valid` (0 se não houve pose válida).

### `alerts`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `session_id` | INTEGER NOT NULL | |
| `anomaly` | TEXT NOT NULL | `head_lateral`, `forward_lean`, `shoulder_asymmetry`, `shoulder_elevation` ou `proximity` |
| `started_at` | TEXT NOT NULL | Momento em que os 10 s se completaram |
| `ended_at` | TEXT | |
| `duration_s` | REAL | Duração total do episódio (inclui os 10 s iniciais) |

### `calibration`

| Coluna | Tipo | Notas |
| --- | --- | --- |
| `id` | INTEGER PK | |
| `user_id` | INTEGER NOT NULL | |
| `created_at` | TEXT NOT NULL | |
| `proximity_reference` | REAL NOT NULL | Largura dos ombros na postura neutra |
| `forward_lean_zero_deg` | REAL NULL | Ângulo sagital zerado na calibração |
| `forward_axis_x` | REAL NULL | Eixo “para a câmera” (xz) |
| `forward_axis_z` | REAL NULL | |
| `ear_shoulder_ratio` | REAL NULL | Razão nariz–ombro neutra (nome histórico da coluna) |
| `is_active` | INTEGER NOT NULL | 1 = vigente; no máximo uma ativa por usuário |

Calibrações antigas só com `proximity_reference` deixam inclinação à frente e ombros elevados inativos até nova tecla `c`.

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
- **Meses:** do primeiro dia do mês atual até hoje, mais meses anteriores presentes no banco.

## Mock vs live

- Sessões `source = mock` alimentam o usuário `mock`.
- Sessões `source = live` alimentam `davi` (e futuros usuários reais).
- O seed importa agregados já em formato de `minute_stats` / `alerts` / `daily_scores`; não mistura com a sessão ao vivo do dia da apresentação.
