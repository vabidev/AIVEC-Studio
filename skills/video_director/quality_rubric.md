# Rubrica de qualidade do plano de vídeo

Pontuar cada critério de 0 a 10. Calcular a média simples, mas aplicar também os bloqueios no fim. Em “risco de conteúdo em massa”, nota alta significa **baixo risco**.

## Índice

1. Gancho
2. Clareza
3. Ritmo
4. Variação visual
5. Narração
6. Legendas
7. Áudio
8. Edição transformativa
9. Originalidade
10. Baixo risco de conteúdo em massa
11. Interpretação e bloqueios

## 1. Gancho

- 0–2: introdução burocrática ou clickbait sem entrega.
- 3–4: tema compreensível, mas sem tensão ou especificidade.
- 5–6: promessa clara; prova demora ou é fraca.
- 7–8: promessa específica e primeira evidência rápida.
- 9–10: imagem/frase memorável, lacuna honesta e payoff iniciado imediatamente.

Perguntar: o espectador entende por que continuar sem receber ordem para continuar?

## 2. Clareza

- 0–2: tese ausente; sequência confusa.
- 3–4: assunto identificável, mas relações pouco explicadas.
- 5–6: progressão funcional com alguns saltos.
- 7–8: cada bloco tem função e transições lógicas.
- 9–10: complexidade convertida em progressão simples sem perder nuance.

## 3. Ritmo

- 0–2: plano morto ou frenético.
- 3–4: velocidade constante e cansativa.
- 5–6: alguma variação, mas quebras previsíveis.
- 7–8: contraste entre aceleração, prova, pausa e conclusão.
- 9–10: ritmo serve emoção e compreensão; nenhuma cena parece longa ou apressada sem motivo.

## 4. Variação visual

- 0–2: slideshow com preset único.
- 3–4: assets mudam, composição não.
- 5–6: alguns tipos visuais diferentes, nem sempre funcionais.
- 7–8: evidência, comparação, detalhe, texto e respiro bem distribuídos.
- 9–10: cada estratégia visual acrescenta informação e forma linguagem própria.

## 5. Qualidade da narração

- 0–2: texto escrito, robótico, genérico ou cheio de exagero.
- 3–4: compreensível, mas longo e uniforme.
- 5–6: oral e funcional; poucas frases memoráveis.
- 7–8: natural, segmentada, variada e precisa.
- 9–10: voz distinta, ritmo oral excelente e pausas que ampliam significado.

## 6. Legendas

- 0–2: parágrafos, dessincronização ou obstrução do quadro.
- 3–4: legíveis, mas longas ou com destaque excessivo.
- 5–6: funcionais e sincronizadas.
- 7–8: curtas, bem quebradas e hierarquizadas.
- 9–10: reduzem esforço, preservam o visual e reforçam exatamente a palavra necessária.

## 7. Áudio

- 0–2: voz encoberta, clipping, SFX constante ou trilha incoerente.
- 3–4: voz audível, mas mix cansativa.
- 5–6: mix confortável e previsível.
- 7–8: música, silêncio e SFX apoiam mudanças reais.
- 9–10: desenho sonoro sutil, expressivo e inseparável da direção.

## 8. Edição transformativa

- 0–2: reupload, compilação ou resumo superficial.
- 3–4: comentário mínimo e dependência alta de terceiros.
- 5–6: contexto ou explicação própria suficiente.
- 7–8: análise, ensino, comparação ou organização substancial.
- 9–10: perspectiva, estrutura e visuais próprios criam obra com valor claramente distinto.

## 9. Originalidade

- 0–2: roteiro e cenas intercambiáveis.
- 3–4: tema específico em template conhecido.
- 5–6: algumas escolhas próprias.
- 7–8: identidade e ângulo reconhecíveis.
- 9–10: combinação memorável de voz, estrutura, prova e linguagem visual.

## 10. Baixo risco de conteúdo em massa

- 0–2: sinais fortes de automação sem revisão.
- 3–4: repetição de roteiro, stock e layout.
- 5–6: vídeo funcional, mas facilmente replicável por troca de assets.
- 7–8: decisões específicas e revisão humana perceptível.
- 9–10: cada cena depende da pesquisa, tese e identidade deste vídeo.

## 11. Interpretação e bloqueios

Calcular:

```text
nota_final = soma_das_10_notas / 10
```

- 0–3: vídeo ruim/genérico; reestruturar.
- 4–6: aceitável, mas sem identidade; revisar antes de publicar.
- 7–8: bom e publicável; polir pontos fracos.
- 9–10: forte, memorável e bem dirigido.

Bloquear render final mesmo com média alta quando:

- gancho promete algo que o vídeo não entrega;
- clareza, narração ou edição transformativa recebe menos de 5;
- existe asset ausente ou direito de uso não resolvido;
- voz está encoberta;
- vídeo depende majoritariamente de material de terceiro sem transformação clara;
- risco de conteúdo em massa recebe menos de 5.

Registrar no plano:

```json
{
  "scores": {
    "hook": 8,
    "clarity": 8,
    "rhythm": 7,
    "visual_variety": 8,
    "narration": 7,
    "captions": 8,
    "audio": 7,
    "transformative_editing": 9,
    "originality": 8,
    "low_mass_content_risk": 8
  },
  "average": 7.8,
  "weakest_point": "A narração ainda usa duas frases longas.",
  "next_revision": "Dividir os segmentos 4 e 7 e criar pausa antes da revelação."
}
```

