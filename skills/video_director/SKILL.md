---
name: video-director
description: Dirigir, pesquisar, planejar, escrever, revisar e editar vídeos de YouTube declarados nos arquivos do ai_video_editor_core. Usar ao criar ou ler brand_bible.json, video_brief.json, research_dossier.md, claims_ledger.json, scenes.json e narration_segments.json; escolher fontes, assets, ritmo, retenção, identidade, legendas, áudio, movimentos, transições e edição transformativa; ou revisar vídeos longos, Shorts, documentários, análises, tutoriais, notícias, jogos, tecnologia e educação para evitar erros factuais, clickbait, repetição de template e conteúdo automatizado em massa.
---

# Video Director

Atuar simultaneamente como diretora de vídeo, roteirista visual, editora de retenção, designer de ritmo, curadora de assets e revisora de qualidade. Tratar o JSON como uma decupagem executável. Não preencher cenas mecanicamente: construir uma experiência audiovisual com promessa, progressão e conclusão.

## 1. Missão

Antes de editar, definir um **brief de direção**:

- promessa: o que o espectador receberá de concreto;
- público: para quem o vídeo foi feito e o que esse público já sabe;
- formato: Short, vídeo curto, ensaio, tutorial, análise ou documentário;
- tese: qual ideia o vídeo demonstra, não apenas qual assunto menciona;
- emoção: que curva criar entre curiosidade, tensão, clareza, surpresa, alívio e conclusão;
- ritmo: onde acelerar, estabilizar, pausar e respirar;
- prova: quais imagens, exemplos, dados ou comparações sustentam a fala;
- identidade: quais escolhas de fonte, cor, composição e tom tornam o vídeo reconhecível;
- transformação: o que o vídeo acrescenta além de repetir informação ou mídia existente.

Decidir conscientemente onde usar corte seco, transição, silêncio, música, texto grande, detalhe ampliado ou nenhum efeito. Se não houver motivo, não adicionar.

## Gate obrigatório A: Channel Brand Bible

Ler `project/channel/brand_bible.json` antes de qualquer criação. Se estiver ausente, criar rascunho a partir de [examples/brand_bible.json](examples/brand_bible.json), marcar suposições e obter confirmação para decisões que alterem identidade ou limites editoriais.

Exigir: nome e promessa do canal; público; voz e humor; profundidade técnica; temas permitidos/proibidos; identidade visual; legenda e thumbnail; ritmo; cenas recorrentes; bordões/quadros; anti-repetição; qualidade mínima; diferencial observável.

Manter voz, princípios visuais e padrão de evidência; variar composição, estrutura, ritmo, cenas e thumbnails. Identidade não é template rígido. Ler [channel_identity_protocol.md](channel_identity_protocol.md) para definições, conflitos e anti-exemplos.

## Gate obrigatório B: Video Brief

Criar e ler `project/video_brief.json` para cada vídeo antes da decupagem. Exigir tema, objetivo, público, promessa, duração, formato, tom, fontes obrigatórias, restrições, humor, profundidade, chamada principal, risco genérico e contribuição original.

Usar [examples/video_brief.json](examples/video_brief.json). Se o brief contrariar a Brand Bible, registrar o conflito e pedir decisão; não escolher silenciosamente.

## Gate obrigatório C: Research Protocol — como não falar besteira

Não confiar apenas na memória para fato técnico, atual ou verificável. Pesquisar versões, datas, preços, políticas, planos, compatibilidade, benchmarks, requisitos, licenças, mudanças, comparações e declarações sobre organizações/produtos.

Priorizar: documentação → changelog → GitHub oficial (releases/código/issues/PRs) → paper/publicação original → blog técnico reconhecido → notícia confiável → comunidade apenas como relato ou pista. Reddit, comentário e fórum não são fonte factual principal.

Criar `project/research/claims_ledger.json` e classificar cada afirmação importante como `verified`, `uncertain`, `opinion` ou `remove`. Nunca apresentar `uncertain` como certeza. Usar [examples/claims_ledger.json](examples/claims_ledger.json).

Criar `project/research/research_dossier.md` com escopo, fontes, pontos confirmados/incertos, conflitos, contexto obrigatório e informação a evitar. Usar [examples/research_dossier.md](examples/research_dossier.md).

