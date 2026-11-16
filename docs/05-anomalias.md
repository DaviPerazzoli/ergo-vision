# Anomalias posturais (três vertentes)

Os limiares abaixo são **limites de triagem do protótipo**, não diagnóstico clínico. Podem ser ajustados após testes, desde que a docs e o código mudem juntos e a fundamentação seja atualizada.

Alerta visual só depois de **10 segundos contínuos** na mesma anomalia. Volta ao adequado ou perda de pose zera o timer daquela anomalia. Timers de anomalias diferentes são independentes. A regra dos 10 s vem do plano de projeto da disciplina (anti-ruído), não de um corte anatômico.

---

## 1. Inclinação inadequada do pescoço

### Métrica

Ângulo (em graus) entre o eixo cabeça–tronco estimado pelos landmarks (ex.: orelha / nariz em relação ao ombro médio) e a vertical. Usa-se o valor absoluto da flexão/inclinação.

### Limiar

**Inadequado se `|ângulo| > 20°`.**

### Fundamentação e referências

| Fonte | O que usa | Como embasa o 20° |
| --- | --- | --- |
| RULA — McAtamney & Corlett (1993) | Método clássico de avaliação postural de membros superiores | Flexão do pescoço: 0–10° → score 1; >10–20° → score 2; **>20° → score 3** (maior pontuação de flexão) |
| Revisão sistemática em *Ergonomics* (2021/2022) | Sintetiza evidência ocupacional sobre flexão cervical e problemas no pescoço | Identifica **20°** como o corte com maior suporte empírico entre exposição de baixo e alto risco |
| EU-OSHA / OSHwiki — working postures | Síntese de fatores de risco musculoesquelético | Relata aumento de risco com flexão da ordem de **20°** mantida por grande parte do tempo; flexões bem maiores (ex. 45°) elevam ainda mais o risco |

**Referências bibliográficas:**

1. McAtamney, L.; Corlett, E. N. **RULA: a survey method for the investigation of work-related upper limb disorders.** *Applied Ergonomics*, v. 24, n. 2, p. 91–99, 1993. Resumo das faixas de pescoço também em materiais didáticos do método, por exemplo: https://www.ergoniza.upv.es/en/?method=rula
2. Dube, A. O. et al. **Exploring the relationship between neck flexion and neck problems in occupational populations: a systematic review of the literature.** *Ergonomics*, v. 65, n. 4, 2021/2022. https://doi.org/10.1080/00140139.2021.1976847 — practitioner summary: 20° como threshold com maior evidência.
3. European Agency for Safety and Health at Work. **Risk factors for musculoskeletal disorders — working postures.** OSHwiki. https://oshwiki.osha.europa.eu/en/themes/risk-factors-musculoskeletal-disorders-working-postures

---

## 2. Assimetria / desnível dos ombros

### Métrica

Ângulo (em graus) entre a linha que liga os landmarks dos ombros esquerdo e direito e a horizontal do frame. O valor usado é o menor desvio, entre 0° e 90°. De frente para a câmera, o ombro esquerdo da pessoa aparece à direita da imagem; sem essa dobra, uma linha nivelada seria lida como 180°.

**Atenção:** esta métrica é **assimetria de altura L/R**, não abdução/flexão do braço (faixas do ANSI/HFES 100 e scores de braço do RULA/REBA são outra coisa).

### Limiar

**Inadequado se `|ângulo_ombros| > 5°`.**

### Fundamentação e referências

Não há um único corte clínico universal “ombro esquerdo vs direito = doença”. RULA/REBA tratam “ombro elevado” como ajuste qualitativo (+1), sem grau de assimetria coronal L/R. Por isso o ErgoVision usa um limiar de **triagem de engenharia** acima da variação típica em assintomáticos:

| Fonte | O que usa | Como embasa o 5° |
| --- | --- | --- |
| Raine & Twomey (1997) | Postura de cabeça e ombros no plano coronal em 160 assintomáticos | Desnível médio dos ombros ≈ **1°**, com desvio-padrão ≈ **2,2°**. Valores em torno de 5° ficam acima da faixa típica (cerca de média + ~2 DP) |
| Guias de posto de trabalho (postura neutra) | Ombros relaxados e nivelados | Reforçam ombros nivelados como alvo ergonômico, sem fixar um ângulo diagnóstico |
| RULA / REBA | Avaliação postural | Úteis como contexto de risco de ombro elevado, mas **não** definem o grau L/R que usamos; documentamos essa diferença para não confundir métricas |

