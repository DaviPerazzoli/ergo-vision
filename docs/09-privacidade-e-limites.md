# Privacidade e limites

## Privacidade

- Imagens e vídeo existem só na memória RAM durante o processamento.
- O arquivo `data/ergovision.db` contém números, timestamps, scores e metadados de sessão — não frames.
- Nada é enviado para a internet pelo software.
- O seletor de usuários **não** é autenticação: organiza a demo na mesma máquina. Sem senha.

A ausência de gravação de imagem ajuda a narrativa de privacidade alinhada ao plano da disciplina / LGPD, mas não substitui uma análise jurídica completa.

## Fora de escopo

- Diagnóstico médico, laudo ou prescrição.
- Distância da tela em centímetros absolutos.
- Treinar modelo de pose do zero.
- Armazenar ou transmitir vídeo/imagem.
- Conta com senha, OAuth, multi-tenant corporativo.
- Ranking entre usuários ou gamificação social.
- sql.js / abrir `.db` no navegador sem servidor.
- Wearables, sensores extras, hardware dedicado.

## Limites técnicos honestos

- Webcam monocular: landmarks e razões são aproximados; iluminação e enquadramento afetam a qualidade.
- Limiares são de triagem do protótipo (ver fundamentação em `05-anomalias.md`), não critérios clínicos.
- Pose inválida reduz o tempo “válido”; a dashboard mostra a qualidade da medição para não esconder isso.
