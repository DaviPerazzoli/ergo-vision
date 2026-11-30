# Anomalias posturais (v1.1)

Os limiares abaixo são **limites de triagem do protótipo**, não diagnóstico clínico. Podem ser ajustados após testes, desde que a docs e o código mudem juntos e a fundamentação seja atualizada.

Alerta visual só depois de **10 segundos contínuos** na mesma anomalia. Volta ao adequado ou perda de pose zera o timer daquela anomalia. Timers de anomalias diferentes são independentes. A regra dos 10 s é anti-ruído de software, não um corte anatômico.

Pontos usados: nariz, orelhas e ombros. O quadril **não** entra — a webcam de notebook costuma enquadrar só do peito para cima.

---

## Por que a calibração zera a inclinação

A câmera fica no topo da tela. Com a tela aberta, ela olha um pouco para baixo. Um tronco reto já parece “inclinado” em relação ao eixo da lente. Por isso a tecla `c`, com a pessoa sentada reta e os ombros relaxados, grava:

- o ângulo sagital ombro→orelha como **zero** da inclinação à frente;
- a razão vertical orelha–ombro (ombros relaxados);
- a largura aparente dos ombros (proximidade).

Sem essa calibração, **inclinação à frente**, **ombros elevados** e **proximidade** ficam inativas (nem boas nem ruins). Inclinação lateral e assimetria dos ombros continuam ativas. Se mudar a abertura da tela ou a altura do notebook, calibre de novo.

---

## 1. Inclinação lateral da cabeça (`head_lateral`)

### Métrica

Ângulo 2D (em graus) entre o eixo orelha–ombro (meio dos ombros) e a vertical da imagem. Valor absoluto. Não representa a “corcunda” sagital.

### Limiar

**Inadequado se `|ângulo| > 20°`.**

### Fundamentação

| Fonte | Como embasa o 20° |
| --- | --- |
| RULA — McAtamney & Corlett (1993) | Flexão do pescoço >20° → score 3 |
| Revisão em *Ergonomics* (Dube et al.) | 20° como corte com maior suporte ocupacional |
| EU-OSHA / OSHwiki | Aumento de risco com flexão da ordem de 20° mantida |

**Referências:** McAtamney & Corlett, *Applied Ergonomics*, 1993; Dube et al., *Ergonomics*, https://doi.org/10.1080/00140139.2021.1976847; https://oshwiki.osha.europa.eu/en/themes/risk-factors-musculoskeletal-disorders-working-postures

---

## 2. Inclinação para a frente (`forward_lean`)

### Métrica

No 3D (`pose_world_landmarks` do MediaPipe, em metros), ângulo sagital do vetor meio dos ombros → meio das orelhas em relação à vertical do mundo (eixo y para cima). A direção “para a câmera” é o eixo xz em que o nariz fica à frente dos ombros **no instante da calibração** — assim a tela inclinada do notebook não marca postura boa como ruim.

Do peito para cima só existe esse trecho vertical confiável. Flexão do pescoço e queda do tronco em direção à tela caem no mesmo sinal. O software **não** chama esse número de CVA clínico (CVA usa C7 e foto de perfil; o MediaPipe não tem C7).

Overlay mostra o desvio em relação ao zero e o ângulo absoluto.

### Limiar

**Inadequado se `|ângulo_atual − zero_calibrado| ≥ 8°`.** Sem calibração, inativa. O desvio vale nos dois sentidos: com a lente olhando de cima, ir para a tela faz o número na tela cair (fica negativo) em vez de subir. O MediaPipe subestima a flexão sagital na webcam; 8° é o corte operacional após calibração.

### Fundamentação

| Fonte | Como embasa |
| --- | --- |
| OSHA eTools — computer workstation | Cabeça/pescoço em linha com o torso; orelhas sobre os ombros, sem ir para a frente |
| CVA &lt; ~50° (Physiopedia; Ghamkhar & Kahlaee) | Corte clínico clássico de cabeça anteriorizada — usado só como **motivação** do que medir, não como valor exibido |
| Webcam monocular | Corte operacional = \|desvio\| ≥ 8° da postura neutra calibrada, não grau clínico absoluto |

