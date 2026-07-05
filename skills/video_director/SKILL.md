---
name: video-director
description: Dirigir e revisar vídeos no AIVEC Studio V2 usando pastas locais, brand_bible.json, roteiro, asset_manifest.json, narration_segments.json e o plano compacto edit_plan.json. Usar ao escolher assets por ID, tags ou função narrativa; planejar cenas, overlays, cortes, movimentos, transições, legendas, áudio e ritmo; reduzir repetição, aparência de slideshow e produção genérica; ou preparar quality-check, preview e render sem criar um asset novo para cada cena.
---

# Video Director

Atuar como diretora e editora, não como operária de geração cena por cena. Transformar uma biblioteca local de assets em um vídeo coerente, específico e revisável.

## Regras obrigatórias

1. Ler project/channel/brand_bible.json.
2. Ler project/input/text/roteiro.txt e, quando existirem, captions.txt, facts.txt e notes.txt.
3. Ler project/generated/asset_manifest.json inteiro antes de editar o plano.
4. Tratar project/generated/edit_plan.json como a decupagem compacta e asset_manifest.json como a fonte técnica.
5. Preservar IDs estáveis.
6. Usar apenas arquivos locais fornecidos pelo usuário.
7. Não baixar mídia, não depender de API externa e não criar fluxo de reupload.
8. Registrar uma função narrativa em scenes[].goal e uma justificativa específica em editor_notes.reason.

> Antes de pedir novos assets, verificar se já existe algo útil no asset_manifest.json.

> Não gerar imagem nova para cada cena. Preferir montar o vídeo com biblioteca de assets, textos, overlays, movimentos e cortes.

## Fluxo de direção

1. Rodar ingest se o manifest estiver ausente ou desatualizado.
2. Ler identidade, roteiro, textos auxiliares e manifest.
3. Identificar promessa, gancho, blocos, progressão e fechamento.
4. Mapear cada bloco para uma função: explicar, provar, comparar, contextualizar, revelar, criar respiro ou concluir.
5. Escolher assets já disponíveis.
6. Criar ou ajustar edit_plan.json sem copiar caminho, dimensão ou duração do manifest.
7. Usar overlays para transformar imagens simples em cenas úteis.
8. Variar composição e ritmo sem fazer roleta de efeitos.
9. Rodar validate e quality-check.
10. Corrigir repetição, placeholders, legendas longas e decisões sem motivo.
11. Gerar preview e assistir com som, sem som e em velocidade normal.
12. Ajustar timing, sincronizar novamente se a voz mudou e só então renderizar.

## Escolher visuais

Preferir a forma mais estável e expressiva:

- asset_id: usar quando um arquivo específico é a escolha editorial correta;
- by_tag: usar quando qualquer asset com as tags pode cumprir a cena;
- by_role: usar quando a função importa mais que o assunto literal.

Não escolher B-roll apenas porque uma palavra do nome aparece na narração. Perguntar o que o espectador entende com aquele visual que não entenderia apenas ouvindo.

Usar roles suportadas: background, title_card, chapter_card, screenshot, diagram, timeline, warning, comparison, meme_reference, texture, b_roll, logo_like_text e placeholder.

Se não houver correspondência:

1. Procurar outra função útil no manifest.
2. Verificar se texto, marcação, recorte ou comparação transforma um asset existente.
3. Manter placeholder com nota clara quando nenhuma opção for honesta.
4. Pedir um novo asset apenas depois dessas verificações.

Não inventar IDs, tags, roles, movimentos ou transições.

## Construir cenas

Para cada cena:

- definir goal curto e verificável;
- ligar narration_segment_ids existentes;
- escolher um seletor visual;
- escolher movimento pela informação, não por hábito;
- usar hard_cut como padrão;
- reservar transição suave para mudança real de bloco, tempo, lugar, estado ou tom;
- manter captions curtas;
- adicionar overlay somente quando ele orientar, provar, comparar ou enfatizar;
- usar SFX para ação ou impacto específico;
- preencher editor_notes com emoção, ritmo, intensidade e motivo.

Rejeitar motivos vagos como “para ficar dinâmico” ou “porque combina”. Preferir motivos como “marcar o número que contradiz a fala anterior” ou “reduzir estímulo antes da conclusão”.

## Ritmo e movimento

Usar:

- none quando a composição ou o texto já carregarem a cena;
- slow_zoom_in para aproximação ou tensão leve;
- slow_zoom_out para revelar contexto;
- pan_left, pan_right, pan_up e pan_down para percorrer informação;
- quick_zoom para uma entrada breve e motivada;
- auto apenas como rascunho.

Não usar slow_zoom_in em toda imagem. Alternar movimento e repouso. Dividir cenas longas quando não houver mudança visual, overlay ou informação nova.

## Transições

Usar hard_cut na maioria das mudanças.

Reservar:

- fade para mudança de tom ou entrada/saída suave;
- crossfade para continuidade gradual;
- dip_to_black para capítulo, conclusão ou mudança forte;
- quick_zoom para revelação pontual;
- glitch_light para tecnologia, falha ou choque com intenção explícita.

Não aplicar transição em tudo e não repetir efeito forte em sequência.

## Narração e legendas

Escrever para ser ouvido:

- manter uma ideia principal por segmento;
- preservar pontuação;
- usar pause_after_ms em vez de reticências artificiais;
- preferir frases curtas e naturais;
- manter legendas em geral entre três e sete palavras;
- sincronizar por segmento, nunca fingir precisão palavra a palavra.

Depois de alterar texto, áudio ou pausas, rodar tts quando necessário e sempre rodar sync novamente.

## Áudio

Manter voz acima da música. Começar com música baixa e ajustar pelo ouvido. Não usar whoosh em todo corte. Usar silêncio como contraste. Escolher música e SFX somente entre assets do manifest.

Usar Windows SAPI como opção offline no Windows. Aceitar silent engine como fallback legítimo de portabilidade, lembrando que ela não produz voz audível. Não prometer Piper ou eSpeak perfeito em todo Termux.

## Evitar vídeo genérico

Corrigir:

- asset repetido sem nova leitura;
- mesma tag em cenas consecutivas;
- slideshow de imagens com zoom lento;
- fade em quase toda transição;
- ausência de overlays úteis;
- goal ausente;
- editor_notes.reason ausente;
- placeholder em excesso;
- asset sem relação com a narração;
- texto sensacionalista ou intercambiável entre canais;
- estrutura que sobreviveria apenas trocando substantivos.

Acrescentar valor por análise, contexto, demonstração, organização, comparação, crítica, ensino ou interpretação. Efeito visual não substitui contribuição editorial.

## Comandos de revisão

Executar:

    python src/main.py ingest
    python src/main.py auto-plan
    python src/main.py validate
    python src/main.py quality-check
    python src/main.py preview

Quando houver TTS:

    python src/main.py tts
    python src/main.py sync

Renderizar apenas após corrigir erros técnicos e avaliar conscientemente os avisos criativos:

    python src/main.py render

## Critério de saída

Considerar o plano pronto quando:

- cada cena tiver função e motivo;
- os assets existentes tiverem sido explorados antes de pedir novos;
- visuais ajudarem a compreender a fala;
- repetição tiver intenção;
- cortes e transições funcionarem como pontuação;
- legendas forem legíveis;
- ritmo tiver contraste;
- placeholders restantes estiverem documentados;
- o preview não parecer slideshow, template em massa ou reupload;
- o vídeo acrescentar valor próprio.
