# Persona Evidence

[![CI](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml/badge.svg)](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-1446a0)](pyproject.toml)
[![Generative AI](https://img.shields.io/badge/generative%20AI-multi--model-1446a0)](docs/insights.md)
[![License](https://img.shields.io/badge/license-MIT-1446a0)](LICENSE)

[Português](README.pt-BR.md) · [Platform](https://emanuel-elias.github.io/persona-evidence/) · [Documentation](https://emanuel-elias.github.io/persona-evidence/docs/)

**A platform to analyze research on the simulation of people and personas with AI.** It brings together 20 studies that compared AI answers with answers of real people, crosses their results with language models, and shows the source of every statement.

![Persona Evidence](docs/_static/page.png)

| On the platform | What you find |
|---|---|
| Home | A chat bar to ask about synthetic personas and the studies |
| About | What a synthetic persona is, how it works and what it does not do |
| Synthesis | What the studies agree and disagree on, one sentence per study |
| Studies | A record of each one, with numbers and a link to the original, and how many worked for each use |
| Practical uses of personas | Products, packaging, marketing, internet ads, pharmacy, medicine and finance, with real examples |
| Challenges | What the studies say is still to be solved |

## Nothing without a source

```mermaid
flowchart LR
  A[Study records] --> B[Analyst LLM<br>proposes a synthesis]
  B --> C{Code<br>do the study and the number exist?}
  C -- no --> X[Dropped]
  C -- yes --> D[Checker LLM<br>another model family]
  D -- not confirmed --> X
  D -- confirmed --> E[Translator LLM]
  E --> F[Platform]
```

- Each sentence is tied to **one** study, and each number must be in the record of that same study.
- In the conversation, each answer has the **link to the article** and, when the abstract is public, an **original excerpt**. Sentences without a valid source are removed before they appear.
- Nobody types the excerpts: `pev excerpts` gets them from arXiv, OpenAlex and Crossref.
- `pev verify` compares the numbers of the records with the abstracts on arXiv.
- `pev eval-checker` measures the checker with 24 statements, half of them false.

## Everything runs on GitHub Pages

There is no server and no paid key:

| Part | How it works |
|---|---|
| Search and filters | In the page itself |
| Conversation without AI | Finds the articles and shows what they say, with excerpt and link |
| Conversation with AI | The visitor turns it on, and **Qwen3.5 2B** runs in their browser with [WebLLM](https://github.com/mlc-ai/web-llm) |

**Answers are better with the AI on.** It interprets the question and brings several studies together in one answer. Without it, the page only searches for words.

To turn it on: open the page in Chrome or Edge, click **Ask a question** and then **Turn on the AI in this browser**, and wait for 100%. See the [full guide](docs/ai.md).

The first time, the AI downloads more than 1 GB, which stays saved in the browser. It needs WebGPU, as in an updated Chrome or Edge on a computer. The questions do not leave the visitor's computer.

## Publish your copy

1. Create a public repository called `persona-evidence` and push this folder.
2. In **Settings → Pages → Source**, choose **GitHub Actions**.
3. In **Actions → Pages**, click **Run workflow**.

The page opens at `https://YOUR-USER.github.io/persona-evidence/` and the documentation at `/docs/`. After that, each push updates both.

## Run it on your computer

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pev serve                 # http://localhost:8020
```

With [Ollama](https://ollama.com/download) on, the local page uses it in the conversation, and you can write a new synthesis:

```bash
ollama pull qwen3.5:4b && ollama pull llama3.2:3b
pev eval-checker          # can the checker notice false statements?
pev insights              # write a synthesis with the local models
pev ask "Does it work with Brazilian data?"
```

Keep it up to date:

```bash
pev update --list         # new papers on arXiv and OpenAlex
pev check                 # studies that have a newer version
pev update                # draft records, for you to correct and accept
```

## Current state

- The records and the first synthesis were written by Claude Opus 5.6 from the abstracts and, in part of the studies, from the article. Each record says what was read. **No person has reviewed them yet.**
- The results with local models have not been measured yet.
- The numbers of the examples come from the pages listed as the source. This project did not verify them.
- The AI in the browser was tested with a simulated model, not yet with the real one.
- The articles were selected. **This project is not a systematic literature review.**

## How it is organized

| Path | Content |
|---|---|
| `studies/` | One YAML file per study |
| `insights/` | The synthesis of each model |
| `evals/` | Statements that test the checker |
| `guide.yaml` | The explanation of personas, with sources |
| `uses.yaml`, `challenges.yaml` | Names of the uses and challenges |
| `src/persona_evidence/` | The code |
| `docs/` | Documentation in English and Portuguese |

Code and records: MIT. The papers belong to their authors, and only links and short summaries are stored here.
