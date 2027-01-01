# Development

```bash
./install.sh --dev
source .venv/bin/activate
ruff check .
pytest -q
python docs/build.py
```

The tests need no network and no model.

| File in `src/persona_evidence` | Responsibility |
|---|---|
| `catalog.py` | Validates the records and counts the results |
| `insights.py` | Crosses the studies, answers questions and tests the checker |
| `guide.py` | Loads the explanation of personas |
| `excerpts.py` | Gets the original sentences of the sources |
| `sources.py` | Searches arXiv and OpenAlex |
| `extract.py` | Drafts records and checks the quotes |
| `evaluate.py` | Measures the model |
| `site.py`, `page.html` | Creates the page |
| `cli.py` | Commands |

## Publish

1. Push the project to a public repository on GitHub.
2. **Settings → Pages → Source**: choose **GitHub Actions**.
3. **Actions → Pages → Run workflow**.

The workflow gets the original excerpts, creates the page and the documentation, and publishes both. If it ran before step 2, the publishing part fails: run it again.

The page goes to the main address and this documentation to `/docs/`.

Every Monday the **News** workflow lists new papers and new versions in its summary. It changes nothing.
