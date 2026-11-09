UNIVERSIDADE FEDERAL DE SANTA CATARINA

Prof. Dr. rer. nat. Christiane Gresse Von Wangenheim, PMP

## UNIVERSIDADE FEDERAL DE SANTA CATARINA DEPARTAMENTO DE INFORMÁTICA E ESTATÍSTICA PLANEJAMENTO E GESTÃO DE PROJETOS

## ErgoVision - Plataforma Corporativa de Monitoramento Postural via Visão Computacional

Entrega 2 - Plano de Projeto Completo

Alunos: Arthur da Fonseca Erpen, Davi Fernando Perazzoli e Gabriel Lucas de Bem

Herrera

Florianópolis - SC 07/10/26


| Termo de Abertura de Projeto |   |
| --- | --- |
| Título do Projeto | ErgoVision - Plataforma Corporativa de Monitoramento Postural via Visão |
|   | Computacional |
| Aluno(s) | Arthur da Fonseca Erpen, Davi Fernando Perazzoli e Gabriel Lucas de Bem Herrera |
| Data | 10/09/26 |
| Justificativa | A transição em larga escala para o trabalho remoto trouxe desafios |
|   | significativos relacionados à ergonomia no ambiente doméstico. Muitos |
|   | trabalhadores passaram a exercer suas atividades em estações |
|   | improvisadas, frequentemente sem mobiliário adequado ou orientação |
|   | ergonômica, contribuindo para o aumento de desconfortos e distúrbios |
|   | musculoesqueléticos. Estudos realizados durante e após a pandemia de |
|   | COVID-19 identificaram elevada prevalência de dores na região cervical, |
|   | lombar e nos ombros entre trabalhadores em regime de home office, |
|   | associadas a fatores como postura inadequada, tempo prolongado sentado |
|   | e inadequação do ambiente de trabalho doméstico (Moretti et al., 2020; |
|   | Oakman et al., 2020). Além da relevância prática para o mercado, este |
|   | projeto também se justifica academicamente por atender ao requisito |
|   | obrigatório de elaboração do Trabalho de Conclusão de Curso (TCC) dos |
|   | integrantes do grupo. Para enfrentar esse problema sem depender de |
|   | equipamentos especializados ou sensores corporais de alto custo, a Visão |
|   | Computacional apresenta-se como uma alternativa promissora. O avanço |
|   | de técnicas de estimativa de pose humana (human pose estimation) |
|   | permite identificar e acompanhar articulações do corpo utilizando apenas |
|   | câmeras convencionais. Nesse contexto, o framework MediaPipe, |
|   | desenvolvido por Lugaresi et al. (2019), demonstrou a viabilidade de |
|   | sistemas leves e em tempo real para rastreamento corporal em dispositivos |
|   | comuns. Trabalhos recentes na área de saúde digital e ergonomia |
|   | computacional indicam que a combinação de Visão Computacional e |
|   | Inteligência Artificial possibilita a criação de sistemas automatizados para |
|   | monitoramento postural e detecção precoce de riscos ergonômicos, |
|   | ampliando a acessibilidade e reduzindo custos de implementação (Mishra |
|   | et al., 2023). Dessa forma, a literatura fornece embasamento técnico para |
|   | o desenvolvimento de um software capaz de analisar a postura do usuário |
|   | durante a jornada de trabalho, emitir alertas preventivos e contribuir para |
|   | a redução de lesões relacionadas ao trabalho. |
| Objetivo(s) | Desenvolver e avaliar um protótipo de software de visão computacional em |
|   | Python capaz de identificar três anomalias posturais (inclinação do pescoço, |
|   | assimetria de ombros e proximidade da tela) com precisão de detecção, |
|   | utilizando webcams convencionais, devendo o projeto ser concluído, |
|   | documentado e aprovado em banca de Trabalho de Conclusão de Curso no |
|   | prazo de 8 meses. |


## Resultados esperados

- 1. Plano de Projeto documentando a arquitetura do sistema corporativo (incluindo módulos planejados de dashboard e gamificação).

- 2. Relatório de Execução documentando a realização das Sprints 1 e 2 (fundamentação teórica e testes iniciais do código).

- 3. Protótipo funcional do módulo de visão computacional implementado e executável.

- 4. Documentação final do TCC, incluindo a monografia revisada e os materiais necessários para a defesa.

## Premissas

- 1. Os usuários do sistema possuirão computadores com webcams integradas funcionais e iluminação ambiente adequada para a captura de imagens nítidas durante os testes

- 2. A biblioteca base de rastreamento corporal (MediaPipe) manterá sua licença de uso open-source e suporte gratuito durante todo o ciclo de desenvolvimento do TCC.

- 3. O modelo de rede neural pré-treinado oferecerá suporte nativo e documentação suficiente para evitar a necessidade de treinar um modelo próprio do zero.

## Restrições

- 1. Protótipo em Python.

- 2. Imagens somente em memória, sem gravação ou transmissão.

- 3. Desembolso adicional dos alunos de R\$ 0,00, com recursos existentes e ferramentas gratuitas.

- 4. Dashboard e gamificação apenas conceituais.

## Critérios Aceite de

- 1. Protótipo com as três anomalias e pelo menos 15 FPS nas condições da seção 6.

- 2. Metas de detecção e cálculo da seção 6 atendidas.

- 3. Sem gravação ou transmissão de imagens.

- 4. Documentação e defesa aprovadas segundo o requisito institucional.

- 5. Entregas documentais completas, conforme a seção 1.1.

