# Conversar com a IA

**As respostas são melhores com a IA ligada.** Sem ela, a página só busca por palavras.

| | Sem IA | Com IA |
|---|---|---|
| Como encontra | Palavras da pergunta | Usa a mesma busca e depois interpreta a pergunta |
| O que você recebe | Textos prontos, um por resultado | Uma resposta escrita para a sua pergunta |
| Vários estudos | Você lê e compara | Ela reúne em uma só resposta |
| "E no Brasil?" | Busca só essas palavras | Considera as perguntas anteriores |
| Trecho e link do artigo | Sim | Sim |
| Tempo | Na hora | Depende da sua placa de vídeo |

A comparação descreve como cada opção funciona. A qualidade das respostas ainda não foi medida. O modelo pode errar: abra a fonte antes de citar.

## Ligar no navegador

Não precisa instalar nada nem criar conta.

1. Abra a [plataforma](https://emanuel-elias.github.io/persona-evidence/) no navegador de sua preferência (Chrome, Edge, Opera, Brave ou Firefox), atualizado e em um computador. Particularmente, eu prefiro o Brave.
2. Clique em **Conversar**.
3. Clique em **Ligar a IA neste navegador**.
4. Espere chegar a 100%. Na primeira vez, baixa mais de 1 GB. Depois, o modelo fica guardado no navegador.
5. Escreva a pergunta. Abaixo da caixa aparece **Respondido pelo Qwen3.5 2B**.

A IA roda no seu computador, e as perguntas não saem dele. Ela usa cerca de 2,2 GB da memória da placa de vídeo.

## Usar um modelo maior com o Ollama

Com o projeto instalado no seu computador, você pode usar um modelo maior que o do navegador:

```bash
ollama pull qwen3.5:4b
pev serve
```

Abra <http://localhost:8020>. Se o Ollama estiver ligado, a conversa já usa a IA, sem clicar em nada.

## Como perguntar

- Faça uma pergunta por vez: "Qual foi o erro em anúncios na internet?"
- Diga o assunto: produto, embalagem, anúncio, farmácia, medicina, eleição ou Brasil.
- Continue a conversa: "E em produtos novos?"

A IA responde só com os artigos deste projeto. Se eles não tratam do assunto, ela não deve responder.

## Se não funcionar

| O que aparece | O que fazer |
|---|---|
| Este navegador não consegue rodar a IA | Atualize o navegador. No Linux, o Firefox ainda não liga o WebGPU por padrão. Com placa NVIDIA no Linux, use o Chrome 147 ou mais novo. No Brave, desligue o Shields nesta página e tente de novo |
| Não foi possível carregar a IA | Confira a internet e o espaço em disco, feche outros programas que usam a placa de vídeo e tente de novo |
| A resposta demora | Feche outros programas que usam a placa de vídeo, ou use o Ollama |
| Você está no celular | Use um computador. A busca sem IA funciona no celular |

Para ver se o navegador está pronto, abra `chrome://gpu` e procure a linha **WebGPU**. No Firefox, abra `about:support` e procure **WebGPU Default Adapter**.
