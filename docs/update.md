# How to add new studies

1. **Search.** `pev update` looks on arXiv and OpenAlex and ignores what is already listed or rejected.
2. **Draft.** A local model fills in the record from the abstract.
3. **Check.** Code drops every claim whose quote is not in the abstract.
4. **Approve.** You read the paper, correct the draft and accept it.

```bash
pev update --since 2026-12-01
pev accept <id> --by "Your name"
pev reject <id>           # it will not be suggested again
```

Drafts are in `inbox/`. The lines starting with `# CHECK` show what needs attention.

:::{warning}
The check finds invented quotes. It does not find a real quote that was misunderstood, so reading the paper is still necessary.
:::

## Papers also change

`pev check` compares the version that was read with the current one. It matters: one study here (Park et al.) changed its title and its numbers after the first version.

## How good is the model?

```bash
pev eval
```

It fills in the records again and compares them with the catalog. The report shows the hit rate with its 95% interval, the kappa, and the result of always giving the most common answer. A field is useful only when it beats that.

:::{note}
The catalog is the answer key, and it was also written by an AI. Review some records first, or the evaluation only measures whether two AIs agree.
:::

## Another model

```bash
export PEV_MODEL=llama3.2:3b
export PEV_URL=http://localhost:11434/v1
```

Any server with an OpenAI-style API works. For a paid one, also set `PEV_API_KEY`.