## Estimativa do custo total (R\$)

R\$ 27.375,00 - valorização estimada; desembolso adicional R\$ 0,00

## Estimativa da duração total

Oito meses: 10/09/26 a 10/05/27

## Marcos

M1 (30/09/26): Plano de Projeto - marco inicial planejado.

M2 (30/11/26): Fundamentação, estado da arte, especificação conceitual, PoC e relatório das iterações.

M3 (15/12/26): Entrega e apresentação do TCC I.

M4 (28/02/27): Protótipo com três anomalias.

M5 (30/04/27): Avaliação e documentação final.

M6 (10/05/27): Entrega e defesa do TCC II.

Marcos de planejamento, não constituem comprovação de execução ou aprovação.

| Patrocinador | Gustavo da Costa |
| --- | --- |
| Gerente de projeto | Gabriel Herrera |
| Membros de banca | Ferdinaldo Raiz, Hirecles Santos, Rondonia Costa |
| Orientador | Reinaldo Pereire |
| Desenvolvedor | Arthur Erpen |
| Pesquisador | Davi Perazzoli |
| Quality Assurance | Professor da disciplina / banca |

## Partes interessadas e responsabilidad es


## Plano de Projeto

Projeto: ErgoVision - Plataforma Corporativa de Monitoramento Postural via Visão Computacional

Alunos: Arthur da Fonseca Erpen, Davi Fernando Perazzoli e Gabriel Lucas de Bem Herrera

Data da versão: 07/10/26

## Entrega 2 - Plano de Projeto Completo

## Sumário

Abreviações e siglas ................................ 5 1 Escopo ................................ 5 1.1 Declaração do escopo ................................ 5 1.2 Estrutura Analítica do Projeto (EAP) ou Product Backlog ................................ 6 2 Cronograma ................................ 10 2.1 Roadmap ................................ 10 2.2 Definição e sequenciamento das atividades (iterações 1 e 2) ............ 10 2.3 Diagrama de Gantt ................................ 12 3 Recursos Humanos ................................ 13 3.1 Estrutura organizacional do projeto ................................ 13 3.2 Detalhamento do organograma ................................ 13 3.3 Informações organizacionais dos recursos ................................ 14 3.4 Necessidades de treinamento ................................ 14 4 Orçamento ................................ 14 4.1 Estimativa de custos ................................ 14 4.2 Baseline de custo ................................ 15 4.3 Orçamento ................................ 15 5 Riscos ................................ 15 6 Qualidade ................................ 16 7 Comunicação ................................ 18 8 Aquisição ................................ 18 9 Stakeholders ................................ 19

Referências ................................ 20


## Abreviações e siglas

ABNT - Associação Brasileira de Normas Técnicas

EAP - Estrutura Analítica do Projeto

FPS - Quadros por segundo

LGPD - Lei Geral de Proteção de Dados

PoC - Prova de Conceito

QA - Garantia da qualidade

TCC - Trabalho de Conclusão de Curso

UFSC - Universidade Federal de Santa Catarina

## 1 Escopo

## 1.1 Declaração do escopo

Desenvolver e avaliar um protótipo de visão computacional em Python para identificar inclinação inadequada do pescoço, assimetria dos ombros e proximidade excessiva da tela, com webcams convencionais e processamento local de pelo menos 15 FPS. O projeto inclui documentação e defesa do TCC, com duração prevista de oito meses e avaliação conforme os critérios deste plano.

Protótipo local que utiliza MediaPipe e OpenCV para identificar pontos corporais e avaliar inclinação do pescoço, alinhamento dos ombros e indicador de proximidade da tela. A proximidade será comparada a uma posição de referência calibrada, sem prometer distância absoluta em centímetros. Alertas serão emitidos quando uma condição inadequada persistir por 10 segundos. A arquitetura, o dashboard e a gamificação terão especificação conceitual, os dois últimos não serão implementados.

## Objetivos do projeto

## Descrição do escopo do produto

## Critérios de aceitação

| Entrega | Critérios |
| --- | --- |
| Plano de Projeto | PDF com campos do template completos e consistentes, revisão interna e avaliação pelo |
|   | professor. |
| Relatório | de Planejamento, kanban, retrospectivas, acompanhamento e resultados das duas primeiras |
| Execução | iterações, conforme seu template. Entrega posterior. |
| Protótipo | Executável em Python, três anomalias e alertas funcionais, metas da seção 6 atendidas, |
|   | nenhuma gravação ou transmissão de imagens. |
| Especificação | Componentes de visão, dashboard e gamificação e suas relações descritos, distinguindo os |
| conceitual | módulos não implementados. |
| TCC | Monografia conforme diretrizes institucionais, entrega e defesa com aprovação segundo a |
|   | nota mínima institucional. |

## Entregas do projeto

- 1. Plano de Projeto completo e especificação conceitual do produto.

- 2. Relatório de Execução das duas primeiras iterações: fundamentação, estado da arte e testes iniciais da PoC.


- 3. Protótipo funcional com três anomalias posturais.

- 4. Monografia revisada e materiais de defesa do TCC.

## Limites do projeto

Sem diagnósticos ou prescrições, desenvolvimento de hardware, dispositivos vestíveis, treinamento de modelo do zero, armazenamento de vídeo em nuvem ou implementação de dashboard e gamificação.

- 1. Protótipo em Python.

- 2. Imagens somente em memória, sem gravação ou transmissão.

- 3. Desembolso adicional dos alunos de R\$ 0,00, com recursos existentes e ferramentas gratuitas.

