# Arquitetura

## Visão geral

Dois processos locais na mesma máquina:

1. **Monitor** — captura webcam, estima pose, classifica anomalias, alerta, grava SQLite.
2. **Dashboard** — servidor HTTP local mínimo que lê o mesmo banco e serve a UI no navegador.

Não há nuvem. O banco é um arquivo `data/ergovision.db`.

## Pastas previstas do repositório

```text
ergovision/
  capture/          # OpenCV: webcam, resize 640x480
  pose/             # MediaPipe Pose: landmarks
  analysis/         # 3 anomalias + timer de 10 s
  calibration/      # postura neutra (inclinação, ombros, proximidade)
  storage/          # SQLite: schema, leitura e escrita
  monitor_ui/       # janela OpenCV + escolha de usuário
  gamification/     # score, meta, streak, badges
  dashboard_app/    # FastAPI/Uvicorn + abertura do browser
dashboard/
  static/           # HTML, CSS, JS da dashboard
data/
  ergovision.db     # criado em runtime (não versionar)
docs/               # esta documentação
```

## Fluxo de dados

```mermaid
flowchart TD
  webcam[Webcam] --> capture[capture OpenCV]
  capture --> pose[pose MediaPipe]
  pose --> analysis[analysis 5 anomalias]
  calib[calibration do usuario] --> analysis
  userPick[Usuario no monitor] --> storage[storage SQLite]
  analysis --> storage
  analysis --> alerts[Alerta visual 10s]
  alerts --> storage
  storage --> db[(data/ergovision.db)]
  db --> api[dashboard_app FastAPI]
  browser[Navegador] --> api
  api --> staticUI[dashboard/static]
  storage --> game[gamification]
  game --> storage
```

## Responsabilidades por módulo

| Módulo | Responsabilidade |
| --- | --- |
| `capture` | Abrir câmera, ler frames, redimensionar, nunca persistir imagem |
| `pose` | Inferência MediaPipe e lista de landmarks com confiança |
| `analysis` | Ângulos/razões, comparação com limiares, timers de persistência |
| `calibration` | Gravar e ler a postura neutra ativa (zero da inclinação, razão orelha–ombro, proximidade) |
| `storage` | Criar schema, sessões, minutos, alertas, scores |
| `monitor_ui` | Overlay, alerta, seletor de usuário, botão calibrar |
| `gamification` | Recalcular score/meta/streak/badges ao fechar o dia/sessão |
| `dashboard_app` | API JSON + servir estáticos; comando único para subir |
| `dashboard/static` | UI Hoje/Semana/Meses, seletor de usuário, gráficos |

## Como sobe

Na raiz do repositório:

- `./up` cria o ambiente, sobe a dashboard em `http://127.0.0.1:8765` e abre o monitor.
- `./down` encerra os dois. `q` na janela do monitor encerra só o monitor; a dashboard continua no ar.

Para a apresentação em dois terminais, com o ambiente já ativo: `python -m ergovision.dashboard` e `python -m ergovision.monitor --user davi`. Na página, o seletor troca Mock e Davi.
