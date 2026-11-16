# Apresentação e dados de demo

## Dois perfis

| Usuário | Como enche o banco | O que destacar na fala |
| --- | --- | --- |
| `mock` | Script de seed com vários meses (`source = mock`) | Semana e Meses com curva, streak e badges |
| `davi` | Um dia real de monitoramento (`source = live`) | Aba Hoje com dados “de verdade” |

Os dados não se misturam: o seletor da dashboard filtra por `user_id`.

## Seed (implementação futura)

- Popular `users`, sessões mock, `minute_stats`, alguns `alerts`, `daily_scores` e badges do perfil Mock.
- Variar % boa postura e alertas ao longo dos meses para a tendência não ficar flat.
- Não sobrescrever sessões `live` do Davi.

## Captura de um dia (implementação futura)

1. Calibrar postura neutra no usuário `davi` (tecla `c`: reto, ombros relaxados).
2. Rodar o monitor durante um dia de trabalho (pode pausar/retomar em sessões).
3. Confirmar que só métricas foram gravadas (sem arquivos de mídia).
4. Na véspera da apresentação, validar a aba Hoje com esse usuário.

## Roteiro sugerido na turma

1. Abrir o monitor (overlay + alerta ao forçar inclinação à frente, ombros elevados, lateral, assimetria ou proximidade por >10 s).
2. Subir com `./up` (ou, se o monitor já estiver no ar, `python -m ergovision.dashboard`).
3. Selecionar **Davi** → **Hoje**: tempo, %, alertas, qualidade da medição.
4. Selecionar **Mock** → **Semana** e **Meses**: tendência, breakdown por anomalia, gamificação.
5. Fechar lembrando: triagem postural local, sem gravar vídeo, limiares fundamentados (ver `05-anomalias.md`).

## Checklist antes de apresentar

- [ ] Banco com seed mock carregado
- [ ] Dia real do Davi presente
- [ ] Calibração do Davi ativa
- [ ] Monitor e dashboard sobem sem erro
- [ ] Troca Mock/Davi muda os números de forma óbvia