**Referências bibliográficas:**

1. Raine, S.; Twomey, L. T. **Head and shoulder posture variations in 160 asymptomatic women and men.** *Archives of Physical Medicine and Rehabilitation*, v. 78, n. 11, p. 1215–1223, 1997.
2. University of Connecticut — Occupational & Environmental Health. **Workstation adjustment / neutral posture** (ombros relaxados e nivelados). https://health.uconn.edu/occupational-environmental/wp-content/uploads/sites/25/2016/01/workstation_adjustment.pdf
3. McAtamney & Corlett (RULA, 1993) e Hignett & McAtamney (REBA, 2000) — para contraste: “raised shoulder” como ajuste, não ângulo L/R. Visão geral REBA: https://www.ergoniza.upv.es/en/?method=reba

---

## 3. Proximidade excessiva da tela

### Métrica

Razão relativa:

`proximity_ratio = escala_atual / proximity_reference`

em que `escala_atual` é um tamanho aparente da cabeça/ombros no frame (ex.: distância entre ombros em pixels ou bbox da cabeça) e `proximity_reference` veio da calibração daquele usuário. **Não** há distância em centímetros.

### Limiar

**Inadequado se `proximity_ratio ≥ 1,35`** (cerca de 35% mais “perto” que a postura calibrada).

Sem calibração ativa do usuário, a vertente não alerta e também não entra na conta de boa ou ruim: pescoço e ombros seguem normais.

### Fundamentação e referências

A webcam monocular não entrega cm confiáveis sem calibração métrica complexa. O plano do projeto já restringe proximidade a comparação com referência. Os números absolutos da literatura embasam **onde** deve ficar a calibração “boa” e o que significa “perto demais” em termos relativos:

| Fonte | Faixa / recomendação | Como embasa o 1,35 |
| --- | --- | --- |
| ISO 9241-303:2011 | Distância de projeto ≥ **300 mm**; displays de escritório tipicamente **400–750 mm** | A calibração deve representar uma postura dentro dessa faixa. Se a referência está ~55–60 cm, aumentar a escala aparente em ~35% aproxima a estimativa relativa da borda inferior (~40 cm) da faixa de escritório |
| Autoridade sueca de ambiente de trabalho | Distância de visualização frequentemente adequada na ordem de **70–90 cm** (depende do tamanho da tela) | Confirma que “longe demais / perto demais” é contextual; por isso calibramos o usuário em vez de fixar cm |
| Fichas práticas de trabalho com tela | Faixas comuns na ordem de **50–70 cm** | Mesma lógica: banda confortável, não um único número mágico |

O valor **1,35** é portanto um **proxy geométrico** alinhado à ideia de sair da banda ergonômica em direção a distâncias curtas demais — não um telêmetro.

**Referências bibliográficas:**

1. ISO. **ISO 9241-303:2011** — Ergonomics of human-system interaction — Part 303: Requirements for electronic visual displays. Seção de *design viewing distance* (mínimo 300 mm; escritório tipicamente 400–750 mm).
2. Swedish Work Environment Authority (Arbetsmiljöverket). **Vision and lighting when using computers and screens.** https://www.av.se/en/indoor-environment/computers-and-screens/vision-and-lighting-when-using-computers-and-screens/ (menciona ~70–90 cm conforme o contexto).
3. Plano de projeto ErgoVision (disciplina): proximidade por referência calibrada, sem prometer cm absolutos.

---

## Resumo operacional

| Vertente | Condição inadequada | Alerta |
| --- | --- | --- |
| Pescoço | `\|ângulo\| > 20°` | Após 10 s contínuos |
| Ombros | `\|desnível\| > 5°` | Após 10 s contínuos |
| Proximidade | `ratio ≥ 1,35` (com calibração) | Após 10 s contínuos |

Esses valores devem aparecer como constantes nomeadas no código (`NECK_ANGLE_DEG`, `SHOULDER_TILT_DEG`, `PROXIMITY_RATIO`, `ALERT_PERSISTENCE_S = 10`) e permanecer iguais ao texto desta página.