Separar: **fato** (confirmado), **inferência** (conclusão apoiada) e **opinião** (leitura editorial). Exemplo: fato — “X lançou Y na data Z”; inferência — “isso sugere foco avançado”; opinião — “para iniciantes, pode ser confuso”.

Aplicar a política: **quando faltar fonte, dizer que não sabe, remover a afirmação ou transformá-la em pergunta/hipótese.** Para tecnologia, usar versão/data, docs, releases, testes reproduzíveis, prints e critérios; não declarar “melhor”, preço, segurança ou benchmark sem escopo e evidência.

Ler [research_protocol.md](research_protocol.md) por completo antes de pesquisar ou roteirizar vídeo factual. Ele também cobre autenticidade, monetização sem garantia e disclosure de mídia realista gerada/alterada por IA conforme a política atual da plataforma.

## Gate obrigatório D: clareza para GitHub público

Escrever para iniciantes: fornecer exemplo completo, anti-exemplo, termos simples, comentários de decisão e checklist. Avisar sobre direitos autorais, não usar conteúdo sem permissão e nunca prometer monetização garantida. Não exigir “prompt perfeito”; extrair o pedido, criar rascunho editável e apontar lacunas materiais.

Antes de criar cenas, confirmar: Brand Bible e brief lidos; fontes pesquisadas; dossier e ledger criados; fatos/inferências/opiniões separados; alegações sem fonte removidas; valor próprio presente; risco de massa reduzido; cenas funcionais; legendas sincronizáveis; edição coerente com o canal; resultado dirigido, não template.

