"""Measures how well the model fills in records, against the records in the catalog."""

import math
from collections import Counter

from .catalog import CHECKS, Study
from .extract import Model, extract
from .sources import Paper


def wilson(hits: int, n: int) -> tuple[float, float, float]:
    """Proportion and 95% interval. Works for small samples, unlike the usual formula."""
    if not n:
        return 0.0, 0.0, 1.0
    p, z = hits / n, 1.96
    middle = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, max(0.0, middle - half), min(1.0, middle + half)


def kappa(pairs: list[tuple[str, str]]) -> float:
    """Agreement beyond chance. 1 = full agreement, 0 = no better than chance."""
    if not pairs:
        return 0.0
    n = len(pairs)
    left, right = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    seen = sum(a == b for a, b in pairs) / n
    chance = sum(left[k] * right[k] for k in left) / n**2
    return 1.0 if chance == 1 else (seen - chance) / (1 - chance)


def score(studies: list[Study], papers: dict[str, Paper], model: Model, log=print) -> dict:
    pairs = {"result": [], "uses": [], **{name: [] for name in CHECKS}}
    dropped = failed = 0
    todo = [s for s in studies if s.arxiv in papers]
    for study in todo:
        log(f"  {study.id}")
        try:
            draft, problems = extract(papers[study.arxiv], model)
        except (ValueError, KeyError) as error:
            failed += 1
            log(f"    {error}")
            draft, problems = {"result": None, "uses": [], "checks": {}}, []
        dropped += sum("quote" in p for p in problems)
        pairs["result"].append((study.result, draft["result"] or "none"))
        pairs["uses"].append(("yes", "yes" if set(study.uses) & set(draft["uses"]) else "no"))
        for name in CHECKS:
            said = draft["checks"].get(name, {}).get("answer")
            pairs[name].append(tuple("yes" if a == "yes" else "not stated"
                                     for a in (study.checks[name].answer, said)))
    return {"model": model.name, "papers": len(todo), "failed": failed, "dropped": dropped,
            "pairs": pairs}


def report(scores: dict) -> str:
    lines = [f"# Extraction with {scores['model']}", "",
             f"{scores['papers']} papers, {scores['failed']} without a usable reply, "
             f"{scores['dropped']} claims dropped because the quote was not in the abstract.", "",
             "| Field | Right | 95% interval | Always the most common answer | Kappa |",
             "|---|---|---|---|---|"]
    for name, pairs in scores["pairs"].items():
        p, low, high = wilson(sum(a == b for a, b in pairs), len(pairs))
        common = max(Counter(a for a, _ in pairs).values(), default=0) / max(1, len(pairs))
        plain = name == "uses"
        lines.append(f"| {name} | {p:.0%} | {low:.0%} to {high:.0%} | "
                     f"{'-' if plain else f'{common:.0%}'} | "
                     f"{'-' if plain else f'{kappa(pairs):.2f}'} |")
    return "\n".join([*lines, "",
                      "`uses` is right when at least one use matches. A field is only useful when "
                      "it beats always giving the most common answer. Some records in the catalog "
                      "were written from more than the abstract, so 100% is not expected.", ""])
