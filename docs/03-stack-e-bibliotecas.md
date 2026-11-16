# Stack e bibliotecas

## Visão geral

| Peça | Papel |
| --- | --- |
| Python 3 | Linguagem do monitor, storage, API e gamificação |
| OpenCV (`opencv-python`) | Captura da webcam, desenho do overlay, janela do monitor |
| MediaPipe | Estimativa de pose (landmarks) em tempo real |
| SQLite (`sqlite3` stdlib) | Persistência local de métricas e eventos |
| FastAPI + Uvicorn | Servidor local da dashboard |
| HTML / CSS / JS | Front da dashboard (gráficos no navegador) |

## OpenCV

Biblioteca clássica de visão. No ErgoVision:

- abre a webcam;
- entrega frames BGR;
- redimensiona para 640×480;
- desenha esqueleto, textos de alerta e score;
- mostra a janela do monitor sem a barra de botões do Qt (`WINDOW_GUI_NORMAL`).

Não classifica postura. Não treina modelo.

## MediaPipe Pose

Framework Google de percepção. Usamos o modelo de pose (família BlazePose): a cada frame devolve landmarks corporais com coordenadas normalizadas e confiança.

Por baixo há uma **rede neural pré-treinada** (inferência). O grupo **não** treina nem implementa a CNN. As anomalias são regras geométricas sobre `pose_landmarks` (imagem) e `pose_world_landmarks` (metros), sem usar o quadril.

Licença: Apache 2.0 (repositório oficial google-ai-edge/mediapipe).

## SQLite

Um arquivo `data/ergovision.db`. Sem servidor de banco. Ideal para app desktop, agregações por dia/semana/mês e dois usuários de demo no mesmo arquivo.

Escrita: processo do monitor (e scripts de seed).  
Leitura: `dashboard_app` via API.

## Dashboard: FastAPI + front estático

- `python -m ergovision.dashboard` sobe Uvicorn em `127.0.0.1:8765` e abre o navegador.
- Endpoints JSON leem o SQLite filtrando por `user_id` e período.
- O front em `dashboard/static/` só consome a API e renderiza cards/gráficos.

Não usamos sql.js, file picker de `.db`, Streamlit nem hospedagem remota. “Localhost” aqui significa processo local na máquina da demo, não deploy na internet.

## O que fica de fora da stack

- Banco remoto (Postgres, etc.).
- Autenticação / JWT / senhas.
- Upload de vídeo ou frames.
- Treinamento com TensorFlow/PyTorch próprio.
