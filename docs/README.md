# Documentação do ErgoVision

Esta pasta descreve o software: monitoramento postural local com visão computacional, cinco anomalias (v1.1), alertas, SQLite multi-usuário, dashboard local e gamificação leve.

Comece pelo [`../README.md`](../README.md) (visão geral com exemplos). Depois use os arquivos abaixo para o detalhe. Se algo precisar mudar, ajuste a docs na mesma tarefa que o código.

## Índice

| Arquivo | Conteúdo |
| --- | --- |
| [01-visao-produto.md](01-visao-produto.md) | Objetivo, o que entra e o que não entra |
| [02-arquitetura.md](02-arquitetura.md) | Módulos, pastas e fluxo de dados |
| [03-stack-e-bibliotecas.md](03-stack-e-bibliotecas.md) | OpenCV, MediaPipe, SQLite, FastAPI |
| [04-pipeline-pose.md](04-pipeline-pose.md) | Captura, pose, FPS, frames só em memória |
| [05-anomalias.md](05-anomalias.md) | Cinco anomalias, limiares, calibração e referências |
| [06-persistencia.md](06-persistencia.md) | Schema SQLite e o que é gravado |
| [07-dashboard.md](07-dashboard.md) | Servidor local, telas e métricas |
| [08-gamificacao.md](08-gamificacao.md) | Score, meta, streak e badges |
| [09-privacidade-e-limites.md](09-privacidade-e-limites.md) | Privacidade e fora de escopo |
| [10-apresentacao-e-dados-demo.md](10-apresentacao-e-dados-demo.md) | Usuários mock/davi e roteiro de demo |
| [demo.md](demo.md) | Roteiro do vídeo: o que mostrar e o que falar |

## Fluxo em uma frase

Webcam → OpenCV → MediaPipe Pose → regras das 3 anomalias → SQLite por usuário → dashboard local (FastAPI + HTML/JS) e gamificação.

## Regra do repositório

Mudanças de código devem atualizar o markdown correspondente. A Cursor rule `.cursor/rules/update-docs-on-code-change.mdc` formaliza isso.
