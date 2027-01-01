# How the records are made

Each study has a file in `studies/`, with:

| Field | Content |
|---|---|
| `finding`, `numbers` | What the study reports |
| `recommendation` | Only when the authors recommend something |
| `challenges` | Open problems or limits that the study points out |
| `read`, `also_read` | What was read: abstract, article or both |
| `reviewed_by` | The person who reviewed it. Empty until someone does |

## The result

`worked`, `partly` or `failed` is a classification made by the AI from the results that the authors report. On the page, each use shows how many studies are in each group. It counts studies and does not say which one weighs more.

## What the study checked

1. Were the answers compared with real people?
2. Was there a simpler alternative, such as the same AI without the persona?
3. Did it look beyond the average?
4. Did it check the variety of the answers?
5. Did it test more than one model?
6. Did it use data that the AI could not know?

"Yes" and "no" need a reason found in the source. Otherwise the answer is "unknown", which does not mean that the study failed to do it.

## Checking the numbers

```bash
pev verify
```

It downloads the abstracts from arXiv and lists the numbers of each record that are not there. Those come from the body of the article and must be checked in it.

## Limits

- No person has reviewed the records yet. Open the original before citing.
- The studies were selected, so this is not a systematic review.
