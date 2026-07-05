# AIVEC Studio V2

Folder-Based AI Video Editor

AIVEC Studio não é um gerador mágico de vídeos. É um editor local baseado em pastas, um manifest de assets e um plano de edição compacto.

Você coloca arquivos locais nas pastas de entrada. O comando ingest cataloga tudo em asset_manifest.json. Depois, Codex, Aider, OpenCode ou outra IA atua como diretora: lê o roteiro e o manifest, escolhe assets existentes por ID, tag ou função narrativa e edita edit_plan.json.

A IA não precisa criar uma imagem para cada cena. Essa é a ideia central da V2.

## Princípios

- Funciona com arquivos locais; não usa API externa nem depende de internet.
- Não baixa vídeos do YouTube.
- Não ensina reupload, pirataria ou automação abusiva.
- O usuário é responsável por direitos, licenças e permissões dos assets.
- FFmpeg e FFprobe fazem a leitura e a renderização de mídia.
- MoviePy e Pillow compõem vídeo, movimentos, textos e overlays.
- TTS é opcional e possui fallback silencioso.
- edit_plan.json guarda decisões editoriais; asset_manifest.json guarda dados técnicos.

## Requisitos

- Python 3.10 ou mais recente
- FFmpeg
- FFprobe
- Dependências de requirements.txt

Instalação:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

No Linux ou Termux, ative o ambiente conforme o shell. Instale FFmpeg pelo gerenciador da plataforma. O suporte de cada engine TTS varia; o projeto não promete Piper ou eSpeak perfeito em todo ambiente Termux.

Verifique o ambiente:

    python src/main.py doctor

Piper e eSpeak NG são opcionais. FFmpeg, FFprobe, MoviePy, Pillow, as pastas e a permissão de escrita são verificações essenciais.

## Estrutura

    AIVEC-Studio/
      project/
        channel/
          brand_bible.json
        config/
          video_settings.json
          style_settings.json
          tts_settings.json
        input/
          images/
          videos/
          audio/
            narration/
            music/
            sfx/
          text/
            roteiro.txt
            captions.txt
            facts.txt
            notes.txt
          fonts/
        generated/
          asset_manifest.json
          edit_plan.json
          timeline.json
          narration_segments.json
          captions_timeline.json
          final.srt
          final.ass
        output/
          preview.mp4
          final_video.mp4
          logs/
      src/
        ingest/
        planning/
        render/
        audio/
        captions/
        tts/
        quality/
        utils/
      skills/
        video_director/

## Fluxo recomendado

Sem TTS:

    python src/main.py doctor
    python src/main.py ingest
    python src/main.py auto-plan
    python src/main.py validate
    python src/main.py quality-check
    python src/main.py preview
    python src/main.py render

Com TTS:

    python src/main.py ingest
    python src/main.py auto-plan
    python src/main.py tts
    python src/main.py sync
    python src/main.py preview
    python src/main.py render

Para um projeto dirigido por IA, gere o rascunho, peça à IA para revisar edit_plan.json, rode validate e quality-check, gere um preview e ajuste o plano antes do render final.

## Comandos

### doctor

Verifica versão do Python, FFmpeg, FFprobe, MoviePy, Pillow, Piper, eSpeak NG, pastas obrigatórias e permissão de escrita. Ferramentas TTS ausentes aparecem como avisos opcionais.

### ingest

Varre recursivamente imagens, vídeos, narração, música, SFX, textos e fontes. Gera project/generated/asset_manifest.json.

Para cada asset, registra:

- ID estável sempre que o caminho já existia no manifest anterior;
- tipo, caminho, nome, extensão e tamanho;
- duração de áudio e vídeo;
- largura, altura e orientação de imagem e vídeo;
- tags derivadas do nome, das pastas e de metadados simples;
- função sugerida, segurança de uso declarada e notas de leitura.

O tagueamento é determinístico e local. Não usa IA.

Exemplos de bons nomes:

- linux_terminal_background.png
- iceberg_layer_01_surface.png
- fedora_card.png
- zorin_brave_browser_discussion.png
- xz_utils_security_warning.png
- package_supply_chain_diagram.png

Um arquivo chamado xz_warning_security.png recebe tags como xz, warning e security. Nomes descritivos tornam a biblioteca muito mais útil.

Formatos aceitos incluem PNG, JPEG, WebP, MP4, MOV, MKV, WebM, WAV, MP3, M4A, OGG, FLAC, TXT, MD, TTF e OTF. Arquivos desconhecidos são ignorados e listados no manifest.

### auto-plan

Lê:

- project/input/text/roteiro.txt;
- captions.txt, facts.txt e notes.txt quando presentes;
- asset_manifest.json;
- video_settings.json;
- brand_bible.json.

O comando separa o roteiro por frases, evita segmentos excessivamente longos, cria narration_segments.json e monta um edit_plan.json inicial. O rascunho alterna tipos visuais quando possível, evita repetição, prefere hard_cut e usa transição suave apenas como marca de bloco.

O rascunho não é uma decisão editorial final. Ele existe para uma pessoa ou IA revisar com poucos tokens.

### validate

Valida configs, manifest, plano, IDs, caminhos, extensões, resolução, FPS, duração, movimentos, transições, música, SFX, legendas e compatibilidade entre asset e função.

Antes do TTS, áudio ausente é aviso. JSON quebrado, arquivo do manifest ausente e asset de áudio usado como visual são erros.

### tts

Lê preferencialmente project/generated/narration_segments.json. Se o arquivo ainda não existir, tenta criá-lo a partir do roteiro por meio do auto-plan.