- 4. Dashboard e gamificação apenas conceituais.

- 1. Disponibilidade dos computadores pessoais e webcams existentes, com iluminação adequada.

- 2. Bibliotecas e modelos pré-treinados gratuitos compatíveis com Python.

- 3. Disponibilidade de 18 horas semanais por integrante, conforme a seção 3.3.

## Restrições

## Premissas

## 1.2 Estrutura Analítica do Projeto (EAP) ou Product Backlog

| Prioridade | Descrição | Estimativa |
| --- | --- | --- |
|   | 1. Fundamentação, planejamento e gestão |   |
| Alta (3) | 1.1 - Termo de abertura e Plano de Projeto | 5 pontos |
| Alta (3) | 1.2 - Fundamentação teórica | 8 pontos |
| Média (2) | 1.3 - Estado da arte | 5 pontos |
| Alta (3) | 1.4 - Documentação e apresentação do TCC I | 5 pontos |
| Alta (3) | 1.5 - Relatório das iterações 1 e 2 | 5 pontos |
| Alta (3) | 1.6 - Gerenciamento e acompanhamento | 8 pontos |
|   | 2. Motor de visão computacional e especificação conceitual |   |
| Alta (3) | 2.1 - Pipeline de captura e pose | 5 pontos |
| Alta (3) | 2.2 - PoC de inclinação do pescoço | 8 pontos |
| Média (2) | 2.3 - Arquitetura e módulos conceituais | 5 pontos |
| Alta (3) | 2.4 - Avaliação preliminar e ajustes da PoC | 5 pontos |
| Alta (3) | 2.5 - Protótipo completo com três anomalias | 13 pontos |
|   | 3. Validação, monografia e defesa |   |
| Alta (3) | 3.1 - Avaliação do protótipo | 8 pontos |
| Alta (3) | 3.2 - Monografia final | 13 pontos |
| Média (2) | 3.3 - Revisão acadêmica e documental | 3 pontos |


| Prioridade | Descrição | Estimativa |
| --- | --- | --- |
| Alta (3) | 3.4 - Entrega e defesa do TCC II | 5 pontos |

Pontos indicam tamanho e complexidade relativos, sem conversão fixa para horas. Horas do dicionário são estimativas de esforço, incluindo preparação, apoio e revisão. Estimativas, metas e datas desta versão são planejamento, não resultados executados.

## Dicionário da EAP

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Definir e integrar planos, revisar e preparar a entrega. |
|   | Entrega: Plano cumulativo revisado. |
| 1.1 - Termo de abertura e | Responsável: Gabriel. Marco: M1. |
| Plano de Projeto | Período: 10/09/26 a 07/10/26. |
|   | Esforço: Arthur 10 h, Davi 10 h, Gabriel 25 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Selecionar, analisar, redigir e consolidar referências. |
|   | Entrega: Fundamentação. |
| 1.2 - | Responsável: Davi. Marco: M2. Fundamentação |
| teórica | Período: 08/10/26 a 30/11/26. |
|   | Esforço: Arthur 15 h, Davi 72 h, Gabriel 8 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Identificar soluções, comparar e redigir o estado da arte. |
|   | Entrega: Comparação de soluções. |
|   | Responsável: Davi. Marco: M2. |
| 1.3 - Estado da arte | Período: 02/11/26 a 30/11/26. |
|   | Esforço: Arthur 10 h, Davi 40 h, Gabriel 5 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Consolidar e revisar texto e preparar a apresentação. |
|   | Entrega: TCC I e apresentação. |
| 1.4 - Documentação e | Responsável: Davi. Marco: M3. |
| apresentação do TCC I | Período: 01/12/26 a 15/12/26. |
|   | Esforço: Arthur 10 h, Davi 35 h, Gabriel 20 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |


| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Planejar registros, documentar e revisar as iterações. |
|   | Entrega: Relatório de Execução. |
| 1.5 - Relatório das iterações | Responsável: Gabriel. Marco: M2. |
| 1 e 2 | Período: 08/10/26 a 30/11/26. |
|   | Esforço: Arthur 10 h, Davi 4 h, Gabriel 30 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Acompanhar atividades, custos, riscos, qualidade e decisões. |
|   | Entrega: Registros de gestão. |
| 1.6 - Gerenciamento e | Responsável: Gabriel. Marco: M1-M6. |
| acompanhamento | Período: 10/09/26 a 10/05/27. |
|   | Esforço: Arthur 20 h, Davi 20 h, Gabriel 100 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Configurar ambiente, integrar captura e pose e verificar |
|   | funcionamento. |
|   | Entrega: Pipeline executável. |
| 2.1 - Pipeline de captura e | Responsável: Arthur. Marco: M2. |
| pose | Período: 08/10/26 a 31/10/26. |
|   | Esforço: Arthur 40 h, Davi 2 h, Gabriel 10 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Implementar cálculo, detecção e alertas iniciais. |
|   | Entrega: PoC inicial. |
| 2.2 - PoC de inclinação do | Responsável: Arthur. Marco: M2. |
| pescoço | Período: 02/11/26 a 30/11/26. |
|   | Esforço: Arthur 30 h, Davi 2 h, Gabriel 6 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Descrever arquitetura, dashboard e gamificação sem |
|   | implementá-los. |
|   | Entrega: Especificação conceitual. |
| 2.3 - Arquitetura e módulos | Responsável: Arthur. Marco: M2. |
| conceituais | Período: 02/11/26 a 30/11/26. |
|   | Esforço: Arthur 15 h, Davi 3 h, Gabriel 6 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |


| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Testar ao vivo, registrar medidas e verificar correções. |
|   | Entrega: PoC avaliada. |
| 2.4 - Avaliação preliminar e | Responsável: Gabriel. Marco: M2. |
| ajustes da PoC | Período: 16/11/26 a 30/11/26. |
|   | Esforço: Arthur 15 h, Davi 3 h, Gabriel 22 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Completar anomalias, alertas e desempenho. |
|   | Entrega: Protótipo integrado. |
| 2.5 - Protótipo completo | Responsável: Arthur. Marco: M4. |
| com três anomalias | Período: 01/12/26 a 28/02/27. |
|   | Esforço: Arthur 190 h, Davi 10 h, Gabriel 35 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Executar casos e analisar medidas. |
|   | Entrega: Resultados de avaliação. |
|   | Responsável: Gabriel. Marco: M5. |
| 3.1 - Avaliação do protótipo | Período: 01/03/27 a 30/04/27. |
|   | Esforço: Arthur 70 h, Davi 69 h, Gabriel 88 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Redigir metodologia, resultados, discussão e conclusão. |
|   | Entrega: Monografia completa. |
|   | Responsável: Davi. Marco: M5. |
| 3.2 - Monografia final | Período: 16/12/26 a 30/04/27. |
|   | Esforço: Arthur 20 h, Davi 175 h, Gabriel 35 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Revisar citações, conteúdo, formatação e referências. |
|   | Entrega: Monografia revisada. |
| 3.3 - Revisão acadêmica e | Responsável: Davi. Marco: M5. |
| documental | Período: 01/04/27 a 30/04/27. |
|   | Esforço: Arthur 10 h, Davi 25 h, Gabriel 45 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |


| Pacote | Definição |
| --- | --- |
|   | Escopo e atividades: Concluir materiais, entregar e realizar a defesa. |
|   | Entrega: TCC entregue e defendido. |
| 3.4 - Entrega e defesa do | Responsável: Gabriel. Marco: M6. |
| TCC II | Período: 01/05/27 a 10/05/27. |
|   | Esforço: Arthur 15 h, Davi 15 h, Gabriel 20 h. |
|   | Recursos: computadores pessoais, webcam nos testes, bibliotecas gratuitas e editor |
|   | de texto. |

## 2 Cronograma

## 2.1 Roadmap

## ROADMAP DE ENTREGAS

Etapa 2

Jan-Fev/2027

Nov-Dez/2026

Etapa 1

Etapa 3

Etapa 4

Set-Out/2026

Mar-Mai/2027

Protótipo completo

PoC e documentação do TCC!

Avaliação e defesa

Planejamento e

fundamentação

M1: 30/09/2026 Plano de Projeto - marco

M2: 30/11/2026

MA: 28/02/2027

M5: 30/04/2027

Fundamentação,

“Avaliação final.

e documentação

Protótipo

estado da arte,

com três.

anomalias.

especificação conceitual, PoC e

inicial planejado.

relatório das iterações.

Início da fundamentação e do

M6: 10/05/2027

ne.

M3: 15/12/2026

Entrega e defesa do TCC Il.

Entrega do TCC |.

*Figura 1 - Roadmap do ErgoVision. Fonte: elaboração própria.*

## 2.2 Definição e sequenciamento das atividades da primeira e segunda iterações

Iteração 1: 08/10/26 a 31/10/26 - Fundamentação inicial e pipeline. Iteração 2: 02/11/26 a 30/11/26 - estado da arte, consolidação da fundamentação, PoC, especificação conceitual e avaliação preliminar. Calendário estimado: segunda a sábado, domingos sem trabalho. Indisponibilidades serão tratadas no acompanhamento. Duração corresponde ao calendário de trabalho, não a pontos.

| ID | Atividade | Predecessoras | Duração |
| --- | --- | --- | --- |
| 1.2.1 | Selecionar referências (Davi) | - | 4 dias |
| 1.2.2 | Analisar referências (Davi) | 1.2.1 | 10 dias |
| 1.2.3 | Redigir fundamentação inicial (Davi) | 1.2.2 | 4 dias |
| 2.1.1 | Configurar ambiente Python (Arthur) | - | 4 dias |
| 2.1.2 | Integrar captura e pose (Arthur) | 2.1.1 | 9 dias |


| ID | Atividade | Predecessoras | Duração |
| --- | --- | --- | --- |
| 2.1.3 | Verificar pipeline (Gabriel) | 2.1.2 | 3 dias |
| 1.5.1 | Documentar a iteração 1 (Gabriel) | 1.2.3, 2.1.3 | 3 dias |
| 1.3.1 | Comparar soluções relacionadas (Davi) | 1.2.2 | 7 dias |
| 1.3.2 | Redigir estado da arte (Davi) | 1.3.1 | 8 dias |
| 1.2.4 | Consolidar fundamentação (Davi) | 1.3.2 | 9 dias |
| 2.2.1 | Implementar PoC de pescoço (Arthur) | 1.2.3, 2.1.3 | 11 dias |
| 2.3.1 | Especificar arquitetura conceitual (Arthur) | 1.3.1, 2.2.1 | 5 dias |
| 2.4.1 | Avaliar a PoC (Gabriel) | 2.2.1 | 6 dias |
| 2.4.2 | Corrigir e verificar a PoC (Arthur) | 2.4.1, 2.3.1 | 3 dias |
| 1.5.2 | Consolidar relatório de execução (Gabriel) | 1.5.1, 1.3.2, 2.3.1, 2.4.2 | 3 dias |
| 1.5.3 | Revisar entregas da iteração 2 (Gabriel) | 1.5.2, 1.2.4 | 1 dias |
| 1.6.1 | Planejar e acompanhar a iteração 1 (Gabriel) | - | 21 dias, esforço parcial |
| 1.6.2 | Planejar e acompanhar a iteração 2 (Gabriel) | 1.6.1 | 25 dias, esforço parcial |