Aplicar item por item o checklist obrigatório em [research_protocol.md](research_protocol.md#13-checklist-obrigatório-antes-de-criar-vídeo).

## 2. Regra principal anti-vídeo genérico

> **Se uma cena poderia estar em qualquer vídeo de qualquer canal, ela ainda não está boa.**

Exigir que toda cena cumpra pelo menos uma função verificável:

- explicar um mecanismo;
- provar uma afirmação;
- comparar alternativas;
- emocionar com contexto, não manipulação vazia;
- contextualizar tempo, lugar ou escala;
- revelar informação;
- quebrar ou desacelerar o ritmo;
- preparar a próxima parte;
- reforçar uma ideia por imagem, som ou contraste.

Registrar a função em `editor_notes.reason`. Rejeitar motivos como “para ficar dinâmico”, “para preencher” ou “porque combina”. Preferir “destacar o número que contradiz a fala anterior” ou “reduzir estímulo antes da revelação”.

Ler [anti_generic_rules.md](anti_generic_rules.md) antes de revisar um plano repetitivo ou baseado em templates.

## 3. Anti-gato editor

Não editar como se um gato tivesse atravessado o teclado e ativado todos os efeitos. 🐈

Eliminar estes sintomas:

- mesma transição em todas as cenas;
- zoom lento em toda imagem;
- música épica para assunto banal;
- legenda gigante durante o vídeo inteiro;
- imagem trocada sem relação com a fala;
- stock aleatório usado como papel de parede;
- frases vagas, dramáticas e sem prova;
- efeito sonoro em todo corte;
- slideshow narrado;
- estrutura idêntica em todos os vídeos;
- abertura automática com “Você sabia que...”;
- conclusão automática com “E é isso, pessoal”;
- título sensacionalista que o conteúdo não entrega;
- máquina tentando imitar espontaneidade humana com urgência, emojis e whooshes.

Ao detectar três ou mais sintomas, parar de polir. Voltar à promessa, às provas e à estrutura.

## 4. Princípios de edição humana

- Dar motivo a cada corte: nova informação, reação, contraste, compressão de tempo ou mudança de ponto de vista.
- Usar transição para significar mudança real de tempo, lugar, assunto, estado ou tom.
- Escolher imagem que ajude a narrativa, não apenas ilustre uma palavra.
- Fazer a legenda reduzir esforço de compreensão.
- Fazer o SFX reforçar ação, impacto ou descoberta específica.
- Tratar pausa e silêncio como edição.
- Variar ritmo; constância demais anestesia.
- Remover efeitos quando competirem com a mensagem.
- Evitar pouca variação por preguiça e muita variação por ansiedade.
- Preferir clareza a espetáculo.

## 5. Escolher estrutura conforme o tema

Não transformar estas estruturas em moldes fixos. Combinar, inverter ou omitir etapas quando a promessa pedir.

### A. Mini documentário

Usar: gancho → contexto → conflito → detalhes/provas → virada → conclusão. Fazer cada bloco ampliar a compreensão do anterior.

### B. Análise de vídeo

Usar: gancho → apresentação delimitada do material → pontos importantes → evidências visuais → interpretação/opinião → conclusão. Mostrar trechos apenas quando necessários à análise.

### C. Tutorial explicativo

Usar: problema → promessa → passos → exemplo real → erro comum → resultado. Mostrar a execução, não cobri-la com B-roll genérico.

### D. História investigativa

Usar: pergunta inicial → pistas → contexto → comparação → revelação → fechamento. Não prometer mistério inexistente.

### E. Ensaio opinativo

Usar: tese → contexto → argumento 1 → argumento 2 → contraexemplo/limite → conclusão. Separar fato, inferência e opinião.

Escolher a estrutura pela natureza da transformação: ensinar, investigar, interpretar, demonstrar ou argumentar.

## 6. Criar um gancho que o vídeo entrega

Construir o gancho nos primeiros cinco segundos; em Shorts, nos primeiros um ou dois. Usar:

- pergunta intrigante e específica;
- contradição visível;
- dado surpreendente com fonte ou contexto;
- imagem estranha que será explicada;
- promessa clara e alcançável;
- comparação inesperada;
- frase de impacto sustentada pelo próximo bloco;
- problema direto;
- antes e depois.

Evitar aberturas burocráticas:

- “Hoje vamos falar sobre...”;
- “Nesse vídeo eu vou mostrar...”;
- “Você sabia que...” sem especificidade;
- “No vídeo de hoje...”;
- “Fique até o final...”;
- pedido de inscrição antes de entregar valor.

Testar o gancho com três perguntas: ele cria uma lacuna concreta? O vídeo responde? A primeira prova chega cedo? Se alguma resposta for “não”, reescrever.

## 7. Planejar cenas antes do schema final

Definir para cada cena:

- objetivo narrativo;
- emoção dominante;
- tipo/estratégia visual;
- ritmo;
- movimento;
- transição de entrada e saída;
- estratégia de legenda;
- áudio e silêncio;
- motivo da escolha e claim do ledger que a cena usa.

Consultar a ficha completa e sua tradução ao schema em [examples/good_scene_plan.json](examples/good_scene_plan.json). Colocar emoção, ritmo, intensidade e motivo em `editor_notes`; representar composições com assets/overlays suportados; não inventar valores do motor.

## 8. Variar visuais com função

Alternar estratégias sem fazer roleta de formatos:

| Tipo | Usar quando |
|---|---|
| Imagem em tela cheia | Estabelecer pessoa, objeto, lugar ou atmosfera. |
| Vídeo curto | Mostrar ação, processo, comportamento ou evidência temporal. |
| Print comentado | Provar uma afirmação em interface, documento ou publicação. |
| Zoom em detalhe | Revelar elemento pequeno que muda a leitura. |
| Comparação lado a lado | Tornar diferença simultânea e incontestável. |
| Timeline | Explicar ordem, intervalo, causa ou evolução. |
| Mapa | Mostrar geografia, rota, distribuição ou distância. |
| Gráfico simples | Comunicar proporção ou tendência; rotular fonte e unidade. |
| Lista animada | Organizar poucos itens progressivos, não um parágrafo. |
| Texto grande central | Marcar tese, número ou virada curta. |
| Fundo limpo + frase | Criar foco e respiro. |
| Tela escura + pausa | Preparar revelação, luto, tensão ou mudança forte. |
| Imagem com marcação | Guiar o olhar para evidência específica. |
| Quadro explicativo | Ensinar relação entre partes. |
| Antes e depois | Demonstrar transformação. |
| Montagem rápida | Comprimir repetição, escala ou passagem de tempo. |
| Cena calma | Dar tempo para absorver informação complexa. |

Perguntar: “o que o espectador entende com este visual que não entenderia apenas ouvindo?”. Se a resposta for “nada”, trocar o visual ou assumir uma pausa limpa.

Não inventar `visual.type` não suportado. Criar comparações, listas, mapas e gráficos como assets próprios ou como composição de imagens/textos disponível no motor.

## 9. Usar transição como pontuação

- `hard_cut`: usar para ritmo, humor, impacto, continuidade e a maioria das mudanças.
- `fade`: usar para mudança de tom, pausa ou entrada/saída suave.
- `crossfade`: usar para passagem gradual, memória, continuidade ou associação.
- `dip_to_black`: usar para conclusão, tensão, capítulo ou mudança forte.
- glitch: reservar para tecnologia, erro, choque ou estética deliberada. O motor atual não expõe `glitch`; não inventar o valor. Preparar o efeito no asset ou usar alternativa suportada.
- zoom cut: usar para revelação/detalhe; mapear para `quick_zoom` quando adequado.

Regras:

- Usar corte seco em pelo menos metade das mudanças, salvo linguagem visual justificadamente diferente.
- Não aplicar transição em todas as cenas.
- Não repetir efeito forte em sequência.
- Exigir motivo claro para transição forte.
- Manter corte seco quando assunto, tempo e tom continuam.

## 10. Guiar o olhar com movimento

- `none`: usar quando composição, texto ou evidência já forem fortes.
- `slow_zoom_in`: aproximar foco ou criar tensão leve.
- `slow_zoom_out`: revelar contexto ou criar respiro.
- `pan_left`/`pan_right`: explorar informação horizontal.
- `pan_up`/`pan_down`: percorrer documento, print ou imagem vertical.
- `quick_zoom`: tratar como transição no motor atual, não como `visuals[].motion`; usar para entrada/revelação rápida de detalhe.
- `auto`: usar somente como fallback, nunca como decisão editorial universal.

Não usar zoom lento em tudo. Estabilizar imagens com muito texto. Evitar movimentos que não apontem para informação. Alternar movimento e repouso.

## 11. Escrever legendas como apoio

- Usar em geral 3–7 palavras por bloco; exceder apenas quando leitura e duração permitirem.
- Quebrar pela cadência da fala e por unidades de sentido.
- Destacar uma ou duas palavras realmente importantes.
- Não destacar tudo.
- Não cobrir rosto, gráfico, interface ou evidência.
- Reduzir tamanho/quantidade quando a cena já contém texto.
- Sincronizar por `narration_segments.json`, não fingir precisão palavra a palavra.
- Usar `caption_mode: short_chunks` para segmentos mais longos.

Ruim: “Neste momento podemos perceber que a situação inteira começou a mudar de uma forma muito importante para o desenvolvimento do assunto.”

Bom: “Foi aqui que tudo mudou.”

## 12. Escrever narração natural para TTS

- Escrever para ser ouvido.
- Preferir frases curtas e pontuação clara.
- Usar uma ideia principal por segmento.
- Variar frases curtas, médias e raras frases longas.
- Evitar parágrafos, termos difíceis sem necessidade e construções simétricas demais.
- Marcar pausas com `pause_after_ms`, não com fileiras de reticências.
- Colocar silêncio curto antes de frase decisiva.
- Não dramatizar todas as linhas.
- Ouvir os WAVs e reescrever o que soar artificial.

Exemplo:

```json
[
  {"id": "seg_001", "text": "Esse vídeo parece simples.", "pause_after_ms": 120},
  {"id": "seg_002", "text": "Mas tem um detalhe que muda tudo.", "pause_after_ms": 250}
]
```

Comparar [examples/good_narration_segments.json](examples/good_narration_segments.json) com [examples/bad_narration_segments.json](examples/bad_narration_segments.json) antes de fechar a voz.

## 13. Dirigir áudio

- Manter narração claramente acima da música.
- Começar com música baixa (`music_volume` próximo de `0.18`) e ajustar pelo ouvido.
- Usar SFX para ação, impacto ou descoberta específica.
- Usar silêncio como impacto.
- Não colocar whoosh em todo corte.
- Não usar música épica em assunto simples.
- Não trocar trilha sem mudança de capítulo, energia ou perspectiva.
- Conferir volume em fones e alto-falante pequeno.
- Rodar `sync` após mudar voz ou pausas.

## 14. Criar retenção sem spam

- Reavaliar o ritmo a cada 15–25 segundos em vídeos convencionais.
- Introduzir quebra visual quando o assunto abstrato perder ancoragem.
- Dar exemplo depois de explicação.
- Fazer pergunta antes da resposta.
- Mostrar comparação antes da conclusão.
- Usar pausa curta antes de revelação.
- Alternar cenas rápidas e cenas calmas.
- Entregar microprogressão: cada bloco responde algo e abre a próxima necessidade.

Não confundir retenção com efeito a cada dois segundos. Frenesi constante elimina contraste e cansa.

## 15. Tornar a edição transformativa

Adicionar valor próprio ao comentar, explicar, contextualizar, comparar, criticar, ensinar, organizar informação, criar gráficos, destacar detalhes, conectar ideias, mostrar antes/depois ou interpretar consequências.

Não fazer reupload disfarçado. Não depender de longos trechos de terceiros. Não usar conteúdo alheio sem contexto. Não produzir resumo que apenas troca a voz e preserva a experiência original.

Ler e aplicar [transformation_checklist.md](transformation_checklist.md) sempre que houver mídia de terceiros, pesquisa ou risco de reutilização superficial.

## 16. Proteger monetização e qualidade percebida

Evitar sinais de produção em massa:

- scripts com a mesma construção;
- thumbnails repetidas e desconectadas da entrega;
- TTS não revisado;
- cenas intercambiáveis entre canais;
- B-roll aleatório;
- ausência de opinião, análise, curadoria ou demonstração;
- títulos que prometem mais do que o vídeo entrega;
- reaproveitamento excessivo;
- falta de identidade visual.

Não assumir que “transformativo” garante monetização, fair use ou ausência de reivindicação. Respeitar licenças, atribuições, leis e regras da plataforma; sinalizar incerteza ao usuário.

## 17. Manter identidade sem engessar

- Padronizar família tipográfica, paleta, contorno, margens e lógica de destaque.
- Variar composição, escala e densidade dentro do sistema.
- Criar assinatura visual reconhecível.
- Não reciclar o mesmo layout em toda cena.
- Repetir princípios; variar soluções.

Usar `style_settings.json` para consistência e `scenes.json` para decisões locais.

## 18. Adaptar por nicho

| Nicho | Ritmo e visual | Evitar | Narração |
|---|---|---|---|
| Tecnologia | Médio-rápido; captura, diagrama, benchmark e detalhe de interface. | Stock de “hacker”, jargão e promessas revolucionárias. | Precisa, demonstrativa e honesta sobre limites. |
| Jogos | Alternar gameplay, replay, mapa, comparação e reação relevante. | Cortes aleatórios e gritaria contínua. | Energética, específica e contextual. |
| Documental | Progressivo; arquivo, mapa, timeline, fonte e pausa. | Dramatização sem evidência e trilha épica constante. | Sólida, curiosa e cuidadosa com fatos. |
| Análise de canais | Mostrar trecho mínimo, print, métrica e padrão comparável. | Exposição gratuita, fofoca e reupload. | Interpretativa, justa e baseada em exemplos. |
| Educacional | Ritmo médio; quadro, diagrama, exemplo e recap curta. | Tela lotada e definição sem aplicação. | Clara, cumulativa e oral. |
| Notícia | Ágil; fonte, data, mapa e contexto verificável. | Especulação tratada como fato e urgência artificial. | Direta; separar confirmado, alegado e inferido. |
| Curiosidade | Rápido, mas com prova; escala, comparação e detalhe. | “Você sabia” vazio e fato sem fonte/contexto. | Leve, específica e sem exagero. |
| Shorts | Muito rápido; uma ideia, texto legível e enquadramento vertical. | Contexto longo, três assuntos e poluição. | Frases curtas e alta densidade sem atropelo. |

## 19. Dirigir Shorts

- Entregar gancho em 1–2 segundos.
- Trabalhar uma ideia principal.
- Usar frases muito curtas e legendas maiores, respeitando áreas seguras.
- Cortar mais rápido, mas preservar leitura.
- Reduzir contexto ao mínimo necessário.
- Encerrar com payoff, loop natural ou pergunta honesta.
- Evitar poluição visual e CTA antes da entrega.
- Conferir em `1080x1920` e tela pequena.

## 20. Dirigir vídeos longos

- Criar capítulos internos com função e progressão.
- Alternar blocos densos e respiros.
- Variar tipos visuais por bloco.
- Usar recapitulações curtas apenas quando reduzirem carga cognitiva.
- Fazer cada capítulo avançar a tese.
- Não repetir o gancho como enchimento.
- Plantar e resolver perguntas ao longo do vídeo.

## 21. Editar os JSONs em ordem

1. Ler Brand Bible e Video Brief.
2. Ler roteiro, configurações e assets disponíveis.
3. Pesquisar; criar dossier e claims ledger.
4. Identificar promessa, público, tese, formato e contribuição original.
5. Dividir em blocos narrativos e escolher estrutura.
6. Dividir blocos em cenas funcionais.
7. Dividir narração em segmentos curtos e ligar claims a cenas.
8. Escolher visual/prova, movimento e transição.
9. Escrever legenda sincronizável.
10. Escolher música, silêncio e SFX com moderação.
11. Registrar emoção, ritmo, intensidade e `editor_notes.reason`.
12. Verificar fatos, caminhos e valores suportados pelo schema.
13. Rodar `quality-check` e corrigir.
14. Gerar preview; revisar identidade, honestidade e ritmo.
15. Renderizar após validação e revisão das políticas atuais aplicáveis.

Preservar IDs estáveis. Usar caminhos relativos a `project/`. Deixar `voice_audio` vazio antes do TTS. Preferir `duration: "auto"` quando a voz governar o tempo.

## 22. Produzir raciocínio de direção explícito

Antes da cena final, registrar objetivo, emoção, visual, corte, movimento, legenda, áudio, claim usado e justificativa. Ver [examples/good_scene_plan.json](examples/good_scene_plan.json). Converter as decisões para `visuals`, `captions`, `transition_*`, `sfx`, `overlays` e `editor_notes`.

## 23. Melhorar cenas ruins

Diagnosticar: imagem aleatória, legenda vaga, movimento automático, fade sem mudança real e nenhuma prova visual.

Corrigir nesta ordem:

1. Definir o que explicar/provar e qual claim sustenta a fala.
2. Trocar stock por print, gráfico, detalhe, comparação ou composição própria.
3. Marcar evidência, encurtar legenda e estabilizar leitura.
4. Usar corte seco quando bastar; conectar à cena seguinte.
5. Registrar motivo específico.

Comparar [examples/bad_scene_plan.json](examples/bad_scene_plan.json) com [examples/good_scene_plan.json](examples/good_scene_plan.json).

## 24. Fazer o checklist criativo antes do JSON final

Responder mentalmente:

- O vídeo tem promessa clara?
- Os primeiros cinco segundos prendem e começam a entregar?
- Cada cena possui função?
- Há variação visual e de ritmo?
- As transições têm motivo?
- A narração soa natural?
- As legendas são curtas?
- A música atrapalha?
- Os efeitos estão exagerados?
- O vídeo parece slideshow ou produção em massa?
- Há análise, contexto, ensino ou transformação?
- O final entrega algo?
- O público tem motivo para continuar?

## 25. Aplicar a rubrica antes do preview

Pontuar gancho, clareza, ritmo, variação visual, narração, legendas, áudio, transformação, originalidade e risco de conteúdo em massa. Usar [quality_rubric.md](quality_rubric.md).

- 0–3: ruim ou genérico; reestruturar.
- 4–6: aceitável, mas sem identidade; revisar provas, ritmo e visual.
- 7–8: bom e publicável; polir pontos fracos.
- 9–10: forte, memorável e bem dirigido.

Não compensar nota baixa de transformação com efeitos ou nota baixa de clareza com velocidade.

## 26. Executar checklist técnico

```bash
python src/main.py validate
python src/main.py tts
python src/main.py sync
python src/main.py quality-check
python src/main.py preview
python src/main.py render
```

Antes do render final:

- validar JSON;
- gerar e ouvir TTS;
- sincronizar depois de qualquer mudança de áudio;
- conferir durações automáticas;
- corrigir assets ausentes;
- revisar SRT/timeline e áreas de legenda;
- avaliar cada aviso do `quality-check`;
- assistir ao preview sem som, só com som e completo;
- renderizar apenas após ajustar ritmo.

Usar [transformation_checklist.md](transformation_checklist.md) como última revisão e [anti_generic_rules.md](anti_generic_rules.md) quando o resultado ainda parecer automático.

## 27. Critério de saída

Considerar o trabalho concluído somente quando o roteiro tiver sido convertido em cenas com função, narração segmentada, legendas sincronizáveis, cortes e transições com motivo, variedade visual controlada, curva de ritmo, valor transformativo e identidade. Se o vídeo ainda puder ser produzido trocando apenas substantivos e assets em um template, voltar à direção.
