Você está trabalhando no repositório `VABIDev/AIVEC-Studio`.

Objetivo:
Criar um vídeo completo de aproximadamente 8 minutos para YouTube usando o AIVEC Studio, sem depender de intervenção manual do usuário.

Tema do vídeo:
“Iceberg do Linux: das tretas normais até o fundo estranho do terminal”

O vídeo deve falar sobre assuntos e polêmicas de Linux organizados em camadas de iceberg, começando por temas mais conhecidos e leves, como Ubuntu, Fedora, Linux Mint, Zorin OS, Brave/Zorin e tretas de empacotamento, e descendo até temas mais estranhos, desconhecidos e sérios, como Hannah Montana Linux, distros bizarras, pacotes maliciosos, supply chain e o caso XZ Utils.

Duração:
Aproximadamente 20 minutos.

Formato:
YouTube horizontal.
16:9.
1920x1080.
30 FPS.

Estilo:
Mini documentário tech com humor leve, edição rápida o suficiente para prender atenção, mas sem parecer conteúdo genérico produzido em massa.

Tom:
Curioso, jovem, levemente irônico, explicativo e direto.
Não usar sensacionalismo vazio.
Não inventar fatos.
Não tratar rumores como certeza.

Importante:
O usuário não quer tocar em nada.
Você deve fazer tudo:

* pesquisar;
* criar roteiro;
* criar video brief;
* criar brand bible, se não existir;
* achar ou gerar imagens;
* organizar assets;
* criar plano de edição;
* criar narração;
* gerar TTS;
* sincronizar legendas;
* criar preview;
* renderizar vídeo final;
* corrigir erros encontrados;
* deixar logs e arquivos finais organizados.

Antes de começar:
Leia e siga obrigatoriamente:

* `README.md`
* `skills/video_director/SKILL.md`
* arquivos auxiliares dentro de `skills/video_director/`
* `project/channel/brand_bible.json`, se existir
* `project/video_brief.json`, se existir
* `project/generated/asset_manifest.json`, se existir

Se alguma pasta obrigatória não existir, crie.

Estrutura esperada:
Use a arquitetura atual do AIVEC Studio. Se o projeto já estiver na arquitetura folder-based, use:

```txt
project/
  channel/
  config/
  input/
    images/
    videos/
    audio/
      narration/
      music/
      sfx/
    text/
    fonts/
  generated/
  output/
  research/
```

Se algum arquivo antigo ainda existir, preserve compatibilidade, mas priorize o fluxo:

1. `doctor`
2. `ingest`
3. `auto-plan` ou criação manual de `edit_plan.json`
4. `validate`
5. `tts`
6. `sync`
7. `quality-check`
8. `preview`
9. `render`

Crie ou atualize estes arquivos:

```txt
project/channel/brand_bible.json
project/video_brief.json
project/research/research_dossier.md
project/research/claims_ledger.json
project/input/text/roteiro.txt
project/generated/narration_segments.json
project/generated/edit_plan.json
project/generated/timeline.json
project/config/video_settings.json
project/config/style_settings.json
project/config/tts_settings.json
```

Se o projeto ainda usar `scenes.json`, crie também:

```txt
project/roteiro/scenes.json
project/roteiro/narration_segments.json
project/roteiro/roteiro.txt
```

Pesquisa obrigatória:
Pesquise fontes confiáveis antes de escrever o roteiro final.

Priorize:

1. documentação oficial;
2. changelogs oficiais;
3. GitHub oficial, releases, issues ou pull requests;
4. bases de CVE/NVD;
5. OpenSSF;
6. blogs técnicos reconhecidos;
7. fóruns apenas como exemplo de opinião, relato ou discussão, nunca como prova principal.

Assuntos obrigatórios para verificar:

* Ubuntu, Fedora, Linux Mint e Zorin OS como camada de superfície;
* discussões sobre Brave no Zorin OS, Snap, Flatpak ou APT, tratando isso como exemplo leve de empacotamento e preferência de usuários;
* Snap vs Flatpak vs APT;
* GNOME vs KDE;
* systemd;
* Arch Linux e cultura “btw”;
* distro hopping;
* Hannah Montana Linux;
* outras distros temáticas ou estranhas, somente se forem verificadas por fonte confiável;
* Linux fora do desktop: servidores, Android, roteadores, containers e cloud;
* pacotes maliciosos em ecossistemas open-source;
* typosquatting e riscos de dependências;
* OpenSSF Malicious Packages;
* XZ Utils backdoor / CVE-2024-3094.

Regras de segurança:
Quando falar de vírus, pacotes maliciosos, supply chain ou XZ Utils, trate tudo como explicação defensiva, histórica e educativa.
Não ensinar:

