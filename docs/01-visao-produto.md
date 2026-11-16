# Visão do produto

## Problema

Trabalho remoto e estações improvisadas aumentam o tempo em posturas inadequadas (pescoço, ombros, proximidade da tela). O ErgoVision usa só a webcam do computador para monitorar postura em tempo real, sem sensores vestíveis e sem gravar vídeo.

## Objetivo do software

Protótipo local em Python que:

1. Estima pose com MediaPipe a partir da webcam.
2. Detecta cinco anomalias: inclinação lateral da cabeça, inclinação para a frente, assimetria dos ombros, ombros elevados e proximidade excessiva da tela.
3. Emite alerta visual na janela quando a condição inadequada persiste por 10 segundos; a notificação silenciosa do sistema é opcional ao iniciar a câmera.
4. Grava métricas agregadas em SQLite, separadas por usuário simples (sem senha).
5. Mostra histórico em uma dashboard local (Hoje / Semana / Meses).
6. Aplica gamificação leve (score, meta, streak, badges) para a apresentação.

## Usuários de demonstração

| Slug | Nome na tela | Tipo | Uso |
| --- | --- | --- | --- |
| `mock` | Mock | mock | Meses de histórico gerado para Semana/Meses |
| `davi` | Davi | real | Um dia inteiro de captura ao vivo |

A escolha é um seletor. Não há login nem senha: a separação existe para a apresentação na turma, não como controle de acesso.

## Relação com o plano da disciplina

O plano de projeto da disciplina tratava dashboard e gamificação como **conceituais**. Neste software real eles **foram implementados** de forma simples. O núcleo de visão (anomalias posturais, 15 FPS, imagens só em memória, sem distância absoluta em cm) permanece local; a v1.1 amplia as métricas além das três vertentes iniciais do plano acadêmico.

## O que não entra

- Diagnóstico médico ou prescrição.
- Treinar rede neural do zero.
- Distância da tela em centímetros absolutos.
- Gravação ou transmissão de imagens/vídeo.
- Nuvem, autenticação, ranking entre pessoas.
- Dashboard corporativa multiempresa.
