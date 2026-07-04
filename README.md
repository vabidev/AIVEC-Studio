# AIVEC Studio

**AIVEC Studio** é um editor de vídeo local e declarativo criado para pessoas e agentes de IA. Roteiro, cenas, voz, legendas, movimentos, transições, overlays e mixagem são descritos em arquivos JSON; ferramentas como Codex, Aider ou OpenCode podem administrar a edição alterando arquivos e executando comandos locais.

O projeto não exige integração com OpenAI, Gemini, Claude, ElevenLabs ou APIs pagas. Ele foi desenhado como uma base extensível, mas já inclui um exemplo funcional. Sem imagens ou TTS instalados, usa fundos coloridos, tipografia e áudio silencioso para validar todo o fluxo.

## ⭐ Uma estrela faz diferença

Se o AIVEC Studio ajudar você, considere clicar em **Star** neste repositório. Eu desenvolvo este projeto de forma independente, e cada estrela é importante para mim: mostra que o trabalho está sendo útil, ajuda outras pessoas a encontrarem o projeto e me dá motivação para continuar melhorando, documentando e criando novos recursos.

Você pode deixar sua estrela aqui: [github.com/vabidev/AIVEC-Studio](https://github.com/vabidev/AIVEC-Studio).

## Por que o projeto existe

A maioria das automações de vídeo esconde decisões dentro de interfaces ou serviços fechados. O AIVEC Studio segue outra direção: a edição fica registrada em arquivos legíveis, versionáveis e revisáveis. Assim, uma pessoa ou IA consegue entender por que uma cena existe, trocar assets, ajustar ritmo, regenerar narração e reproduzir o vídeo sem depender de uma plataforma específica.

O objetivo não é produzir vídeos em massa. O projeto inclui validação técnica, análise criativa e uma skill de direção para incentivar pesquisa confiável, identidade de canal, edição transformativa e decisões com intenção.

## O que ele faz

- valida configurações, cenas e caminhos de assets;
- gera narração por segmento com Piper, eSpeak NG, comando customizado ou silêncio;
- mede a duração real de áudio com `ffprobe` ou, para WAV PCM, com o próprio Python;
- concatena segmentos e pausas em WAVs por cena e em uma narração master;
- gera `captions_timeline.json`, SRT e ASS;
- renderiza imagens, vídeos, fundos, texto, overlays e legendas com MoviePy/FFmpeg;
- mistura voz, efeitos locais e música em loop;
- gera preview reduzido e vídeo final H.264/AAC;
- aponta padrões criativos que costumam produzir vídeos genéricos;
- inclui uma skill de direção para agentes de IA.

Tudo é local. O projeto não baixa modelos, não clona repositórios e não envia conteúdo para serviços externos.

## Requisitos

- Python 3.10 ou superior;
- FFmpeg e FFprobe disponíveis no `PATH`;
- dependências de `requirements.txt`;
- Piper ou eSpeak NG apenas se a engine correspondente for escolhida.

Confirme o FFmpeg:

```bash
ffmpeg -version
ffprobe -version
```

## Instalação

Clone o repositório e entre na pasta:

```bash
git clone https://github.com/vabidev/AIVEC-Studio.git
cd AIVEC-Studio
```

Crie opcionalmente um ambiente virtual e instale:

```bash
pip install -r requirements.txt
```

No Windows, `py -3.10` pode substituir `python`. Não é necessário instalar TTS para o primeiro teste: a configuração padrão usa `silent`.

## Primeiro fluxo completo

```bash
python src/main.py validate
python src/main.py tts
python src/main.py sync
python src/main.py quality-check
python src/main.py preview
python src/main.py render
```

Arquivos produzidos:

- `project/assets/generated_voice/seg_*.wav`: voz por segmento;
- `project/assets/generated_voice/scene_*.wav`: voz concatenada por cena;
- `project/assets/generated_voice/narration_master.wav`: narração completa;
- `project/subtitles/captions_timeline.json`: timestamps estruturados;
- `project/subtitles/final.srt`: legenda convencional;
- `project/subtitles/final.ass`: legenda estilizada;
- `project/output/preview.mp4`: preview;
- `project/output/final_video.mp4`: render final;
- `project/output/logs/last_run.json`: resumo da última operação.

## Estrutura

```text
project/config/           configurações globais
project/roteiro/          roteiro, cenas e segmentos de voz
project/assets/           mídia local organizada por tipo
project/subtitles/        timeline e legendas geradas
project/output/           previews, renders e logs
src/                      motor Python
skills/video_director/    instruções de direção para agentes
examples/                 exemplos alternativos de JSON
```

Os caminhos em JSON são relativos à pasta `project/`. Por exemplo, `assets/images/casa.png` aponta para `project/assets/images/casa.png`. Também são aceitos caminhos começando por `project/` e caminhos absolutos, embora caminhos relativos sejam mais portáveis.

## Comandos

### `validate`

```bash
python src/main.py validate
```

Verifica JSON inválido, configuração ausente, resolução, FPS, IDs duplicados, cena sem visual, duração impossível, assets ausentes, engine TTS, modelo Piper e fonte customizada. Erros bloqueiam preview/render; avisos não.

### `tts`

```bash
python src/main.py tts
```

Se `narration_segments.json` contém itens, gera um WAV para cada segmento e grava `audio_path` no próprio JSON. Sem segmentos, gera um WAV por cena a partir de `narration` e atualiza `voice_audio`.

O comando nunca baixa uma voz. A engine precisa estar instalada/configurada, exceto `silent`.

### `sync`

```bash
python src/main.py sync
```

Mede cada áudio, soma `pause_after_ms`, cria o áudio por cena, atualiza cenas com `duration: "auto"`, gera a timeline e exporta SRT/ASS. Rode novamente depois de mudar texto, voz, velocidade ou pausas.

O sincronismo é por segmento, deliberadamente. Não há alinhamento fictício por palavra nem transcrição automática.

### `quality-check`

```bash
python src/main.py quality-check
```

Emite alertas não bloqueantes sobre:

- cena longa e estática;
- legenda longa;
- excesso de overlays/SFX;
- movimento repetido;
- fade ou outra transição repetida;
- intensidade plana;
- dependência de imagens estáticas;
- ausência de quebra de ritmo;
- gancho visual fraco;
- frases genéricas e estrutura de template.

Um alerta é uma pergunta editorial, não uma sentença. Se a repetição for intencional, registre o motivo em `editor_notes.reason`.

### `preview`

```bash
python src/main.py preview
```

Usa `video_settings.preview`: resolução menor, FPS reduzido e limite de duração. Salva `project/output/preview.mp4`.

### `render`

```bash
python src/main.py render
```

Valida novamente e exporta o vídeo completo para o nome configurado em `output_filename`, usando H.264 e AAC.

Use `--debug` depois do comando para exibir traceback, por exemplo:

```bash
python src/main.py render --debug
```

## Configuração de vídeo

`project/config/video_settings.json` controla resolução, FPS, fundo, transição padrão, música e preview.

Formatos recomendados:

| Uso | `format` | `resolution` |
|---|---|---|
| YouTube horizontal | `youtube_16_9` | `1920x1080` |
| Shorts/Reels | `shorts_9_16` | `1080x1920` |
| TikTok | `tiktok_9_16` | `1080x1920` |
| Quadrado | `square_1_1` | `1080x1080` |

Exemplo de música global:

```json
{
  "background_music": "assets/music/trilha.wav"
}
```

A música é repetida até o fim e recebe `audio.music_volume` de `style_settings.json`.

## Configuração de estilo

`project/config/style_settings.json` define fonte, tamanho, cores, contorno, posição, largura, quantidade de palavras, volumes e princípios de identidade visual.

Para fonte customizada, copie `.ttf` ou `.otf` para `project/assets/fonts/` e use:

```json
{
  "caption_style": {
    "font": "assets/fonts/MinhaFonte.ttf"
  }
}
```

Se uma fonte pelo nome, como `Arial`, não existir no sistema, o renderer tenta Arial/DejaVu Sans e por fim usa a fonte básica do Pillow.

## Escrevendo `scenes.json`

Cada cena precisa de `id`, tempo resolvível e ao menos um visual. Exemplo:

```json
{
  "id": "scene_001",
  "duration": "auto",
  "narration": "Texto oral desta cena.",
  "voice_audio": "assets/generated_voice/scene_001.wav",
  "visuals": [
    {
      "type": "image",
      "path": "assets/images/example.png",
      "fit": "cover",
      "motion": "slow_zoom_in"
    }
  ],
  "captions": {
    "enabled": true,
    "mode": "auto_from_narration",
    "text": "Texto na tela",
    "style": "youtube_highlight",
    "highlight_words": ["tela"]
  },
  "transition_in": "none",
  "transition_out": "hard_cut",
  "sfx": [],
  "overlays": [],
  "editor_notes": {
    "emotion": "curiosity",
    "pace": "medium",
    "visual_intensity": 1,
    "reason": "Explicar a função desta composição."
  }
}
```

### Visuais

Tipos:

- `image`: PNG/JPG/WebP local, com `fit: cover|contain`;
- `video`: arquivo local, sem o áudio original, cortado ou repetido até preencher a cena;
- `color`: fundo gerado com `color: "#172554"`;
- `text`: fundo e texto principal gerados.

Vários visuais sem `at`/`duration` dividem igualmente a cena. Para controle explícito:

```json
[
  {"type": "image", "path": "assets/images/a.png", "duration": 1.5},
  {"type": "image", "path": "assets/images/b.png", "at": 1.5, "duration": 2.5}
]
```

Movimentos disponíveis: `none`, `slow_zoom_in`, `slow_zoom_out`, `pan_left`, `pan_right`, `pan_up`, `pan_down` e `auto`.

### Transições

Disponíveis: `hard_cut`, `fade`, `crossfade`, `dip_to_black`, `quick_zoom` e `none`.

O motor mantém as rampas dentro da duração declarada para preservar a timeline de voz/legenda. `hard_cut` é o padrão; evite transições decorativas em todas as cenas.

### Overlays

Tipos:

- `text`: texto com `at`, `duration`, `position`, `font_size` e `color`;
- `image`: imagem RGBA opcionalmente dimensionada por `width`/`height`;
- `rectangle`: retângulo arredondado de destaque;
- `circle` ou `marker`: círculo de marcação.

Posições: `center`, `top`, `bottom`, `left`, `right`, `top_left`, `top_right`, `bottom_left`, `bottom_right`.

### Efeitos sonoros

```json
{
  "path": "assets/sfx/click.mp3",
  "at": 1.2,
  "volume": 0.5
}
```

O volume final multiplica esse valor por `audio.sfx_volume`.

## Escrevendo `narration_segments.json`

```json
[
  {
    "id": "seg_001",
    "scene_id": "scene_001",
    "text": "Esse vídeo parece normal.",
    "caption": "Esse vídeo parece normal.",
    "pause_after_ms": 120
  },
  {
    "id": "seg_002",
    "scene_id": "scene_001",
    "text": "Mas há um detalhe que muda a leitura.",
    "caption": "Um detalhe muda a leitura.",
    "pause_after_ms": 250
  }
]
```

Mantenha IDs únicos, `scene_id` existente e uma ideia oral por segmento. `text` vai ao TTS; `caption` pode ser uma versão menor para a tela.

Modos em `tts_settings.caption_mode`:

- `scene`: uma legenda durante toda a cena;
- `segment`: uma legenda por áudio;
- `short_chunks`: quebra cada legenda em blocos com o limite de palavras do estilo e distribui o tempo proporcionalmente.

## TTS local

`project/config/tts_settings.json` seleciona a engine.

### Silent

```json
{"engine": "silent"}
```

Gera WAV PCM silencioso com duração aproximada pela quantidade de palavras. É o padrão do exemplo e permite testar renderização sem voz instalada.

### Piper

Instale o Piper por conta própria, coloque modelo e configuração locais em `project/assets/voices/` e configure:

```json
{
  "engine": "piper",
  "engines": {
    "piper": {
      "enabled": true,
      "command": "piper",
      "model_path": "project/assets/voices/model.onnx",
      "config_path": "project/assets/voices/model.onnx.json"
    }
  }
}
```

Se o executável ou modelo estiver ausente, o comando falha com mensagem clara e sem download automático.

### eSpeak NG

```json
{
  "engine": "espeak",
  "engines": {
    "espeak": {
      "enabled": true,
      "command": "espeak-ng",
      "voice": "pt-br",
      "speed": 165
    }
  }
}
```

É leve e útil para prototipagem, embora menos natural.

### Custom CLI

```json
{
  "engine": "custom_cli",
  "engines": {
    "custom_cli": {
      "enabled": true,
      "command_template": "meu-tts --text {text} --out {output} --lang {language}"
    }
  }
}
```

Variáveis: `{text}`, `{output}`, `{language}` e `{voice}`. O comando é separado em argumentos e executado sem shell. Ele deve criar um WAV no caminho de `{output}`.

## Organização de assets

```text
assets/images/           fotografias, ilustrações, prints e gráficos
assets/videos/           trechos locais autorizados
assets/audio/            áudio auxiliar
assets/generated_voice/  saídas do TTS e sync
assets/music/            trilhas licenciadas
assets/sfx/              efeitos sonoros
assets/fonts/            TTF/OTF
assets/voices/           modelos locais, por exemplo Piper
```

Use nomes descritivos e estáveis. Não troque um arquivo mantendo o mesmo nome se a mudança alterar a intenção sem revisar `editor_notes`.

## Como um agente de IA deve editar

1. Ler [skills/video_director/SKILL.md](skills/video_director/SKILL.md).
2. Inventariar assets existentes; não inventar arquivos.
3. Escrever roteiro oral e segmentos.
4. Planejar função narrativa, ritmo e prova visual antes de preencher efeitos.
5. Editar JSON preservando IDs.
6. Executar `validate`, `tts`, `sync`, `quality-check` e `preview` nessa ordem.
7. Rever alertas e assistir ao preview.
8. Renderizar apenas quando voz, legenda, ritmo e direitos estiverem revisados.

O agente não deve escolher `auto` para todas as decisões criativas. `auto` existe como fallback técnico; `editor_notes.reason` deve tornar a intenção auditável.

## Evitando aparência de produção em massa

- abra com uma pergunta, consequência, demonstração ou contraste específico;
- use visuais que provem ou expliquem, não stock que apenas combine com uma palavra;
- varie unidades narrativas, não apenas transições;
- mantenha cortes secos quando dão clareza;
- crie respiro e contraste de intensidade;
- elimine frases vagas e pedidos de engajamento sem função;
- use prints anotados, gráficos próprios, comparações e detalhes;
- faça cada imagem responder a uma pergunta narrativa;
- revise o vídeo sem som e o áudio sem imagem.

## Direitos autorais e monetização

Use somente material próprio, licenciado, em domínio público ou autorizado. Comentário, crítica ou edição transformativa não garantem automaticamente fair use, monetização ou ausência de Content ID; leis e políticas variam por país e plataforma. Guarde licenças, créditos e comprovantes. Quando houver dúvida, substitua o asset ou procure orientação jurídica adequada.

O software não baixa nem republica conteúdo de terceiros.

## Termux e Android

No Termux, prefira engines e formatos leves. eSpeak NG pode servir como fallback; Piper pode exigir instalação ou compilação manual conforme arquitetura, versão do Android e pacotes disponíveis. `custom_cli` aceita qualquer motor local que produza WAV, e `silent` mantém o fluxo testável sem TTS real.

FFmpeg, permissões de armazenamento, fontes, codecs e pacotes Python variam por aparelho. Não há promessa de compatibilidade perfeita com todos os celulares. Trabalhe dentro do diretório acessível ao Termux, evite resoluções altas durante testes e use preview antes do render final.

## Extensão do núcleo

O projeto separa adapters (`src/tts`), sincronização (`src/sync`), qualidade (`src/quality`) e renderização. Novas engines devem implementar `BaseTTSEngine`; novas regras criativas devem retornar `QualityWarning`; novos visuais/overlays entram no renderer sem alterar o formato dos módulos existentes.

Mantenha o princípio central: o JSON descreve decisões; o motor as executa; a revisão humana ou de agente verifica se elas têm intenção.

## Gostou do AIVEC Studio?

Deixe uma ⭐ no repositório. Esse gesto leva poucos segundos, mas é uma das formas mais importantes de apoiar o projeto, aumentar sua visibilidade e mostrar que vale a pena continuar desenvolvendo esta ferramenta aberta.

[⭐ Dar uma estrela ao AIVEC Studio](https://github.com/vabidev/AIVEC-Studio)