* como criar malware;
* como publicar pacote malicioso;
* como esconder código malicioso;
* como explorar vulnerabilidades;
* como comprometer sistemas.
  Foque em contexto, risco, prevenção, confiança, revisão, manutenção open-source e impacto histórico.

Crie `project/research/claims_ledger.json`.
Cada afirmação factual importante deve estar registrada no formato:

```json
{
  "claim": "Afirmação factual usada no vídeo.",
  "status": "verified",
  "source_type": "official_docs | official_changelog | github | cve | security_org | technical_blog | forum_example | opinion",
  "source_title": "Título da fonte",
  "source_url_or_reference": "URL ou referência",
  "date_checked": "YYYY-MM-DD",
  "confidence": "high | medium | low",
  "used_in_scene": "scene_001",
  "notes": "Observação curta."
}
```

Regras:

* Nenhuma afirmação `uncertain` pode aparecer no roteiro como certeza.
* Se algo não tiver fonte suficiente, remova ou transforme em hipótese.
* Separe claramente fato, inferência e opinião.
* Datas, versões, CVEs e políticas precisam de fonte.

Roteiro:
Crie `project/input/text/roteiro.txt`.

O roteiro deve ter aproximadamente 8 minutos de narração.
Escreva para TTS:

* frases curtas;
* pontuação natural;
* pausas;
* sem parágrafos gigantes;
* sem linguagem artificial;
* sem parecer Wikipédia lida em voz alta.

Segmentação:
Crie `project/generated/narration_segments.json`.

Divida o roteiro em segmentos curtos.
Cada segmento deve ter:

* id;
* scene_id;
* text;
* caption;
* pause_after_ms.

Exemplo:

```json
{
  "id": "seg_001",
  "scene_id": "scene_001",
  "text": "Linux parece só uma escolha entre Ubuntu, Fedora e Mint.",
  "caption": "Linux parece simples...",
  "pause_after_ms": 120
}
```

Legendas:

* curtas;
* fortes;
* sincronizáveis;
* sem parágrafos;
* máximo ideal de 7 a 9 palavras por legenda;
* destaque visual em palavras importantes quando o sistema permitir.

Imagens e assets:
Como o usuário não vai fornecer imagens, você deve buscar ou criar assets.

Regra principal:
Use apenas imagens:

* próprias geradas localmente;
* com licença compatível;
* de domínio público;
* Creative Commons compatível;
* screenshots próprios quando possível;
* ou gráficos/cards criados com Python/Pillow/SVG.

Não use imagens aleatórias com copyright.
Não use logos oficiais se houver risco.
Não use thumbnails de terceiros.
Não baixe vídeos do YouTube.
Não faça reupload de conteúdo alheio.

Se tiver acesso à internet:

* procure imagens com licença compatível;
* salve em `project/input/images/`;
* registre origem e licença em `project/research/image_sources.json`;
* dê nomes claros aos arquivos.

Se não tiver acesso à internet ou se a licença for duvidosa:

* gere imagens próprias com Python/Pillow/SVG.

Assets visuais mínimos que devem existir:

* `linux_iceberg_title_card.png`
* `iceberg_layers_overview.png`
* `surface_distros_card.png`
* `snap_flatpak_apt_comparison.png`
* `desktop_wars_gnome_kde_systemd.png`
* `arch_btw_distro_hopping_card.png`
* `like_subscribe_card.png`
* `hannah_montana_linux_abstract_card.png`
* `linux_everywhere_servers_android_cloud.png`
* `package_supply_chain_diagram.png`
* `malicious_packages_warning_card.png`
* `xz_utils_backdoor_warning.png`
* `final_question_card.png`

Essas imagens podem ser cards originais, diagramas simples, fundos de terminal, ilustrações abstratas e textos em tela.
Não precisam ser imagens hipercomplexas.
Elas precisam funcionar bem na edição.

Estilo visual dos assets:

* fundo escuro;
* verde terminal;
* azul elétrico;
* branco;
* alertas em vermelho ou amarelo quando fizer sentido;
* textura leve de terminal;
* cards limpos;
* textos grandes;
* setas;
* diagramas simples;
* camadas do iceberg.

Crie também assets opcionais:

* fundo animado simples em vídeo, se o projeto suportar;
* efeitos sonoros leves, se existirem;
* música de fundo livre/gerada/local, se disponível.
  Se não houver música livre disponível, use silêncio ou placeholder, sem inventar arquivo que não existe.

Plano de edição:
Crie `project/generated/edit_plan.json`.

O plano deve usar os assets disponíveis em `asset_manifest.json` depois do `ingest`.

Cada cena deve conter:

* id;
* goal;
* narration_segment_ids;
* visual;
* caption;
* motion;
* transition_in;
* transition_out;
* overlays;
* sfx;
* editor_notes.

Regras:

* usar corte seco em pelo menos metade das cenas;
* não usar transição em tudo;
* não repetir a mesma transição muitas vezes;
* usar glitch apenas em momentos de tecnologia, erro ou tensão real;
* usar fade/crossfade apenas quando mudar bloco, tom ou camada do iceberg;
* não usar zoom lento em todas as imagens;
* cada visual precisa ter função narrativa;
* evitar slideshow;
* a cada 15 a 25 segundos deve haver mudança visual, pergunta, comparação, revelação ou quebra de ritmo;
* o trecho de inscrição e like deve ter cena própria.

Exemplo de cena:

```json
{
  "id": "scene_004",
  "goal": "Explicar a treta Snap vs Flatpak vs APT",
  "narration_segment_ids": ["seg_014", "seg_015", "seg_016"],
  "visual": {
    "mode": "by_tag",
    "tags": ["snap", "flatpak", "apt", "comparison"],
    "fallback_role": "diagram"
  },
  "caption": {
    "mode": "from_segments",
    "style": "youtube_highlight"
  },
  "motion": "pan_right",
  "transition_in": "hard_cut",
  "transition_out": "hard_cut",
  "overlays": [
    {
      "type": "text",
      "text": "Snap vs Flatpak vs APT",
      "at": 0.3,
      "duration": 2.5,
      "position": "top"
    }
  ],
  "sfx": [],
  "editor_notes": {
    "emotion": "explanation",
    "pace": "medium",
    "visual_intensity": 1,
    "reason": "Comparação técnica precisa de visual estável e corte seco para manter clareza."
  }
}
```

Configurações:
Crie ou atualize `project/config/video_settings.json`:

```json
{
  "resolution": "1920x1080",
  "fps": 30,
  "format": "youtube_16_9",
  "background_color": "#080b10",
  "default_transition": "hard_cut",
  "output_filename": "final_video.mp4",
  "preview": {
    "resolution": "1280x720",
    "fps": 24,
    "max_duration": 60
  }
}
```

Crie ou atualize `project/config/style_settings.json`:

* legendas grandes;
* fonte legível;
* contorno/sombra;
* visual tech escuro;
* música baixa;
* narração clara;
* efeitos moderados;
* destaque em palavras importantes.

Crie ou atualize `project/config/tts_settings.json`:

* preferir Piper se estiver configurado;
* usar eSpeak NG como fallback;
* usar custom_cli se já existir configuração válida;
* usar silent_engine apenas se nenhum TTS real estiver disponível;
* não depender de internet;
* salvar narração em `project/input/audio/narration/`.

TTS:
Rode o comando de TTS.
Se Piper estiver configurado e funcionando, use Piper.
Se não estiver, use eSpeak NG.
Se nenhum TTS real estiver funcionando, use silent_engine para gerar vídeo tecnicamente completo e registre isso no log.

Sincronização:
Rode sync.
Gere:

* `project/generated/captions_timeline.json`
* `project/generated/final.srt`
* `project/generated/final.ass`, se suportado
* `project/generated/timeline.json`

Qualidade:
Rode quality-check.
Corrija problemas graves, especialmente:

* vídeo com cara de slideshow;
* asset repetido demais;
* legenda longa demais;
* transição repetida demais;
* zoom lento em tudo;
* falta de cenas com função narrativa;
* falta do trecho de like/inscrição;
* claims sem fonte;
* imagens sem licença clara;
* partes sobre segurança soando como tutorial ofensivo.

Comandos esperados:
Execute o fluxo completo, adaptando ao que existir no projeto:

```bash
python src/main.py doctor
python src/main.py ingest
python src/main.py validate
python src/main.py auto-plan
python src/main.py tts
python src/main.py sync
python src/main.py quality-check
python src/main.py preview
python src/main.py render
```

Se algum comando ainda não existir, implemente ou use o equivalente atual do projeto.
Se houver erro, corrija e rode novamente.
Não pare no primeiro erro simples.

Entrega final:
Ao terminar, deixe os arquivos finais em:

```txt
project/output/preview.mp4
project/output/final_video.mp4
```

Também deixe:

* roteiro;
* pesquisa;
* claims ledger;
* fontes de imagem;
* narração segmentada;
* legendas;
* edit plan;
* logs.

No final, escreva um resumo curto dizendo:

* se o vídeo final foi renderizado;
* onde está o arquivo final;
* qual TTS foi usado;
* quantas cenas foram criadas;
* quais fontes principais foram usadas;
* se houve algum fallback;
* se há algo que o usuário precisa revisar antes de publicar.

Não invente sucesso.
Se não conseguir renderizar por falta de FFmpeg, TTS, permissão ou dependência, deixe tudo pronto e explique exatamente o que faltou.  @skills/video_director/SKILL.md 