As engines disponíveis são:

- auto, que escolhe a melhor opção local disponível e usa silent somente como último fallback;
- Edge TTS no Debian/WSL ou Linux nativo, que usa o serviço online da Microsoft e requer internet;
- Windows SAPI local, usando vozes já instaladas no Windows;
- Piper local;
- eSpeak NG local;
- comando CLI customizado;
- silent, que gera WAV silencioso com duração estimada.

Os segmentos são salvos em project/input/audio/narration/ e o caminho é registrado em narration_segments.json. Nenhum modelo é baixado automaticamente.

Para Edge TTS no Linux nativo:

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt -r requirements-edge-tts.txt
    sudo apt install ffmpeg
    .venv/bin/python src/main.py tts

No Windows, a mesma engine usa o backend windows_wsl configurado em tts_settings.json. No Linux, usa linux_native e procura edge-tts e ffmpeg no PATH.

### sync

Mede a duração real de cada áudio com FFprobe, concatena segmentos por cena, preserva pausas e gera:

- captions_timeline.json;
- final.srt;
- final.ass;
- timeline.json.

A sincronização é por segmento, não por palavra. Quando falta áudio, o comando usa duração estimada e registra um aviso claro.

### quality-check

O linter criativo procura:

- aparência de slideshow;
- mesmo asset usado muitas vezes;
- mesmas tags visuais sem variação;
- excesso de slow_zoom_in;
- excesso de fade e falta de hard_cut;
- pouca presença de overlays;
- legendas longas;
- cenas longas e estáticas;
- efeitos demais;
- cena sem goal ou editor_notes.reason;
- placeholder em excesso;
- asset genérico sem relação de tags com a narração;
- linguagem sensacionalista;
- dependência de template;
- risco de vídeo produzido em massa e sem valor transformativo.

Os avisos não bloqueiam automaticamente o render. Eles servem para orientar a revisão.

### preview

Renderiza project/output/preview.mp4 com resolução e FPS menores e duração limitada pela seção preview de video_settings.json.

### render

Renderiza project/output/final_video.mp4 com resolução e FPS finais, narração, música, SFX, legendas, overlays, movimentos e transições.

Se um seletor visual não encontrar asset compatível, o render usa um placeholder e registra aviso. Um asset faltante não deve derrubar todo o preview.

## O manifest

Exemplo abreviado:

    {
      "id": "img_0001",
      "type": "image",
      "path": "project/input/images/linux_terminal_bg.png",
      "filename": "linux_terminal_bg.png",
      "extension": ".png",
      "size_bytes": 842193,
      "width": 1920,
      "height": 1080,
      "orientation": "landscape",
      "tags": ["linux", "terminal", "background", "landscape"],
      "role": "background",
      "safe_to_use": true,
      "notes": ""
    }

Roles visuais:

- background
- title_card
- chapter_card
- screenshot
- diagram
- timeline
- warning
- comparison
- meme_reference
- texture
- b_roll
- logo_like_text
- placeholder

safe_to_use significa apenas que o arquivo local foi fornecido para uso no projeto. Não é verificação jurídica automática.

## O plano compacto

O plano aponta para o manifest e não repete caminho, resolução ou metadados.

Seleção direta:

    "visual": {
      "mode": "asset_id",
      "asset_id": "img_0007"
    }

Seleção por tags:

    "visual": {
      "mode": "by_tag",
      "tags": ["linux", "security", "warning"]
    }

Seleção por função:

    "visual": {
      "mode": "by_role",
      "role": "background"
    }

Movimentos:

- none
- slow_zoom_in
- slow_zoom_out
- pan_left
- pan_right
- pan_up
- pan_down
- quick_zoom
- auto

Transições:

- hard_cut
- fade
- crossfade
- dip_to_black
- quick_zoom
- glitch_light

hard_cut é o padrão. Transição é pontuação, não decoração obrigatória.

## Como uma IA deve dirigir

1. Ler brand_bible.json.
2. Ler roteiro, captions, facts e notes.
3. Ler asset_manifest.json inteiro.
4. Identificar blocos narrativos.
5. Verificar se já existe um asset útil antes de pedir outro.
6. Escolher por função, tag ou ID.
7. Editar apenas edit_plan.json e, quando necessário, narration_segments.json.
8. Usar overlays, texto, movimento e corte para transformar assets simples.
9. Rodar quality-check.
10. Corrigir repetições e placeholders.
11. Gerar preview.
12. Ajustar timing e renderizar.

Não gere imagem nova para cada cena. Prefira montar o vídeo com biblioteca de assets, textos, overlays, movimentos e cortes.

## Portabilidade

Os caminhos salvos usam barras normais e são relativos à raiz do repositório. O código evita shell específico sempre que possível e funciona em Windows, Windows com WSL e Linux nativo. A engine Edge TTS seleciona o backend pela plataforma. Termux pode funcionar com Python e FFmpeg compatíveis, mas engines TTS, fontes e codecs variam por aparelho.

## Segurança e uso responsável

O projeto só processa arquivos locais fornecidos pelo usuário. Não inclui busca, scraping, download de plataforma, evasão de direitos autorais ou fluxo de reupload. Use mídia própria, licenciada ou permitida e acrescente contexto, análise, ensino ou outra contribuição transformativa real.

## Exemplo

examples/linux_iceberg mostra um roteiro, uma configuração e um plano compacto. Copie seus próprios arquivos para project/input, rode ingest e auto-plan e trate o exemplo apenas como ponto de partida.

Licença: MIT.
