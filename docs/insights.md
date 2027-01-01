# Synthesis and conversation

## The synthesis

```bash
pev insights --model qwen3.5:4b --checker llama3.2:3b
```

| Step | Who | What it does |
|---|---|---|
| 1 | Analyst (LLM) | Reads the studies of a theme and writes a title and one fact per study |
| 2 | Code | Drops unknown studies and numbers that are not in the record of that study |
| 3 | Checker (LLM) | Reads one fact and **one** study at a time, and then the title |
| 4 | Code | Drops facts that were not confirmed and requires two studies that agree |
| 5 | Translator (LLM) | Writes the Portuguese version, and code checks the numbers |

The result goes to `insights/<model>.yaml`. With more than one file, the page lets you compare the models.

The analyst and the checker should be from different families, because a model tends to approve its own mistakes.

## Can the checker be trusted?

```bash
pev eval-checker --model llama3.2:3b
```

`evals/checker.yaml` has 24 statements, half of them false. The command shows how many true ones were accepted and how many false ones were refused, with 95% intervals.

## The conversation

Answers are better with the AI on. See [how to use it](ai.md).

It opens from the bar on the home page or from the button on the other tabs. Each answer shows an original excerpt from the abstract, when there is one, and the link to the article.

| Where the AI runs | When |
|---|---|
| In the browser, with WebLLM | The visitor clicks **Turn on the AI in this browser**. Works on GitHub Pages |
| In Ollama | The page was opened with `pev serve` and Ollama is on |
| Nowhere | The page searches the articles and shows what they say |

The model receives up to six records, in the language of the question, and must cite them. Code removes sentences without a valid source, or with a number that is not in it. If the model misspells the source, code looks for the record that has at least 60% of the words of the sentence. If there is none, the sentence is removed. Earlier questions are sent so that "and in Brazil?" makes sense, but earlier **answers** are not, so a mistake is never used as a source.

## The original excerpts

```bash
pev excerpts
```

It gets the abstracts from arXiv, OpenAlex and Crossref and saves them in `excerpts.json`. The page shows the sentence closest to each statement. Abstracts on arXiv are free to reuse (CC0). From other publishers, only one sentence is saved, as a citation. Sources without a public abstract show only the link.

## Limits

- Code checks that the study and the number exist. Only the checker, or a person, can judge the meaning of the sentence.
- The synthesis that comes with the project was written by Claude Opus 5.6 and checked only by code.