- 1.6.1 e 1.6.2 ocorrem em paralelo ao trabalho técnico, com esforço distribuído. As tarefas principais do mesmo responsável foram sequenciadas. Apoio, revisões e acompanhamento serão distribuídos dentro das 3 horas diárias por integrante.

Rede de precedências das duas primeiras iterações

*Figura 2 - Rede de precedências. IDs correspondem à tabela. O acompanhamento ocupa cada iteração em paralelo, 1.6.1 precede 1.6.2.*


## 2.3 Diagrama de Gantt

*Figura 3 - Gantt das duas primeiras iterações. Domingos não entram nas durações. O acompanhamento 1.6.1 e 1.6.2 ocupa as respectivas iterações com esforço parcial.*

| ID | Início | Término |
| --- | --- | --- |
| 1.2.1 | 08/10/26 | 12/10/26 |
| 1.2.2 | 13/10/26 | 23/10/26 |
| 1.2.3 | 24/10/26 | 28/10/26 |
| 2.1.1 | 08/10/26 | 12/10/26 |
| 2.1.2 | 13/10/26 | 22/10/26 |
| 2.1.3 | 23/10/26 | 26/10/26 |
| 1.5.1 | 29/10/26 | 31/10/26 |
| 1.3.1 | 02/11/26 | 09/11/26 |
| 1.3.2 | 10/11/26 | 18/11/26 |
| 1.2.4 | 19/11/26 | 28/11/26 |
| 2.2.1 | 02/11/26 | 13/11/26 |


| ID | Início | Término |
| --- | --- | --- |
| 2.3.1 | 14/11/26 | 19/11/26 |
| 2.4.1 | 16/11/26 | 21/11/26 |
| 2.4.2 | 23/11/26 | 25/11/26 |
| 1.5.2 | 26/11/26 | 28/11/26 |
| 1.5.3 | 30/11/26 | 30/11/26 |
| 1.6.1 | 08/10/26 | 31/10/26 |
| 1.6.2 | 02/11/26 | 30/11/26 |

## 3 Recursos Humanos

## 3.1 Estrutura organizacional do projeto

*Professor da disciplina e banca: avaliação independente.*

Figura 4 - Organização do projeto. Gabriel coordena, Reinaldo orienta. Professor da disciplina e banca realizam avaliação independente, fora da equipe executora.

## 3.2 Detalhamento do organograma

| Papel Responsabilidades |   | Autoridades | Competências |   |
| --- | --- | --- | --- | --- |
| Validar | objetivos e entregas; | Aceite a perspectiva do projeto; | Conhecimento | das |
| Patrocinador acompanhar marcos. |   | deliberar mudanças dentro de sua | necessidades do produto. |   |
|   |   | atribuição. |   |   |
| Orientador Orientar pesquisa, método e texto. |   | Validar decisões metodológicas e | Pesquisa | e orientação |
|   |   | orientar revisões. | acadêmica. |   |
| Gerente / Coordenar iterações, prazos, riscos e |   | Aprovar integração interna e | Gestão e testes. |   |
| Controle controle de qualidade. |   | encaminhar mudanças. |   |   |
| Implementar visão computacional e Desenvolvedor |   | Definir solução técnica dentro das | Python, visão e engenharia |   |
| alertas. |   | restrições. | de software. |   |


| Papel | Responsabilidades | Autoridades | Competências |   |
| --- | --- | --- | --- | --- |
| Pesquisador | Fundamentação, estado da arte e | Propor referências e método, | Pesquisa, | ergonomia e |
|   | redação. | sujeitos à orientação. | redação. |   |

## 3.3 Informações organizacionais dos recursos

| Integrante / papel | Seg | Ter | Qua | Qui | Sex | Sáb | Dom |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Arthur / Desenvolvedor | 3 | 3 | 3 | 3 | 3 | 3 | 0 |
| Davi / Pesquisador | 3 | 3 | 3 | 3 | 3 | 3 | 0 |
| Gabriel / Gerente e testes | 3 | 3 | 3 | 3 | 3 | 3 | 0 |

Valores em horas diárias: 18 horas semanais por integrante. A capacitação integra o esforço dos pacotes correspondentes.

## 3.4 Necessidades de treinamento

Arthur: aprofundamento em estimativa de pose, OpenCV e cálculos geométricos para pipeline e protótipo. Gabriel: instrumentos de medição, revisão e testes para avaliação. Davi: pesquisa bibliográfica e diretrizes da UFSC. A equipe estudará as restrições de privacidade. O aprofundamento será ajustado às lacunas identificadas na preparação, com materiais gratuitos e dentro das horas dos pacotes, sem curso pago.

## 4 Orçamento

## 4.1 Estimativa de custos

Estimativa de esforço por pacotes (bottom-up), com valorização uniforme de R\$ 18,75/h, derivada da hipótese anterior de R\$ 3.000 por 160 horas. Não representa salário pago. Arthur: 480 h; Davi: 485 h; Gabriel: 455 h. Total: 1.420 h, mais 40 h de contingência técnica. Esforço não equivale à disponibilidade total. A distribuição da baseline respeita os períodos dos pacotes e o limite de 3 h diárias por integrante, incluindo a contingência.

