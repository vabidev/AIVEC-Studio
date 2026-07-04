# Channel Brand Bible e Video Brief

Usar este protocolo antes de criar roteiro, cenas ou assets. Ele resolve duas perguntas diferentes:

- `project/channel/brand_bible.json`: **quem é o canal em todos os vídeos?**
- `project/video_brief.json`: **o que este vídeo específico precisa fazer?**

## Índice

1. Regra de entrada
2. Channel Brand Bible
3. Campos obrigatórios da Brand Bible
4. Consistência sem template rígido
5. Video Brief
6. Campos obrigatórios do brief
7. Resolver conflitos
8. Fluxo para iniciantes
9. Anti-exemplos

## 1. Regra de entrada

Ler os dois arquivos antes de editar `roteiro.txt`, `scenes.json`, `narration_segments.json`, estilos ou assets.

Se `brand_bible.json` não existir:

1. Copiar a estrutura de [examples/brand_bible.json](examples/brand_bible.json).
2. Preencher apenas o que estiver confirmado.
3. Marcar suposições para revisão do usuário.
4. Não inventar temas proibidos, promessa, público ou posição editorial.
5. Solicitar confirmação antes de consolidar identidade sensível ou restritiva.

Se `video_brief.json` não existir:

1. Copiar [examples/video_brief.json](examples/video_brief.json).
2. Extrair do pedido tudo que estiver explícito.
3. Fazer suposições conservadoras e identificá-las.
4. Não começar a decupagem enquanto promessa, público, formato e contribuição original estiverem vagos.

## 2. Channel Brand Bible

Manter `project/channel/brand_bible.json` como fonte de verdade editorial do canal. Atualizá-lo deliberadamente, não a cada vídeo. Ler antes de qualquer criação.

Usar a Brand Bible para decidir:

- se o tema pertence ao canal;
- quanto contexto fornecer;
- como o canal fala e brinca;
- quais provas e ressalvas o público espera;
- como fonte, cor, legenda e thumbnail criam reconhecimento;
- que ritmo e tipos de cena combinam com a promessa;
- quais padrões podem se repetir e quais devem variar;
- qual qualidade mínima bloqueia publicação.

## 3. Campos obrigatórios da Brand Bible

### Nome do canal

Registrar o nome público exato. Não criar variações em títulos, cartões ou créditos sem necessidade.

### Promessa do canal

Escrever o valor recorrente entregue. Preferir “testar ferramentas com contexto e limitações” a “conteúdo incrível de tecnologia”.

### Público-alvo

Definir perfil, conhecimento prévio, necessidades e limitações. Evitar “todo mundo”.

### Tom de voz

Usar adjetivos operacionais: direto, cuidadoso, curioso, técnico, caloroso. Explicar como isso altera frase, ritmo e escolha de palavras.

### Tipo de humor

Definir estilo, intensidade e limites. Humor não deve humilhar iniciantes, interromper tema sensível nem substituir argumento.

### Profundidade técnica

Usar escala explícita. Definir quando explicar jargão, quando mostrar código e quando resumir detalhes.

### Temas permitidos e proibidos

Listar escopo e limites editoriais. Não interpretar ausência como permissão automática para tema de alto risco.

### Identidade visual

Definir paleta, fontes, hierarquia, margens, usos de acento e elementos a evitar. Descrever princípios de composição, não apenas hexadecimais.

### Estilo de legenda

Definir posição, comprimento, destaque, caixa, contraste e regra para telas com muito texto.

### Estilo de thumbnail

Definir promessa visual, quantidade máxima de texto, contraste, tipo de evidência e proibições de clickbait.

### Ritmo de edição

Definir cadência padrão, momentos de aceleração, respiro, uso de silêncio e proporção esperada de cortes secos.

### Tipos de cena recorrentes

Criar quadros com função, como teste, limitação, comparação ou “para quem serve”. Não transformá-los em vinheta obrigatória.

### Bordões ou quadros fixos

