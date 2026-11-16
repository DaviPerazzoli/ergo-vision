# Arquitetura

## Visão geral

Dois processos locais na mesma máquina:

1. **Dashboard** — porta de entrada: usuários, métricas e botão para iniciar/parar a câmera (mesmo processo HTTP).
2. **Monitor** — captura webcam, estima pose, classifica anomalias, alerta, grava SQLite.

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
| `monitor_ui` | Overlay, alerta, notificação opcional, janela da câmera |
| `gamification` | Recalcular score/meta/streak/badges ao fechar o dia/sessão |
| `dashboard_app` | API JSON, CRUD de usuários, start/stop do monitor |
| `dashboard/static` | Porta de entrada: usuários, câmera, Hoje/Semana/Meses |

## Como sobe

Na raiz do repositório:

- `./up` cria o ambiente e sobe a dashboard em `http://127.0.0.1:8765` (a câmera inicia pela página).
- `./down` encerra dashboard e monitor. `q` na janela do monitor encerra só a câmera.

Na página: seletor de usuário, Novo/Renomear/Excluir, Iniciar câmera (com opção de notificação).
