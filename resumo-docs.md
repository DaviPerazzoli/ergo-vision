# Resumo ErgoVision

A visão geral com exemplos para o grupo está no **[README.md](README.md)** na raiz deste repositório.

Use este arquivo só como lembrete ultracurto; o detalhe normativo continua em `docs/`.

## Lembretes

- 3 anomalias: pescoço > 20°, ombros > 5°, proximidade ≥ 1,35× calibração; alerta após 10 s
- SQLite local multi-usuário (`mock` + `davi`), sem senha
- Sobe com `./up` e para com `./down` (dashboard FastAPI em `http://127.0.0.1:8765`, não sql.js)
- Gamificação: score, meta 70%, streak, 3 badges
- Sem gravar vídeo; limiares com referências em `docs/05-anomalias.md`

Se README e `docs/` divergirem, corrija os dois e atualize este espelho.
