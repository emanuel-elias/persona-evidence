# Persona Evidence

[![CI](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml/badge.svg)](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-1446a0)](pyproject.toml)
[![Generative AI](https://img.shields.io/badge/generative%20AI-multi--model-1446a0)](docs/insights.md)
[![License](https://img.shields.io/badge/license-MIT-1446a0)](LICENSE)

[Português](README.pt-BR.md) · [Platform](https://emanuel-elias.github.io/persona-evidence/) · [Documentation](https://emanuel-elias.github.io/persona-evidence/docs/)

**A platform to analyze research on the simulation of people and personas with AI.** It brings together 20 studies that compared AI answers with answers of real people, crosses their results with language models, and shows the source of every statement.

![Persona Evidence](docs/_static/page.png)

## Goal

The goal is to **democratize the use of AI solutions to simulate people and organizations**: to explain in simple language what has been tested, what worked and what did not, so that any person or team can decide when to use it.

The potential is to fail early and cheaply: train teams, improve texts and services and drop weak ideas **before** spending on research, production or a campaign. The final decision stays with real people.

## Practical applications

| Area | What can be tested first | What has been observed |
|---|---|---|
| **Medical training** | The student interviews a simulated patient and practices diagnosis | With feedback from the AI, the clinical reasoning score went from 3.28 to 3.60, out of 5. Without feedback, it did not improve. There were 21 students. [Brügge et al. (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11605890) |
| **Health services** | Whether different patients understand a discharge summary or an instruction | The authors recommend it for screening, together with evaluation by people. [Ma et al. (2026)](https://www.jmir.org/2026/1/e89003) |
| **Public health** | How each message changes vaccine hesitancy | Average error of 2.82% in the best simulation. Two models started more than 20% away from the real rate. [Hou et al. (2025)](https://arxiv.org/pdf/2503.09639) |
| **Pharmacy and medicines** | Clarity of the leaflet, reasons to stop a treatment, and reminders | A pharmacy chain studied the subject with data from 400,000 people. The article does not give the result. [Muppidi (The New York Times, 2026)](https://www.thestar.com.my/tech/tech-news/2026/07/31/to-know-what-your-customers-think-just-ask-their-ai-twins) |
| **Packaging** | Which versions to take to research with people | Comparison of AI and human ratings of 80 packages. Recommended for the first selection. [Zhong et al. (2026)](https://dl.acm.org/doi/full/10.1145/3844212.3844265) |
| **Products** | Which ideas deserve real research | Reached 90% of the reliability of repeating the survey with people. [Maier, Aslak, Fiaschi et al. (2025)](https://arxiv.org/abs/2510.08338) |
| **A/B tests** | Which version of a page should win | Got the winning side right in 78% of 40 real tests. [Benomar, Perelli, Łajewska and Mansour (2026)](https://arxiv.org/pdf/2609.01038) |
| **UX** | Scripts, hypotheses and first interviews | Agreed with people on the most common term, but varied much less. [Banawa (Nielsen Norman Group, 2026)](https://www.nngroup.com/articles/synthetic-users-vs-human-respondents/) |
| **Ads and brand** | Which ads and images receive the budget | Error of 27.9% in the clicks of a product already tested, and 461% in a new product. [Choi, Lee, Seo, Lee and Choi (2026)](https://arxiv.org/pdf/2612.27857) |
| **Organizations** | How employees may answer an internal survey | Got the direction of the relations right, but statistical methods without AI were equal or better. [Lukauskas and Šarkauskaitė (2026)](https://arxiv.org/abs/2608.14606) |
| **Finance** | Large surveys with investors | A survey of 3,600 people, which takes six months, was recreated in one day. Reported by the company. [Babcic, Hamaloglu and Munshi (EY, 2025)](https://www.ey.com/en_cv/insights/wealth-asset-management/how-ai-simulation-accelerates-growth-in-wealth-and-asset-management) |
| **Public opinion** | What groups of the population may think | With adults from Brazil, Chile and France, no condition reproduced the answers well. [Fuentes-Jofre and Candia (2026)](https://arxiv.org/abs/2611.28383) |

Personas simulate **answers and opinions, not the effect of a medicine on the body**. They do not replace clinical trials, diagnosis or pharmacological tests. They may help with what is around them: clear texts, patients' questions and staff training. See more in [Goal and applications](docs/applications.md).

## What is on the platform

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
git clone https://github.com/emanuel-elias/persona-evidence.git
cd persona-evidence
./install.sh              # creates .venv and installs everything
.venv/bin/pev serve       # http://localhost:8020
```

| Option | What it adds |
|---|---|
| `./install.sh --ai` | Downloads the model for [Ollama](https://ollama.com/download), which must be installed |
| `./install.sh --dev` | The tools to test and to build the documentation |

It needs Python 3.11 or newer, on Linux or macOS. To install by hand, use `pip install -r requirements.txt` and then `pip install -e .`. For the commands below, first run `source .venv/bin/activate`.

Or with Docker, without installing Python:

```bash
docker compose up --build                 # page and search
docker compose --profile ai up --build    # also the AI, with Ollama
```

The first time with the AI downloads Ollama and the model. See [Docker](docs/docker.md) to use an NVIDIA graphics card.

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

- The numbers of the examples come from the pages listed as the source. This project did not verify them.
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
