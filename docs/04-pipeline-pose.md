# Pipeline de captura e pose

## Loop principal do monitor

1. Usuário escolhe o perfil (`mock` ou `davi`) e inicia a sessão.
2. A cada frame:
   - OpenCV captura e redimensiona para **640×480**.
   - MediaPipe estima landmarks.
   - Se a pose for inválida (landmarks essenciais ausentes ou confiança baixa), o instante conta só em `seconds_monitored`, **não** em boa nem em ruim, e não entra em `seconds_pose_valid`.
   - Se a pose for válida, `analysis` calcula as três métricas, classifica adequado/inadequado e atualiza timers de 10 s.
   - Overlay na janela: esqueleto, estado por vertente, alerta se disparado, score do dia (discreto).
3. A cada minuto civil, grava (ou atualiza) uma linha em `minute_stats`.
4. Ao iniciar/encerrar alerta, grava em `alerts`.
5. Ao encerrar a sessão (ou ao fechar o dia), `gamification` atualiza `daily_scores` e `badges_earned`.

## Desempenho

Meta do plano de projeto: média **≥ 15 FPS** em janelas de 60 s, durante cerca de 10 minutos de teste, em 640×480 no computador pessoal usado na avaliação.

Medir FPS pelo tempo do loop completo processado (não só a inferência isolada nem só a exibição).

## Privacidade no pipeline

- Frames existem **somente em RAM**.
- Proibido: `imwrite`, `VideoWriter`, upload, clipboard de imagem, log de frame.
- O que sai do pipeline para disco são números e timestamps via `storage`.

## Calibração no fluxo

Ação “Calibrar proximidade” no monitor (com usuário já escolhido):

- exige pose válida;
- calcula a escala de referência atual;
- desativa calibrações anteriores daquele usuário (`is_active = 0`);
- grava nova linha ativa em `calibration`.

Sem calibração ativa, a vertente de proximidade não dispara alerta (ou fica em estado “não calibrado” no overlay); as outras duas vertentes seguem normais.

## Tratamento de captura inválida

Se a iluminação ou o enquadramento perder os pontos:

- indicar no overlay “pose inválida”;
- não acumular tempo inadequado naquele instante;
- zerar timers de persistência das anomalias (interrupção equivalente a “não confirmado”).