| Item | Quantidade | Custo unitário | Custo total |
| --- | --- | --- | --- |
| Pessoal - Arthur | 480 h | R$ 18,75/h | R$ 9.000,00 |
| Pessoal - Davi | 485 h | R$ 18,75/h | R$ 9.093,75 |
| Pessoal - Gabriel | 455 h | R$ 18,75/h | R$ 8.531,25 |
| Equipamentos existentes | 3 computadores, 3 | Sem aquisição | R$ 0,00 |
|   | webcams | adicional |   |
| Custeio - ferramentas gratuitas | Bibliotecas | e Sem licença paga | R$ 0,00 |
|   | ferramentas |   |   |
| Outros custos - revisão interna | Incluída no esforço | Sem contratação | R$ 0,00 |
| Contingência - risco #1 | 24 h | R$ 18,75/h | R$ 450,00 |
| Contingência - risco #3 | 16 h | R$ 18,75/h | R$ 300,00 |


| Item | Quantidade | Custo unitário | Custo total |
| --- | --- | --- | --- |
| TOTAL | 1.460 h valorizadas |   | R$ 27.375,00 |

## 4.2 Baseline de custo

|   | M1 | M2 | M3 | M4 |
| --- | --- | --- | --- | --- |
| Item | 10/09/26 a | 10/10/26 a | 10/11/26 a | 10/12/26 a |
|   | 09/10/26 | 09/11/26 | 09/12/26 | 09/01/27 |
| Arthur | R$ 300,00 | R$ 1.462,50 | R$ 1.462,50 | R$ 1.518,75 |
| Davi | R$ 187,50 | R$ 1.350,00 | R$ 1.406,25 | R$ 656,25 |
| Gabriel | R$ 468,75 | R$ 843,75 | R$ 1.050,00 | R$ 1.462,50 |
| Contingência | R$ 0,00 | R$ 0,00 | R$ 0,00 | R$ 0,00 |
| TOTAL | R$ 956,25 | R$ 3.656,25 | R$ 3.918,75 | R$ 3.637,50 |

| M5 | M6 | M7 | M8 | TOTAL |
| --- | --- | --- | --- | --- |
| Item 10/01/27 a | 10/02/27 a | 10/03/27 a | 10/04/27 a |   |
| 09/02/27 | 09/03/27 | 09/04/27 | 10/05/27 | 8 meses |
| Arthur R$ 1.462,50 | R$ 881,25 | R$ 1.237,50 | R$ 675,00 | R$ 9.000,00 |
| Davi R$ 1.462,50 | R$ 1.350,00 | R$ 1.518,75 | R$ 1.162,50 | R$ 9.093,75 |
| Gabriel R$ 1.181,25 | R$ 712,50 | R$ 1.518,75 | R$ 1.293,75 | R$ 8.531,25 |
| Contingência R$ 0,00 | R$ 468,75 | R$ 281,25 | R$ 0,00 | R$ 750,00 |
| TOTAL R$ 4.106,25 | R$ 3.412,50 | R$ 4.556,25 | R$ 3.131,25 | R$ 27.375,00 |

M1-M4: setembro de 2026 a janeiro de 2027, M5-M8: janeiro a maio de 2027. Encerramento em 10/05/27. Baseline total: R\$ 27.375,00, com R\$ 750,00 de contingência. A contingência corresponde a esforço de correção, não verba para compras.

## 4.3 Orçamento

Trabalho: R\$ 26.625,00. Contingência: R\$ 750,00. Baseline: R\$ 27.375,00. Reserva gerencial: R\$ 0,00. Orçamento total estimado: R\$ 27.375,00. Desembolso adicional: R\$ 0,00. O uso dos equipamentos existentes não foi monetizado. Não há compra, assinatura paga ou contratação externa. Mudanças com desembolso exigem revisão da restrição, do orçamento e do plano.

## 5 Riscos

Análise qualitativa. Probabilidade baixa: pouco provável; média: possibilidade plausível; alta: provável nas condições previstas. Impacto baixo: correção local sem afetar marco ou aceite; médio: retrabalho relevante sem comprometer marco; alto: ameaça a marco ou aceite. As classificações são julgamentos de planejamento.


| Probabilidade / impacto | Baixo | Médio | Alto |
| --- | --- | --- | --- |
| Baixa | Baixo | Baixo | Médio |
| Média | Baixo | Médio | Alto |
| Alta | Médio | Alto | Alto |

| Risco | Prob. | Impacto Exposição | Estratégia | Prevenção | Contingência |
| --- | --- | --- | --- | --- | --- |
| #1 Se o equipamento |   |   |   |   | Gatilho: FPS abaixo da meta. |
| não sustentar o |   |   |   | Arthur: medir cedo e | Ajustar e repetir testes |
| processamento, | Média Alto | Alto | Mitigar | ajustar resolução | e preservando detecção. |
| poderá descumprir |   |   |   | processamento. | Reserva: 24 h. |
| 15 FPS. |   |   |   |   |   |
| #2 Se a iluminação |   |   |   |   | Gatilho: perda dos pontos |
| prejudicar os pontos |   |   |   | Arthur: testar iluminação | necessários. Orientar ajuste, |
| corporais, a detecção | Alta Médio | Alto | Mitigar | e posicionamento | indicar captura inválida e |
| poderá apresentar |   |   |   | previstos. | repetir testes. |
| erros. |   |   |   |   |   |
| #3 Se dependências |   |   |   |   | Gatilho: falha de instalação ou |
| se | tornarem |   |   | Arthur: fixar versões e | execução após mudança. |
| incompatíveis, | Baixa Alto | Médio | Mitigar | preservar | ambiente Restaurar versões validadas. |
| poderá | haver |   |   | validado. | Reserva: 16 h. |
| retrabalho e atraso. |   |   |   |   |   |

