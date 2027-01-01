# Persona Evidence

[![CI](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml/badge.svg)](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-1446a0)](pyproject.toml)
[![Generative AI](https://img.shields.io/badge/generative%20AI-multi--model-1446a0)](docs/insights.md)
[![License](https://img.shields.io/badge/license-MIT-1446a0)](LICENSE)

[English](README.md) · [Plataforma](https://emanuel-elias.github.io/persona-evidence/) · [Documentação](https://emanuel-elias.github.io/persona-evidence/docs/pt/)

**Plataforma de análise de pesquisas sobre simulação de pessoas e personas com IA.** Reúne 20 estudos que compararam respostas de IA com respostas de pessoas reais, cruza os resultados com modelos de linguagem e mostra a fonte de cada afirmação.

![Persona Evidence](docs/_static/page.pt.png)

| Na plataforma | O que você encontra |
|---|---|
| Início | Uma barra de conversa para perguntar sobre personas sintéticas e os estudos |
| Sobre | O que é uma persona sintética, como funciona e o que ela não faz |
| Síntese | Em que os estudos concordam e discordam, uma frase por estudo |
| Estudos | A ficha de cada um, com números e link para o original, e quantos funcionaram em cada uso |
| Aplicações práticas de personas | Produtos, embalagem, marketing, anúncios na internet, farmácia, medicina e finanças, com exemplos reais |
| Desafios | O que os estudos dizem que ainda falta resolver |

## Nada sem fonte

```mermaid
flowchart LR
  A[Fichas dos estudos] --> B[LLM analista<br>propõe uma síntese]
  B --> C{Código<br>o estudo e o número existem?}
  C -- não --> X[Descartado]
  C -- sim --> D[LLM verificador<br>de outra família]
  D -- não confirmado --> X
  D -- confirmado --> E[LLM tradutor]
  E --> F[Plataforma]
```

- Cada frase é ligada a **um** estudo, e cada número precisa estar na ficha desse mesmo estudo.
- Na conversa, cada resposta traz o **link do artigo** e, quando o resumo é público, um **trecho original**. Frases sem fonte válida são removidas antes de aparecer.
- Ninguém digita os trechos: o `pev excerpts` busca no arXiv, no OpenAlex e no Crossref.
- O `pev verify` compara os números das fichas com os resumos no arXiv.
- O `pev eval-checker` mede o verificador com 24 frases, metade falsa.

## Tudo funciona no GitHub Pages

Não há servidor nem chave paga:

| Parte | Como funciona |
|---|---|
| Buscas e filtros | Na própria página |
| Conversa sem IA | Encontra os artigos e mostra o que eles dizem, com trecho e link |
| Conversa com IA | O visitante liga, e o **Qwen3.5 2B** roda no navegador dele com o [WebLLM](https://github.com/mlc-ai/web-llm) |

**As respostas são melhores com a IA ligada.** Ela interpreta a pergunta e reúne vários estudos em uma só resposta. Sem ela, a página só busca por palavras.

Para ligar: abra a página no Chrome ou no Edge, clique em **Conversar**, depois em **Ligar a IA neste navegador**, e espere chegar a 100%. Veja o [guia completo](docs/pt/ai.md).

Na primeira vez, a IA baixa mais de 1 GB, que fica guardado no navegador. Ela precisa de WebGPU, como no Chrome ou no Edge atualizado em um computador. As perguntas não saem do computador do visitante.

## Como publicar a sua cópia

1. Crie um repositório público chamado `persona-evidence` e envie esta pasta.
2. Em **Settings → Pages → Source**, escolha **GitHub Actions**.
3. Em **Actions → Pages**, clique em **Run workflow**.

A página abre em `https://SEU-USUARIO.github.io/persona-evidence/` e a documentação em `/docs/`. Depois disso, cada envio atualiza as duas.

## Como rodar no seu computador

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pev serve                 # http://localhost:8020
```

Com o [Ollama](https://ollama.com/download) ligado, a página local usa ele na conversa, e você pode escrever uma síntese nova:

```bash
ollama pull qwen3.5:4b && ollama pull llama3.2:3b
pev eval-checker          # o verificador percebe frases falsas?
pev insights              # escreve uma síntese com os modelos locais
pev ask "Funciona com dados do Brasil?"
```

Para manter atualizado:

```bash
pev update --list         # trabalhos novos no arXiv e no OpenAlex
pev check                 # estudos que têm versão mais nova
pev update                # rascunha fichas, para você corrigir e aceitar
```

## Estado atual

- As fichas e a primeira síntese foram escritas pelo Claude Opus 5.6 a partir dos resumos e, em parte dos estudos, do artigo. Cada ficha diz o que foi lido. **Nenhuma pessoa revisou ainda.**
- Os resultados com modelos locais ainda não foram medidos.
- Os números dos exemplos vêm das páginas indicadas como fonte. Este projeto não os verificou.
- A IA no navegador foi testada com um modelo simulado, e ainda não com o de verdade.
- Os artigos foram selecionados. **Este projeto não é uma revisão sistemática de literatura.**

## Como está organizado

| Caminho | Conteúdo |
|---|---|
| `studies/` | Um arquivo YAML por estudo |
| `insights/` | A síntese de cada modelo |
| `evals/` | Frases que testam o verificador |
| `guide.yaml` | A explicação das personas, com as fontes |
| `uses.yaml`, `challenges.yaml` | Nomes dos usos e dos desafios |
| `src/persona_evidence/` | O código |
| `docs/` | Documentação em inglês e português |

Código e fichas: MIT. Os artigos são dos autores, e aqui ficam só os links e resumos curtos.
