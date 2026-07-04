# Research Protocol: como não falar besteira

Usar este protocolo sempre que o vídeo contiver fatos técnicos, atuais, históricos, comparativos ou verificáveis. Não confiar apenas na memória do modelo.

## Índice

1. Regra de honestidade
2. Quando pesquisar
3. Hierarquia de fontes
4. Como avaliar fontes
5. Claims Ledger
6. Research Dossier
7. Fato, inferência e opinião
8. Vídeos de tecnologia
9. Conflitos e incerteza
10. Monetização e autenticidade
11. Disclosure de IA
12. GitHub público e iniciantes
13. Checklist obrigatório

## 1. Regra de honestidade

> **Quando não houver fonte suficiente, dizer que não sabe, remover a afirmação ou transformá-la em pergunta/hipótese.**

Nunca elevar plausibilidade a certeza.

Ruim: “Essa ferramenta é a melhor opção gratuita.”

Melhor: “Pelo que a documentação e os testes disponíveis mostram, ela parece uma boa opção para quem precisa de X, mas não dá para chamar de melhor em todos os casos.”

## 2. Quando pesquisar

Pesquisar e registrar fonte para:

- versões atuais;
- datas;
- preços e moedas;
- políticas de plataforma;
- limites de planos;
- compatibilidade;
- benchmarks;
- requisitos de sistema;
- licenças;
- mudanças recentes;
- comparações;
- declarações sobre empresas, produtos ou ferramentas;
- alegações de segurança, privacidade, desempenho ou popularidade.

Pesquisar novamente quando a informação puder ter mudado desde a última consulta. Registrar data concreta.

## 3. Hierarquia de fontes

Priorizar nesta ordem:

1. Documentação oficial.
2. Changelog oficial.
3. GitHub oficial: releases, código, issues e pull requests.
4. Papers ou publicações originais.
5. Blogs técnicos reconhecidos.
6. Notícias confiáveis.
7. Comunidades e fóruns apenas como opinião, relato ou pista.

Reddit, comentários, vídeos, comunidades e fóruns não são fonte principal de fatos. Usá-los para descobrir perguntas, reproduzir relatos com atribuição ou localizar fontes primárias.

Uma issue oficial ainda pode ser relato de usuário, não posição oficial. Distinguir release publicada, documentação, discussão e problema reportado.

## 4. Como avaliar fontes

Para cada fonte, conferir:

- autoria e vínculo com o assunto;
- data de publicação e atualização;
- versão/produto a que se refere;
- evidência apresentada;
- escopo e limitações;
- conflito de interesse;
- se outra fonte primária confirma;
- se a URL/referência pode ser reencontrada.

Não somar várias fontes fracas e chamar isso de fonte forte. Um rumor repetido continua sendo rumor.

Para teste próprio, registrar ambiente, versão, configuração, passos e resultado. Não generalizar teste único para todos os sistemas.

## 5. Claims Ledger

Criar `project/research/claims_ledger.json`. Transformar cada afirmação factual importante em item antes de fechar a narração.

Formato mínimo:

```json
[
  {
    "claim": "Afirmação factual usada no vídeo.",
    "status": "verified",
    "source_type": "official_docs",
    "source_title": "Nome da fonte",
    "source_url_or_reference": "URL ou referência",
    "date_checked": "YYYY-MM-DD",
    "confidence": "high",
    "used_in_scene": "scene_001",
    "notes": "Observação curta."
  }
]
```

Usar status:

- `verified`: fonte adequada e escopo confirmado;
- `uncertain`: existe dúvida, conflito ou evidência insuficiente;
- `opinion`: interpretação editorial ou experiência condicionada;
- `remove`: afirmação não comprovada ou inadequada.

Regra absoluta: nenhuma afirmação `uncertain` pode aparecer como certeza. Qualificar explicitamente, transformar em pergunta/hipótese ou remover.

Usar `claim_type` opcional (`fact`, `inference`, `opinion`) para tornar a separação legível. Consultar [examples/claims_ledger.json](examples/claims_ledger.json).

## 6. Research Dossier

Criar `project/research/research_dossier.md`. Resumir:

- o que foi pesquisado;
- quais fontes foram usadas;
- pontos confirmados;
- pontos incertos;
- conflitos entre fontes;
- contexto que precisa aparecer no vídeo;
- informações que devem ser evitadas;
- decisões editoriais tomadas.

Não transformar o dossier em depósito de links. Explicar o que cada fonte sustenta e o que não sustenta. Usar [examples/research_dossier.md](examples/research_dossier.md) como modelo.

Mesmo quando não houver alegação externa relevante, criar dossier curto registrando escopo e que não foram usados fatos atuais sem fonte.

## 7. Separar fato, inferência e opinião

