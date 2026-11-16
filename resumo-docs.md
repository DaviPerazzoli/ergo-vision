# Resumo ErgoVision

A visão geral com exemplos para o grupo está no **[README.md](README.md)** na raiz deste repositório.

Use este arquivo só como lembrete ultracurto; o detalhe normativo continua em `docs/`.

## Lembretes

- 5 anomalias (v1.1): lateral > 20°; à frente ≥ 8° além do zero calibrado; assimetria > 5°; ombros elevados ≤ 0,92× calibração (pixels); proximidade ≥ 1,35×; alerta após 10 s
- Tecla `c` zera a inclinação (tela do notebook), a razão orelha–ombro e a proximidade; sem calibração essas três ficam inativas
- Inclinação à frente em world 3D; elevação de ombros na imagem; EMA 0,5 s; sem quadril
- SQLite local multi-usuário (`mock` + `davi`), sem senha; schema v3
- `./up` reinicia a dashboard para o código e o schema acompanharem
- Sobe com `./up` e para com `./down` (dashboard FastAPI em `http://127.0.0.1:8765`)
- Gamificação: score, meta 70%, streak, 3 badges
- Sem gravar vídeo; limiares com referências em `docs/05-anomalias.md`

Se README e `docs/` divergirem, corrija os dois e atualize este espelho.
