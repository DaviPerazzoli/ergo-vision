# Resumo ErgoVision

A visão geral com exemplos para o grupo está no **[README.md](README.md)** na raiz deste repositório.

Use este arquivo só como lembrete ultracurto; o detalhe normativo continua em `docs/`.

## Lembretes

- 5 anomalias (v1.1): lateral > 20°; à frente |desvio| ≥ 8° do zero calibrado; assimetria > 5°; ombros elevados ≤ 0,96× calibração (nariz–ombro na imagem); proximidade ≥ 1,20×; alerta após 10 s
- Tecla `c` zera a inclinação (tela do notebook), a razão nariz–ombro e a proximidade; sem calibração essas três ficam inativas
- Inclinação à frente em world 3D; elevação na imagem; EMA 0,5 s; sem quadril
- Alerta: texto na janela sempre; notificação silenciosa (Linux/Windows) só se ligada ao iniciar a câmera
- Dashboard é a porta de entrada: CRUD de usuários, iniciar/parar câmera pelo select
- SQLite local multi-usuário (`mock` + `davi` + nomes novos), sem senha; schema v4
- `./up` sobe só a dashboard; `./down` encerra dashboard e monitor
- Sobe com `./up` e para com `./down` (dashboard FastAPI em `http://127.0.0.1:8765`)
- Gamificação: score, meta 70%, streak, 3 badges
- Sem gravar vídeo; limiares com referências em `docs/05-anomalias.md`

Se README e `docs/` divergirem, corrija os dois e atualize este espelho.