Gabriel revisará os riscos quinzenalmente. Reservas vinculadas aos riscos #1 e #3. Mudanças que comprometam marco ou aceite serão discutidas com orientador e patrocinador antes de alterar o plano.

## 6 Qualidade

## Normas, políticas e diretrizes

Template e instruções da disciplina, diretrizes da BU/UFSC para documentos acadêmicos, PEP 8 para Python. Privacidade: aplicar a restrição de não gravar nem transmitir imagens e considerar a LGPD no planejamento. A ausência de gravação não comprova, isoladamente, conformidade legal completa.

## Abordagem de garantia de qualidade

A garantia de qualidade será planejada com avaliação independente pelo professor da disciplina nas entregas do plano e pela banca nos marcos acadêmicos. Avaliarão os procedimentos e registros frente ao template e às diretrizes. Gabriel organizará evidências e acompanhará correções, sem auditar o próprio trabalho. Revisões internas e testes integram o controle de qualidade.

## Requisitos de qualidade

Metas planejadas nesta versão: pelo menos 15 FPS, acerto mínimo de 90% por anomalia, erro angular médio de até 5° em referências de cálculo, alertas após persistência de 10 s, nenhuma gravação ou transmissão de imagens. Metas de detecção e erro são escolhas de planejamento do projeto, não exigências numéricas do professor nem resultados obtidos.


## Abordagem de controle de qualidade

Gabriel coordenará testes com apoio de Arthur. A PoC será avaliada ao fim da iteração 2 para pescoço, o protótipo completo será avaliado entre março e abril para as três anomalias. Testes ao vivo sem gravação e testes de cálculo com coordenadas conhecidas produzirão apenas medidas e classificações. Davi revisará documentos antes das entregas. Computador, sistema, versões, posicionamento e iluminação serão registrados no relatório para repetição.

| 1 Objetivo de controle | Definição |
| --- | --- |
| Analisar | Protótipo e documentação |
| Com o propósito de | Verificar critérios de aceitação |
| Com respeito a | Desempenho, detecção, cálculo, alertas, privacidade e documentação |
| Sob o ponto de vista | Usuário, patrocinador e avaliação acadêmica |
| No contexto | Computadores pessoais, webcam e processamento local |

| Questões de análise | Meta |
| --- | --- |
| O processamento atende ao requisito? | Média >= 15 FPS por janela de 60 s durante 10 min, captura 640 × |
|   | 480 no computador pessoal utilizado. |
| Cada anomalia é identificada corretamente? | >= 90% de acerto em 30 casos ao vivo por anomalia: 15 adequados |
|   | e 15 inadequados, com referência independente. |
| O cálculo angular está correto? | Erro absoluto médio <= 5° em 10 conjuntos de coordenadas de |
|   | referência. |
| Os alertas respeitam a persistência? | Alertar após 10 s de condição inadequada persistente, não alertar |
|   | por eventos mais curtos nos casos de teste. |
| A restrição de imagens é respeitada? | Zero arquivos de imagem/vídeo gravados e zero transmissões de |
|   | imagens pela aplicação. |
| A documentação atende ao modelo? | Todos os campos aplicáveis completos, referências consistentes e |
|   | ausência de contradições. |

| Métrica | Coleta |
| --- | --- |
| FPS | Contar quadros processados e dividir pelo tempo de cada janela. Não medir |
|   | somente exibição ou inferência isolada. |
| Acerto por anomalia | Acertos / casos × 100, roteiro e classificação de referência por outro integrante. |
|   | Registrar falsos positivos e negativos. |
| Erro angular médio | Comparar a função com ângulos conhecidos das coordenadas e calcular a média |
|   | dos erros absolutos. Não confundir com validação clínica. |
| Persistência e alerta | Registrar início da condição e momento do alerta em casos ao vivo, com a mesma |
|   | regra configurada no protótipo. |
| Gravação e transmissão | Revisar código, arquivos e conexões nos testes, sem salvar imagens. |


| Métrica | Coleta |
| --- | --- |
| Completude documental | Aplicar checklist do template e revisão cruzada, corrigir itens não conformes antes |
|   | da entrega. |

## 7 Comunicação

| O que | Para quem | Emissor | Forma | Quando | Restrições | / |
| --- | --- | --- | --- | --- | --- | --- |
|   |   |   |   |   | premissas |   |
| Progresso e decisões | Equipe | Gabriel | Reunião remota e | Semanal | Registrar decisões e |   |
|   |   |   | mensagens |   | responsáveis. |   |
|   |   | Equipe | / Reunião e texto para |   | Enviar texto com 3 |   |
| Status e metodologia | Orientador | Gabriel | revisão | Quinzenal | dias | de |
|   |   |   |   |   | antecedência. |   |
|   |   |   | Reunião e resumo | Nos marcos e | Registrar decisões, |   |
| Marcos e mudanças | Patrocinador | Gabriel | escrito | quando | controlar escopo. |   |
|   |   |   |   | necessário |   |   |
| Entrega 2 - plano | Professor da | Gabriel | Moodle, | PDF 08/10/26, 08:00 | Conferir | PDF e |
| completo | disciplina |   | cumulativo |   | concluir envio. |   |
|   | Orientador e |   | Documentação | e | Observar |   |
| TCC I e II | banca | Equipe | apresentação | M3 e M6 | procedimentos |   |
|   |   |   |   |   | institucionais. |   |

