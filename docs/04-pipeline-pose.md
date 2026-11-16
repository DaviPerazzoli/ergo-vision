# Pipeline de captura e pose

## Loop principal do monitor

1. Na dashboard, escolhe o usuário e inicia a câmera (com ou sem notificações).
2. A cada frame:
   - OpenCV captura e redimensiona para **640×480**.
   - MediaPipe estima landmarks.
   - Se a pose for inválida (landmarks essenciais ausentes ou confiança baixa), o instante conta só em `seconds_monitored`, **não** em boa nem em ruim, e não entra em `seconds_pose_valid`.
   - Se a pose for válida, `analysis` calcula as cinco métricas (2D + world 3D), suaviza as 3D (~0,5 s), classifica adequado/inadequado e atualiza timers de 10 s.
   - Overlay na janela (sem toolbar do Qt): esqueleto e texto em bloco semitransparente (estado por anomalia, desvio à frente, alerta, score).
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

Tecla `c` no monitor (“calibrar postura neutra”), sentado reto e com ombros relaxados:

- exige pose válida e ombros visíveis;
- grava largura dos ombros (proximidade), ângulo sagital ombro→orelha como zero da inclinação à frente (eixo definido pelo nariz), e razão nariz–ombro em pixels da imagem;
- ao completar 10 s de anomalia, o texto na janela muda sempre; se a sessão foi aberta com notificações ligadas, tenta aviso silencioso do sistema (Linux: `notify-send`; Windows: toast PowerShell);
- desativa calibrações anteriores daquele usuário (`is_active = 0`);
- grava nova linha ativa em `calibration`.

Sem calibração, proximidade, inclinação à frente e ombros elevados ficam “não calibrado” e não alertam. Inclinação lateral e assimetria dos ombros seguem ativas. O Pose Landmarker devolve `pose_landmarks` (imagem) e `pose_world_landmarks` (metros); só nariz, orelhas e ombros são lidos — sem quadril.

## Tratamento de captura inválida

Se a iluminação ou o enquadramento perder os pontos:

- indicar no overlay “pose inválida”;
- não acumular tempo inadequado naquele instante;
- zerar timers de persistência das anomalias (interrupção equivalente a “não confirmado”).