- **Fato:** algo confirmado por fonte adequada.
- **Inferência:** conclusão lógica baseada em fatos, mas não declarada diretamente pela fonte.
- **Opinião:** interpretação editorial, preferência ou julgamento do canal.

Exemplo:

- Fato: “A ferramenta X lançou a versão Y em determinada data.”
- Inferência: “Isso indica foco maior em usuários avançados.”
- Opinião: “Para iniciantes, essa mudança pode ser confusa.”

Na narração, sinalizar inferência e opinião: “isso sugere”, “a nossa leitura é”, “no teste deste canal”. Não atribuir intenção à empresa sem declaração verificável.

## 8. Regras para vídeos de tecnologia

Priorizar:

- docs oficiais;
- changelogs;
- releases;
- repositórios GitHub oficiais;
- testes próprios reproduzíveis;
- prints e evidências visuais;
- comparação honesta por cenário;
- datas concretas;
- versões específicas.

Evitar:

- dizer “o melhor” sem critério e escopo;
- comparar ferramentas sem explicar cenário, hardware, versão e objetivo;
- usar benchmark sem fonte, metodologia e data;
- falar de preço sem data, moeda, região e plano;
- declarar segurança sem evidência apropriada;
- tratar rumor como fato;
- transformar opinião de fórum em verdade;
- confundir recurso anunciado, experimental e disponível.

Mostrar na tela a versão, a fonte ou o teste quando isso ajudar a verificação. Não usar print antigo para sustentar estado atual.

## 9. Conflitos e incerteza

Quando fontes divergirem:

1. Conferir se tratam da mesma versão, região e data.
2. Priorizar fonte primária dentro do escopo correto.
3. Registrar o conflito no dossier e ledger.
4. Explicar no vídeo apenas se o conflito for relevante.
5. Reduzir confiança ou remover se não puder resolver.

Não esconder incerteza para deixar a história mais limpa. Transformar a incerteza em contexto, não em suspense falso.

## 10. Monetização e conteúdo autêntico

Verificar se o vídeo contém análise própria, contexto, comentário, comparação, transformação visual, valor educacional ou de entretenimento, identidade e edição intencional.

Evitar vídeo apenas resumido, stock aleatório, reupload disfarçado, scripts iguais, thumbnails clonadas, narração genérica, pouca modificação visual e conteúdo repetitivo.

Não prometer monetização garantida. Políticas variam e mudam; revisar a política atual da plataforma antes de publicar. Pesquisa e fontes não substituem autoria: acrescentar perspectiva, estrutura e criação visual própria.

## 11. Disclosure de IA

Quando o vídeo usar conteúdo realista gerado ou alterado por IA de forma significativa, avaliar se a plataforma exige declaração. Revisar a política atual imediatamente antes de publicar.

Usar IA para roteiro, ideias, legenda, organização, melhoria de áudio ou edição não é necessariamente igual a criar mídia realista enganosa. Mesmo assim:

- não presumir isenção universal;
- considerar contexto, realismo, impacto e possibilidade de confusão;
- manter registro do que foi gerado ou alterado;
- declarar quando exigido ou quando a transparência for material para o público;
- não usar IA para fabricar evidência, fala, evento ou pessoa real sem contexto e autorização adequados.

## 12. GitHub público e iniciantes

Escrever arquivos para que uma pessoa sem experiência em prompts consiga acompanhar:

- fornecer exemplos completos e copiáveis;
- fornecer anti-exemplos e explicar o erro;
- usar termos simples antes do jargão;
- comentar decisões em `editor_notes.reason`, dossier e ledger;
- incluir checklist antes do render;
- avisar sobre direitos autorais;
- não usar conteúdo sem permissão;
- não prometer monetização garantida;
- deixar placeholders claramente marcados;
- nunca apresentar URL ilustrativa como fonte real.

Não exigir que o usuário formule “o prompt perfeito”. Ler arquivos existentes, criar rascunhos explícitos e apontar somente as lacunas que mudam materialmente o resultado.

## 13. Checklist obrigatório antes de criar vídeo

- [ ] Li `project/channel/brand_bible.json`?
- [ ] Li `project/video_brief.json`?
- [ ] Pesquisei fontes confiáveis?
- [ ] Criei `project/research/research_dossier.md`?
- [ ] Criei `project/research/claims_ledger.json`?
- [ ] Separei fatos, inferências e opiniões?
- [ ] Removi afirmações sem fonte?
- [ ] O vídeo tem valor próprio?
- [ ] O vídeo evita aparência de produção em massa?
- [ ] As cenas têm função narrativa?
- [ ] As legendas estão sincronizáveis?
- [ ] A edição combina com a identidade do canal?
- [ ] O resultado parece obra dirigida, não template automático?

Não iniciar render enquanto houver resposta “não” sem justificativa documentada.