## 8 Aquisição

Sem compra de hardware, assinatura paga ou contratação externa. Recursos existentes serão utilizados, dependências gratuitas obtidas de fontes oficiais. A revisão acadêmica será interna. A adoção de software não envolve contrato financeiro.

| Campo | Planejamento |
| --- | --- |
| Item | MediaPipe |
| Tipo de contrato | Licenciamento open-source: Apache License 2.0, preservar avisos aplicáveis |
| Documentos de aquisição | Repositório oficial google-ai-edge/mediapipe, LICENSE e documentação. |
|   | Eliminatórios: gratuidade e compatibilidade com Python e o ambiente. |
| Critérios e peso | Classificatórios: documentação 40%, compatibilidade demonstrada em teste 40%, |
|   | manutenção 20%. |
| Requisitos e restrições | Sem desembolso, uso local, respeitar avisos e registrar versão. |
| Gerenciamento | do Arthur acompanha fonte oficial, atualização somente após testes, preservando |
| fornecedor | ambiente validado. |
| Papéis e responsabilidades | Arthur: seleção e validação técnica. Gabriel: aderência a orçamento e restrições. |


| Campo | Planejamento |
| --- | --- |
| Item | OpenCV |
| Tipo de contrato | Licenciamento open-source: Apache License 2.0 para versões 4.5.0 ou superiores |
| Documentos de aquisição | Página oficial de licenciamento e documentação da versão selecionada. |
|   | Eliminatórios: gratuidade e compatibilidade com Python e o ambiente. |
| Critérios e peso | Classificatórios: documentação 40%, compatibilidade demonstrada em teste 40%, |
|   | manutenção 20%. |
| Requisitos e restrições | Sem desembolso, uso local, respeitar avisos e registrar versão. |
| Gerenciamento | do Arthur acompanha fonte oficial, atualização somente após testes, preservando |
| fornecedor | ambiente validado. |
| Papéis e responsabilidades | Arthur: seleção e validação técnica. Gabriel: aderência a orçamento e restrições. |

## 9 Stakeholders

| Stakeholder | Responsabilidade |   |   | Poder | Interesse | Estratégia |
| --- | --- | --- | --- | --- | --- | --- |
| Gustavo da Costa - | Validar | objetivos | e | Alto | Alto | Informar marcos e solicitar decisões |
| patrocinador | entregas. |   |   |   |   | sobre mudanças. |
| Reinaldo Pereire - | Orientar método e texto. |   |   | Alto | Alto | Consultar quinzenalmente e antes de |
| orientador |   |   |   |   |   | entregas. |
| Professor da disciplina | Avaliar |   | planos, |   |   | Disponibilizar documentação completa |
| e banca | procedimentos, trabalho e |   |   | Alto Médio |   | e apresentação preparada. |
|   | defesa. |   |   |   |   |   |
|   | Planejar, |   | desenvolver, |   |   | Acompanhamento semanal e decisões |
| Arthur, Davi e Gabriel | pesquisar, | testar |   | e Alto | Alto | registradas. |
|   | documentar. |   |   |   |   |   |

## Referências

GOOGLE

https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE. Acesso em: 7 out. 2026.

HAUCK, J. C. R.; GRESSE VON WANGENHEIM, C. Modelo de Plano de Projeto v2026-1. UFSC, 2026.

HAUCK, J. C. R.; GRESSE VON WANGENHEIM, C. Planejamento de escopo; Planejamento de cronograma; Planejamento de riscos; Planejamento de recursos e custo; Planejamento da qualidade, comunicações e aquisições; Execução; Monitoramento e controle. Materiais da disciplina, versões fornecidas.

LUGARESI, C. et al. MediaPipe: A Framework for Building Perception Pipelines. arXiv:1906.08172, 2019. Disponível em: https://arxiv.org/abs/1906.08172. Acesso em: 7 out. 2026.

MORETTI, A. et al. Characterization of Home Working Population during COVID-19 Emergency: A Cross-Sectional Analysis. International Journal of Environmental Research and Public Health, v. 17, n. 17, art. 6284, 2020. DOI: 10.3390/ijerph17176284.

AI

EDGE.

MediaPipe:

LICENSE.

Disponível

em:


OAKMAN, J. et al. A rapid review of mental and physical health effects of working at home: how do we optimise health? BMC Public Health, v. 20, n. 1, art. 1825, 2020. DOI:

10.1186/s12889-020-09875-z.

OPENCV. License. Disponível em: https://opencv.org/license/. Acesso em: 7 out. 2026.

UNIVERSIDADE FEDERAL DE SANTA CATARINA. Biblioteca Universitária. Normalização de trabalhos acadêmicos. Disponível em: https://portal.bu.ufsc.br/normalizacao/. Acesso em: 7 out.

2026.

UNIVERSIDADE FEDERAL DE SANTA CATARINA. Descrição do Trabalho: Planejamento de

Projeto. Moodle da disciplina INE5427-06208 (20262), 2026.

VAN ROSSUM, G.; WARSAW, B.; COGHLAN, A. PEP 8 – Style Guide for Python Code. Python Software Foundation, 2001. Disponível em: https://peps.python.org/pep-0008/. Acesso em: 7 out.

2026.
