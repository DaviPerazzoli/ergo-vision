# Gamificação

Camada leve para a apresentação, sempre derivada do SQLite do **mesmo usuário**. Sem ranking social, sem nuvem, sem loja de pontos.

## Score diário (0–100)

1. `good_posture_pct` = `seconds_good_overall / seconds_pose_valid` no dia (0 se não houve pose válida).
2. Base = percentual arredondado (0–100).
3. Penalidade: **−2 pontos** por alerta com `duration_s > 30`.
4. Teto de penalidade: **−30**.
5. Resultado limitado a 0–100 → `daily_scores.score_0_100`.

## Meta diária

Atingida (`meta_atingida = 1`) se:

- `good_posture_pct >= 70`, e
- `monitored_minutes >= 30`.

## Streak

- Cada dia em que a meta é atingida aumenta a sequência em 1 (em relação ao dia anterior da sequência, ou inicia em 1).
- Dia com monitoramento suficiente (`monitored_minutes >= 30`) e meta **não** atingida → streak volta a 0.
- Dia sem monitoramento suficiente → não aumenta e **não** zera.
- `streak_after` em `daily_scores` guarda o valor no fim daquele dia.
- A UI mostra o streak corrente = `streak_after` do último dia relevante do usuário.

## Badges (uma vez por usuário)

| `badge_id` | Condição |
| --- | --- |
| `first_session` | Primeira sessão com pelo menos 15 minutos monitorados |
| `no_proximity_day` | Um dia com meta atingida e zero alertas de `proximity` |
| `streak_5` | `streak_after` chegou a 5 |

Gravados em `badges_earned`. Não se removem depois.

## Feedback no monitor

- Após alerta, quando a postura volta ao adequado: estado visual de “corrigido” no overlay.
- Score do dia pode aparecer de forma discreta num canto da janela OpenCV.

## Onde aparece na dashboard

Faixa superior: score do período, streak, meta do dia, lista de badges. Detalhe das regras permanece neste arquivo; a dashboard só exibe os valores já calculados.