Definir contexto e frequência máxima. Não inserir bordão se ele interromper a cena ou soar automático.

### Regras anti-repetição

Exigir variação entre vídeos: ganchos, ordem de blocos, composições, movimentos, thumbnails e posição dos quadros.

### Padrão mínimo de qualidade

Definir nota mínima, verificações obrigatórias e critérios que bloqueiam publicação.

### Diferencial

Completar: “Este canal é diferente porque...”. Exigir algo observável no vídeo, não “qualidade e autenticidade”.

## 4. Consistência sem template rígido

Identidade visual não significa repetir a mesma composição, duração ou sequência.

Manter constantes:

- voz editorial;
- padrão de evidência;
- família tipográfica;
- paleta e lógica de acentos;
- legibilidade;
- critérios de honestidade;
- qualidade mínima.

Variar:

- tipo de gancho;
- estrutura narrativa;
- enquadramento;
- densidade de texto;
- ritmo;
- ordem dos quadros recorrentes;
- uso de movimento e silêncio;
- composição de thumbnail.

Aplicar: **repetir princípios; variar soluções**.

## 5. Video Brief

Criar `project/video_brief.json` para cada vídeo. Tratar o brief como contrato entre pedido, pesquisa, direção e render.

O brief deve impedir três falhas:

1. vídeo correto para o tema, mas errado para o canal;
2. vídeo cheio de fatos, mas sem promessa;
3. vídeo visualmente polido, mas sem contribuição original.

## 6. Campos obrigatórios do brief

- tema: recorte específico, não categoria ampla;
- objetivo: mudança de entendimento ou ação esperada;
- público: segmento deste vídeo, que pode ser menor que o do canal;
- promessa: entrega verificável;
- duração aproximada: referência de escopo, não obrigação de enchimento;
- formato: longo, Short, análise, tutorial, mini documentário ou outro descrito;
- tom desejado: compatível com a Brand Bible;
- fontes obrigatórias: documentos, pessoas, testes ou materiais que não podem ser ignorados;
- restrições: legais, editoriais, técnicas, de escopo ou de linguagem;
- nível de humor: usar escala definida;
- profundidade: usar escala definida;
- chamada principal: ação útil após a entrega, não pedido genérico de engajamento;
- risco de parecer genérico: nível, causa e mitigação;
- contribuição original obrigatória: análise, teste, visual, organização ou interpretação própria.

Consultar o exemplo completo em [examples/video_brief.json](examples/video_brief.json).

## 7. Resolver conflitos

Aplicar a prioridade:

1. segurança, direitos e fatos verificáveis;
2. restrições explícitas do usuário;
3. promessa e temas proibidos da Brand Bible;
4. objetivo e restrições do Video Brief;
5. preferências estilísticas.

Se o brief contrariar a Brand Bible, não escolher silenciosamente. Registrar o conflito e pedir decisão. Exemplo: brief pede humor agressivo; Brand Bible proíbe humilhação.

## 8. Fluxo para iniciantes

1. Copiar os exemplos para os caminhos exigidos.
2. Trocar valores ilustrativos por decisões reais.
3. Ler cada campo em voz alta e remover jargão vago.
4. Conferir se a promessa pode ser mostrada no vídeo.
5. Conferir se existe contribuição original.
6. Só então pesquisar, escrever e dividir cenas.

Não exigir prompt perfeito. Extrair o que for possível do pedido, apresentar lacunas de forma simples e fornecer rascunho editável.

## 9. Anti-exemplos

Brand Bible ruim:

```json
{"channel_name":"Canal Tech","channel_promise":"Trazer conteúdo incrível","target_audience":"todo mundo","visual_identity":"moderna"}
```

Problema: nada orienta decisão nem diferencia o canal.

Brief ruim:

```json
{"video_topic":"IA","objective":"viralizar","promise":"contar tudo","format":"vídeo"}
```

Problema: escopo infinito, promessa impossível, ausência de fonte, restrição e autoria.

