# Persona Evidence

[![CI](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml/badge.svg)](https://github.com/emanuel-elias/persona-evidence/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.11%2B-1446a0)](pyproject.toml)
[![Generative AI](https://img.shields.io/badge/generative%20AI-multi--model-1446a0)](docs/insights.md)
[![License](https://img.shields.io/badge/license-MIT-1446a0)](LICENSE)

[English](README.md) · [Plataforma](https://emanuel-elias.github.io/persona-evidence/) · [Documentação](https://emanuel-elias.github.io/persona-evidence/docs/pt/)

**Plataforma de análise de pesquisas sobre simulação de pessoas e personas com IA.** Reúne 20 estudos que compararam respostas de IA com respostas de pessoas reais, cruza os resultados com modelos de linguagem e mostra a fonte de cada afirmação.

![Persona Evidence](docs/_static/page.pt.png)

## Objetivo

O objetivo é **democratizar o uso de soluções de IA na simulação de pessoas e organizações**: explicar em linguagem simples o que já foi testado, o que funcionou e o que não funcionou, para que qualquer pessoa ou equipe possa decidir quando usar.

O potencial está em errar cedo e barato: treinar equipes, melhorar textos e serviços e descartar ideias fracas **antes** de gastar com pesquisa, produção ou campanha. A decisão final continua com pessoas reais.

## Aplicações práticas

| Área | O que dá para testar antes | O que já foi observado |
|---|---|---|
| **Formação de médicos** | O estudante entrevista um paciente simulado e treina o diagnóstico | Com retorno da IA, a nota de raciocínio clínico foi de 3,28 para 3,60, de 5. Sem retorno, não melhorou. Foram 21 estudantes. [Brügge et al. (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11605890) |
| **Serviços de saúde** | Se pacientes diferentes entendem um resumo de alta ou uma orientação | Os autores recomendam como triagem, junto com a avaliação de pessoas. [Ma et al. (2026)](https://www.jmir.org/2026/1/e89003) |
| **Saúde pública** | Como cada mensagem muda a hesitação em vacinar | Erro médio de 2,82% na melhor simulação. Dois modelos começaram a mais de 20% da taxa real. [Hou et al. (2025)](https://arxiv.org/pdf/2503.09639) |
| **Farmácia e medicamentos** | Clareza da bula, motivos para parar o tratamento e lembretes | Uma rede de farmácias estudou o tema com dados de 400.000 pessoas. A reportagem não diz o resultado. [Muppidi (The New York Times, 2026)](https://www.thestar.com.my/tech/tech-news/2026/07/31/to-know-what-your-customers-think-just-ask-their-ai-twins) |
| **Embalagem** | Quais versões levar para a pesquisa com pessoas | Comparação de notas da IA e de pessoas em 80 embalagens. Indicada para a primeira seleção. [Zhong et al. (2026)](https://dl.acm.org/doi/full/10.1145/3844212.3844265) |
| **Produtos** | Quais ideias merecem uma pesquisa real | Chegou a 90% da confiabilidade de repetir a pesquisa com pessoas. [Maier, Aslak, Fiaschi et al. (2025)](https://arxiv.org/abs/2510.08338) |
| **Testes A/B** | Qual versão de uma página deve vencer | Acertou o lado vencedor em 78% de 40 testes reais. [Benomar, Perelli, Łajewska e Mansour (2026)](https://arxiv.org/pdf/2609.01038) |
| **UX** | Roteiros, hipóteses e primeiras entrevistas | Concordou com as pessoas no termo mais comum, mas variou muito menos. [Banawa (Nielsen Norman Group, 2026)](https://www.nngroup.com/articles/synthetic-users-vs-human-respondents/) |
| **Anúncios e marca** | Quais anúncios e imagens recebem a verba | Erro de 27,9% nos cliques de um produto já testado, e de 461% em um produto novo. [Choi, Lee, Seo, Lee e Choi (2026)](https://arxiv.org/pdf/2612.27857) |
| **Organizações** | Como funcionários podem responder a uma pesquisa interna | Acertou a direção das relações, mas métodos estatísticos sem IA foram iguais ou melhores. [Lukauskas e Šarkauskaitė (2026)](https://arxiv.org/abs/2608.14606) |
| **Finanças** | Pesquisas grandes com investidores | Uma pesquisa com 3.600 pessoas, que leva seis meses, foi recriada em um dia. Relato da empresa. [Babcic, Hamaloglu e Munshi (EY, 2025)](https://www.ey.com/en_cv/insights/wealth-asset-management/how-ai-simulation-accelerates-growth-in-wealth-and-asset-management) |
| **Opinião pública** | O que grupos da população podem pensar | Com adultos do Brasil, do Chile e da França, nenhuma condição reproduziu bem as respostas. [Fuentes-Jofre e Candia (2026)](https://arxiv.org/abs/2611.28383) |

As personas simulam **respostas e opiniões, não o efeito de um remédio no corpo**. Elas não substituem ensaio clínico, diagnóstico nem testes farmacológicos. Podem ajudar no que está em volta: clareza dos textos, dúvidas dos pacientes e treino das equipes. Veja mais em [Objetivo e aplicações](docs/pt/applications.md).

## O que há na plataforma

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
git clone https://github.com/emanuel-elias/persona-evidence.git
cd persona-evidence
./install.sh              # cria o .venv e instala tudo
.venv/bin/pev serve       # http://localhost:8020
```

| Opção | O que inclui |
|---|---|
| `./install.sh --ai` | Baixa o modelo para o [Ollama](https://ollama.com/download), que precisa estar instalado |
| `./install.sh --dev` | As ferramentas para testar e criar a documentação |

Precisa do Python 3.11 ou mais novo, no Linux ou no macOS. Para instalar à mão, use `pip install -r requirements.txt` e depois `pip install -e .`. Para os comandos abaixo, rode antes `source .venv/bin/activate`.

Ou com Docker, sem instalar o Python:

```bash
docker compose up --build                 # página e busca
docker compose --profile ai up --build    # também a IA, com o Ollama
```

Na primeira vez com a IA, o Ollama e o modelo são baixados. Veja [Docker](docs/pt/docker.md) para usar uma placa de vídeo NVIDIA.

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

- Os números dos exemplos vêm das páginas indicadas como fonte. Este projeto não os verificou.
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
