# Síntese e conversa

## A síntese

```bash
pev insights --model qwen3.5:4b --checker llama3.2:3b
```

| Passo | Quem | O que faz |
|---|---|---|
| 1 | Analista (LLM) | Lê os estudos de um tema e escreve um título e um fato por estudo |
| 2 | Código | Descarta estudos desconhecidos e números que não estão na ficha daquele estudo |
| 3 | Verificador (LLM) | Lê um fato e **um** estudo por vez, e depois o título |
| 4 | Código | Descarta os fatos não confirmados e exige dois estudos que concordem |
| 5 | Tradutor (LLM) | Escreve a versão em português, e o código confere os números |

O resultado vai para `insights/<modelo>.yaml`. Com mais de um arquivo, a página permite comparar os modelos.

O analista e o verificador devem ser de famílias diferentes, porque um modelo tende a aprovar os próprios erros.

## Dá para confiar no verificador?

```bash
pev eval-checker --model llama3.2:3b
```

O arquivo `evals/checker.yaml` tem 24 frases, metade falsa. O comando mostra quantas verdadeiras foram aceitas e quantas falsas foram recusadas, com intervalos de 95%.

## A conversa

As respostas são melhores com a IA ligada. Veja [como usar](ai.md).

Ela abre pela barra da página inicial ou pelo botão nas outras abas. Cada resposta mostra um trecho original do resumo, quando existe, e o link do artigo.

| Onde a IA roda | Quando |
|---|---|
| No navegador, com o WebLLM | O visitante clica em **Ligar a IA neste navegador**. Funciona no GitHub Pages |
| No Ollama | A página foi aberta com `pev serve` e o Ollama está ligado |
| Em lugar nenhum | A página busca nos artigos e mostra o que eles dizem |

O modelo recebe até seis fichas, no idioma da pergunta, e precisa citá-las. O código remove frases sem fonte válida, ou com um número que não está nela. Se o modelo escreve errado o nome da fonte, o código procura a ficha que tem pelo menos 60% das palavras da frase. Se nenhuma tem, a frase sai. As perguntas anteriores são enviadas, para que "e no Brasil?" faça sentido, mas as **respostas** anteriores não, para um erro nunca virar fonte.

## Os trechos originais

```bash
pev excerpts
```

O comando busca os resumos no arXiv, no OpenAlex e no Crossref e salva em `excerpts.json`. A página mostra a frase mais próxima de cada afirmação. Os resumos do arXiv são de uso livre (CC0). De outras editoras, só uma frase é guardada, como citação. Fontes sem resumo público mostram só o link.

## Limites

- O código confere se o estudo e o número existem. Só o verificador, ou uma pessoa, pode julgar o sentido da frase.
- A síntese que vem com o projeto foi escrita pelo Claude Opus 5.6 e conferida só por código.
