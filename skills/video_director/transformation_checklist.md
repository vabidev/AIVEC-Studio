# Checklist de transformação e intenção

Aplicar antes do preview e repetir antes do render final. Não tratar este checklist como parecer jurídico.

## 1. Promessa e autoria

- [ ] Formular promessa específica e cumprível.
- [ ] Identificar público e conhecimento prévio.
- [ ] Definir tese, pergunta ou resultado.
- [ ] Explicar qual contribuição própria o vídeo oferece.
- [ ] Evitar roteiro que apenas reorganiza frases de uma fonte.

## 2. Fontes, assets e direitos

- [ ] Confirmar origem de cada imagem, vídeo, música, SFX e fonte.
- [ ] Usar material próprio, licenciado, autorizado ou permitido no contexto aplicável.
- [ ] Registrar créditos e atribuições exigidos.
- [ ] Limitar trecho de terceiro ao necessário para comentário, crítica ou ensino.
- [ ] Não presumir que edição, narração ou espelhamento tornam o uso automaticamente permitido.
- [ ] Sinalizar qualquer incerteza de licença, fair use ou monetização.

## 3. Transformação editorial

- [ ] Comentar ou interpretar, em vez de somente descrever.
- [ ] Acrescentar contexto ausente da fonte.
- [ ] Comparar evidências ou perspectivas.
- [ ] Ensinar mecanismo, processo ou consequência.
- [ ] Organizar informação em gráfico, mapa, timeline ou quadro próprio.
- [ ] Destacar detalhe que sustenta a análise.
- [ ] Conectar ideias que não estavam conectadas na fonte.
- [ ] Mostrar antes e depois quando houver mudança.
- [ ] Separar fato, alegação, inferência e opinião.

## 4. Estrutura e retenção

- [ ] Entregar gancho específico e prova inicial.
- [ ] Fazer cada bloco avançar uma pergunta.
- [ ] Alternar contexto, exemplo, comparação, surpresa e conclusão.
- [ ] Criar pelo menos um respiro deliberado.
- [ ] Evitar suspense artificial e promessa adiada sem motivo.
- [ ] Encerrar respondendo à promessa.

## 5. Cenas e visual

- [ ] Dar função narrativa a cada cena.
- [ ] Remover stock intercambiável.
- [ ] Usar evidência, composição própria ou pausa quando possível.
- [ ] Variar tipo visual por função, não aleatoriamente.
- [ ] Guiar o olhar com marcação, recorte ou movimento útil.
- [ ] Estabilizar cenas com leitura.
- [ ] Manter pelo menos metade das mudanças como corte seco, salvo justificativa.
- [ ] Registrar motivo específico em `editor_notes.reason`.

## 6. Narração, legenda e áudio

- [ ] Ouvir todo TTS e corrigir pronúncia/cadência.
- [ ] Usar uma ideia principal por segmento.
- [ ] Marcar pausas naturais.
- [ ] Manter legendas curtas e sincronizáveis.
- [ ] Destacar poucas palavras.
- [ ] Manter voz claramente acima da música.
- [ ] Remover SFX sem função.
- [ ] Testar momentos sem música.

## 7. Identidade e risco de massa

- [ ] Manter fonte, cor e lógica visual reconhecíveis.
- [ ] Variar composição dentro do sistema.
- [ ] Evitar estrutura idêntica a outros vídeos.
- [ ] Evitar título/thumbnail mais dramáticos que a entrega.
- [ ] Confirmar que o vídeo não funciona apenas trocando nomes e assets.
- [ ] Confirmar presença de opinião, análise, curadoria, ensino ou demonstração.

## 8. Execução

- [ ] Rodar `python src/main.py validate`.
- [ ] Rodar `python src/main.py tts` e ouvir os WAVs.
- [ ] Rodar `python src/main.py sync` depois de qualquer mudança de voz.
- [ ] Conferir timeline, SRT e duração das cenas.
- [ ] Rodar `python src/main.py quality-check`.
- [ ] Aplicar `quality_rubric.md`.
- [ ] Gerar preview.
- [ ] Assistir sem som, só com som e completo.
- [ ] Corrigir intenção e ritmo antes de polir efeitos.
- [ ] Renderizar o final somente após nova validação.