**Referências:** https://www.osha.gov/etools/computer-workstations/checklists/evaluation ; https://www.physio-pedia.com/Craniovertebral_angle ; Ghamkhar & Kahlaee, revisão em https://pmc.ncbi.nlm.nih.gov/articles/PMC11012400/

---

## 3. Assimetria dos ombros (`shoulder_asymmetry`)

### Métrica

Menor desvio da linha dos ombros em relação à horizontal do frame, entre 0° e 90°. De frente, o ombro esquerdo da pessoa aparece à direita da imagem; ângulos &gt;90° são dobrados (`180 − ângulo`).

É **assimetria L/R**, não abdução do braço.

### Limiar

**Inadequado se `|ângulo| > 5°`.** Não precisa de calibração.

### Fundamentação

Raine & Twomey (1997): desnível médio ≈ 1°, DP ≈ 2,2° em assintomáticos; ~5° fica acima da faixa típica. Guias de posto (ombros nivelados) reforçam o alvo sem fixar grau diagnóstico.

**Referência:** Raine, S.; Twomey, L. T. *Arch Phys Med Rehabil*, 1997.

---

## 4. Ombros elevados (`shoulder_elevation`)

### Métrica

Razão `distância_vertical_média(nariz, ombros) / largura_ombros` em **pixels da imagem**, comparada com a calibração. O nariz não sobe com o headphone; o ponto de ombro do MediaPipe sobe pouco sozinho. Quando os dois ombros sobem na foto, a distância nariz–ombro encolhe. Inclinar para a frente não encolhe essa razão na imagem (em geral afasta o nariz).

### Limiar

**Inadequado se `razão_atual ≤ 0,96 × razão_calibrada`** (encolhe ≥4%). Sem calibração, inativa. O overlay mostra a porcentagem da calibração.

### Fundamentação

OSHA e HSE pedem ombros **relaxados**, não elevados/encolhidos, sem um grau universal. CCOHS associa apoiar o braço alto demais a ombros encolhidos. O 4% é corte de engenharia relativo à postura neutra da pessoa na imagem.

**Referências:** https://www.hse.gov.uk/MSD/dse/good-posture.htm ; checklist OSHA acima; CCOHS office ergonomics.

---

## 5. Proximidade excessiva da tela (`proximity`)

### Métrica

`proximity_ratio = escala_atual / proximity_reference`, com escala = distância entre ombros em pixels. **Não** há centímetros.

### Limiar

**Inadequado se `ratio ≥ 1,20`.** Sem calibração, inativa.

### Fundamentação

ISO 9241-303: distância de projeto tipicamente 400–750 mm (mínimo 300 mm). O 1,20 é proxy geométrico de “saiu da banda calibrada em direção à tela” (ombros 20% mais largos na imagem), não um telêmetro. O 1,35 exigia aproximar o rosto até quase preencher o quadro.

**Referência:** ISO 9241-303:2011.

---

## Suavização 3D

Antes do limiar, `forward_lean` e a razão orelha–ombro passam por média exponencial com meia-vida de **0,5 s** (`SMOOTH_HALF_LIFE_S`), para amortecer o ruído do eixo z do MediaPipe.

---

## Resumo operacional

| Anomalia | Condição inadequada | Calibração |
| --- | --- | --- |
| `head_lateral` | `\|ângulo\| > 20°` | Não |
| `forward_lean` | \|desvio\| ≥ 8° do zero | Sim |
| `shoulder_asymmetry` | `\|desnível\| > 5°` | Não |
| `shoulder_elevation` | razão nariz–ombro ≤ 0,96 × referência (imagem) | Sim |
| `proximity` | ratio ≥ 1,20 | Sim |

Constantes no código: `HEAD_LATERAL_DEG`, `FORWARD_LEAN_DELTA_DEG`, `SHOULDER_ASYMMETRY_DEG`, `SHOULDER_RAISE_RATIO`, `PROXIMITY_RATIO`, `ALERT_PERSISTENCE_S = 10`, `SMOOTH_HALF_LIFE_S = 0.5`.
