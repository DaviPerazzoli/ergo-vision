# Roteiro do vídeo de demonstração

Vídeo curto para a apresentação do trabalho. O foco é visão computacional: webcam, pose, geometria das anomalias e o que vira métrica. Dashboard e gamificação entram só no fim, como prova de que o frame não fica guardado — só números.

Alvo: **4 a 6 minutos**. Grave a tela da dashboard e a janela da câmera. Não precisa mostrar cadastro de usuário, notificações do sistema nem cada badge.

O plano da disciplina pede três anomalias (inclinação do pescoço, assimetria dos ombros, proximidade). O software mostra cinco: as três, mais inclinação à frente e ombros elevados. Diga isso uma vez, no começo da janela da câmera, e não repita o plano inteiro.

## Antes de gravar

1. `./up` e espere a página em `http://127.0.0.1:8765`.
2. Usuário **Davi** no select. Se a calibração antiga for de outro ângulo de tela, recalibre na hora (cena 3).
3. Luz de frente, peito e cabeça no quadro. A câmera do notebook olha um pouco para baixo: isso entra na fala da calibração.
4. Enquadramento da gravação: janela da câmera grande o bastante para ler o texto do canto. Se abrir pequena, estique uma vez antes de começar a falar.
5. Deixe **Mock** pronto para o corte final (Semana ou Meses já carregados uma vez, para não travar na hora).
6. Não abra o terminal cheio de log. Se precisar mostrar o comando, mostre só `./up`.

O que a janela escreve, para você não inventar número na hora:

- Lateral, À frente, Assimetria, Ombros elev., Proximidade, cada uma `ok` ou `ruim` com o valor.
- Sem calibração: à frente, ombros elevados e proximidade ficam **não calibrado**. Lateral e assimetria já funcionam.
- Cabeçalho: `Postura ok`, `ALERTA: …` ou `Postura corrigida`.
- Rodapé: score do dia, FPS, `c` calibra, `q` sai.

Segure cada pose **mais de 10 segundos** e fale durante a espera. O alerta não é instantâneo de propósito.

As falas abaixo estão prontas para ler. O que está em **Mostrar** é direção, não entra no áudio.

## Cena 1 — O que o software é (20–30 s)

**Mostrar:** a dashboard já aberta, sem iniciar a câmera.

**Falar:**

Este é um monitor de postura que usa só a webcam do notebook. Roda em Python, nesta máquina, sem sensor no corpo. A imagem não é gravada: o quadro fica na memória, e o que vai para o disco são números. O plano da disciplina pedia pescoço, ombros e proximidade. O software faz essas três, e mais duas: inclinação para a frente e ombros elevados.

Não clique em Novo, Renomear ou Excluir.

## Cena 2 — Da imagem aos pontos (40–50 s)

**Mostrar:** **Davi** → **Iniciar câmera** (notificações desligadas). Assim que a janela abrir, fique parado, de frente, ombros no quadro. Aponte o esqueleto e o bloco de texto enquanto fala.

**Falar:**

O OpenCV lê a câmera e reduz a imagem para 640 por 480. O MediaPipe marca os pontos do corpo. A gente usa o nariz, as orelhas e os ombros. O quadril fica de fora, porque a webcam do notebook quase nunca vê a cintura. Essas linhas são só para a gente enxergar o que foi marcado. A decisão não vem de um modelo que a gente treinou: é a geometria desses pontos. Aqui embaixo está a taxa de quadros. A meta do plano é ficar, em média, em pelo menos 15 por segundo, nesse tamanho.

Se a pose sumir ao virar o rosto, diga: “Se a pose some, esse instante não conta como postura ruim. O relógio daquela anomalia zera.” Não force o erro se a luz estiver boa.

## Cena 3 — Calibração (30–40 s)

**Mostrar:** sentado reto, ombros relaxados, distância normal da tela. Aperte `c` no meio da fala, quando disser que grava o zero. O texto deixa de dizer “não calibrado”.

**Falar:**

A câmera fica em cima da tela e olha um pouco para baixo. Se eu sentar reto, a lente ainda me vê inclinado. Por isso eu aperto c agora: sentado reto, ombros relaxados, na distância em que vou trabalhar. Isso grava o meu zero. A inclinação para a frente, a altura dos ombros e a largura deles na imagem. Sem esse zero, à frente, ombros elevados e proximidade não alertam. Lateral e assimetria funcionam mesmo sem calibrar. E isso não é distância em centímetros. Proximidade é quantas vezes os ombros ficaram mais largos na foto, em relação a este instante.

## Cena 4 — As anomalias, uma por uma (cerca de 2,5 min)

Faça nesta ordem. Entre uma e outra, volte ao neutro até o texto sair de `ALERTA` (aparece `Postura corrigida` por um instante). Não faça duas poses ao mesmo tempo, senão o alerta mistura os nomes.

Comece a falar quando o número daquela anomalia já estiver `ruim` e o alerta do topo ainda não apareceu. Cada fala cabe nessa espera. A dos dez segundos só entra na primeira.

**Antes da primeira pose, uma frase só:**

Parte desses cortes vem de referência ergonômica. Onde a webcam não mede o que o texto mediu, o número é nosso, depois de testar com a gente sentados na frente da câmera. As fontes estão na documentação que vai junto com o código.

| Ordem | O que fazer | O que falar |
| --- | --- | --- |
| 1 | Incline a cabeça para um lado, orelha em direção ao ombro. | Esta é a inclinação lateral. Eu meço o ângulo entre a orelha e o meio dos ombros, contra a vertical da foto. Passou de 20 graus, está ruim. Esses 20 graus vêm do RULA, uma ficha de ergonomia do posto de trabalho: lá, pescoço flexionado acima de 20 graus já pede correção. A câmera é de frente, então eu uso o mesmo corte para a cabeça tombada para o lado, que é o que a imagem mostra. O número muda na hora. O alerta no topo só aparece se eu ficar assim por dez segundos seguidos. Esse atraso a gente colocou nos testes, para um bocejo não virar alerta. |
| 2 | Curve o tronco e a cabeça em direção à tela, sem levantar um ombro só. | Agora é a inclinação para a frente. No espaço do MediaPipe, eu vejo o quanto a linha do ombro até a orelha saiu do zero que eu calibrei. Oito graus ou mais, para qualquer lado desse zero, está ruim. A lente olha de cima, então o número na tela pode cair em vez de subir quando eu vou para a tela. A literatura pede a cabeça alinhada com o tronco, mas não entrega um grau que essa webcam acerte. Nos testes, um corte menor marcava a gente sentado reto. Oito graus além da calibração foi o que segurou o alerta para quando a gente realmente saía do neutro. |
| 3 | Levante só um ombro. | Assimetria é um ombro mais alto que o outro. Eu meço a inclinação da linha dos ombros em relação à horizontal da foto. Acima de 5 graus, está ruim. Em pessoas sem queixa, os ombros ficam quase nivelados, perto de 1 grau. Cinco já sai dessa faixa. É esquerda e direita, não é o braço aberto. |
| 4 | Encolha os dois ombros, cabeça quieta. | Ombros elevados é os dois subindo juntos. Eu comparo a distância do nariz até os ombros com a largura dos ombros, na imagem, e vejo o quanto isso encolheu em relação à calibração. O nariz não sobe nesse gesto, então a razão cai. Não existe um grau publicado para ombro encolhido. Depois de testar o gesto na webcam, o corte ficou em 96 por cento da calibração: precisa encolher pelo menos 4 por cento para contar como ruim. |
| 5 | Aproxime o rosto da câmera, tronco ainda razoavelmente reto. | Proximidade é a largura dos ombros agora, dividida pela largura de quando eu calibrei. A partir de 1,20 vezes, está ruim. A norma de distância da tela fala em milímetros, e esta câmera não mede milímetro. O 1,20 é ajuste nosso, dos testes: perto o bastante para ver que eu saí da distância de referência, sem disparar se eu só me mexo na cadeira. |

Se o número não virar `ruim`, exagere um pouco mais a pose. Não invente que alertou se o cabeçalho continuar `Postura ok`.

## Cena 5 — O que foi gravado (40–60 s)

**Mostrar:** `q` ou **Parar câmera**. Na dashboard, **Davi → Hoje**. Passe o olhar por tempo monitorado, boa postura, as barras de tempo inadequado, pose válida e últimos alertas, na ordem da fala.

**Falar:**

Parei a câmera. O que ficou gravado é isto, no usuário Davi, em Hoje. A cada minuto o programa guarda um resumo: quantos segundos eu fui monitorado, quantos segundos cada anomalia ficou ruim, e se a pose foi encontrada. Não guarda imagem, nem a lista de pontos. O alerta que vocês acabaram de ver entra aqui, com o tipo e a duração. Quando a pose some, esse tempo entra no monitorado, mas não conta como postura boa nem como ruim. Por isso existe pose válida: é a qualidade da medição, não a minha postura. Isto é uma triagem de protótipo, não um laudo.

Não abra o arquivo do SQLite.

## Cena 6 — Histórico, sem alongar (20–30 s)

**Mostrar:** usuário **Mock → Semana**, depois **Meses**. Uma olhada na tendência e no score. Se quiser, um segundo em **Davi → Hoje** no fim, só para separar as duas pessoas.

**Falar:**

Este usuário, Mock, não é a câmera de agora. É um histórico gerado para a demonstração, para a gente ver a semana e os meses. Davi é a sessão que acabou de rodar. Os dois ficam no mesmo banco, separados por este seletor. O score, a sequência e os badges são um resumo para a pessoa querer sentar reto de novo. Não são o método de visão.

## Fecho (15 s)

**Falar, com a dashboard ou a janela já fechada:**

Em resumo: webcam, MediaPipe, um cálculo geométrico, e alerta só depois de dez segundos. A imagem não sai da memória. O que a apresentação precisava mostrar está na janela da câmera. Esta página só lê os números que aquela janela já mediu.

## O que deixar de fora

- Cadastro, renomear, excluir usuário.
- Liga/desliga de notificação do sistema (se tocar, diga só: “É um aviso sem som, opcional.”).
- Cada badge pelo nome.
- Código, testes, schema, FPS medido em planilha.
- Prometer centímetros, diagnóstico ou que o modelo foi treinado no projeto.

## Se algo falhar na tomada

| O que acontecer | O que dizer |
| --- | --- |
| Pose não encontrada | “A pose não foi encontrada. É luz ou enquadramento. Esse instante não conta como postura ruim.” |
| À frente / ombros / proximidade em “não calibrado” | “Falta calibrar com c. Lateral e assimetria continuam valendo.” |
| Número `ruim` sem alerta | “O número já está ruim. O alerta espera dez segundos contínuos.” |
| Alerta com dois nomes | Volte ao neutro em silêncio e repita uma pose só. |
| FPS baixo na hora | “Está em X quadros por segundo. A meta do plano é pelo menos 15, em média, em 640 por 480.” Troque o X pelo número da tela. |
