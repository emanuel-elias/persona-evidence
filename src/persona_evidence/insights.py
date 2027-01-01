"""Crosses the studies with language models and keeps only what the records support.

1. The analyst reads the studies of one theme and proposes insights that need two or more.
   Each fact is one sentence tied to one study.
2. Code drops insights with unknown studies, or with a number that is not in that study's record.
3. The checker, another model, reads one fact and one study at a time. Facts that are not confirmed
   are dropped, and so is an insight left without two studies.
4. The translator writes the Portuguese version, and code checks that no number changed.
"""

import math
import re
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field

from .catalog import Strict, Study, Text, uses
from .extract import Model, figures
from .guide import Card

# Themes that cut across the real-world uses.
QUESTIONS = {
    "data": "When does giving the AI more information about a person help, and when does it hurt?",
    "variety": "Do the averages and the variety of the answers tell the same story?",
    "baseline": "Does the AI beat simpler alternatives?",
    "prompt": "How much does the way of asking change the result?",
    "country": "Do the results hold outside the United States?",
}
ANALYST = """You compare research studies about AI that simulates people in surveys.
Find up to 2 insights that only appear when you read several of the studies together.
Good insights show where studies agree or disagree. Do not give advice or opinions.

Rules: use only the records below. The title is one short sentence. Each fact is one short sentence
taken from ONE record. Copy its numbers exactly and say what they measure: never leave a number
without its unit or scale. Use "for" when the fact agrees with the title and "against" when it
disagrees. Use at least 2 different studies "for".

QUESTION: {question}

{records}

Reply only with JSON:
{{"insights": [{{"title": "...", "facts": [{{"study": "study-id", "side": "for", "text": "..."}},
{{"study": "study-id", "side": "against", "text": "..."}}]}}]}}"""
CHECKER = """Decide whether one study record supports a statement.
"supports": the record gives evidence for the statement, or for a clear part of it.
"contradicts": the record gives evidence against it.
"unrelated": the record does not say.

RECORD
{record}

STATEMENT: {statement}

Reply only with JSON: {{"verdict": "supports, contradicts or unrelated", "why": "short"}}"""
TRANSLATOR = """Translate each text to simple Brazilian Portuguese. Keep every number.
Reply only with JSON: {{"texts": ["...", "..."]}} with {count} texts in the same order.

{content}"""
ASK = """You talk with a visitor about the simulation of people with AI. Use only the records below.
Answer in {language}, with at most 4 short sentences. Each one must cite the studies it comes from.
Do not give opinions. Only if no record is about the subject,
reply with an empty list.

{records}
{history}
QUESTION: {question}

Reply only with JSON: {{"sentences": [{{"text": "...", "studies": ["{example}"]}}]}}"""
LANGUAGES = {"pt": "Brazilian Portuguese", "en": "English"}


class Fact(Strict):
    """One sentence, from one study."""
    study: str
    side: Literal["for", "against"] = "for"
    text: Text


class Insight(Strict):
    title: Text
    facts: list[Fact] = Field(min_length=2)
    note: Text | None = None


class Board(Strict):
    """The insights of one run."""
    model: str
    checker: str | None = None     # None: checked by code only
    created: str
    proposed: int | None = None
    insights: list[Insight]


def record(s: Study | Card, language: str = "en") -> str:
    """One study in a few lines. A small model needs it in the language of the question."""
    if isinstance(s, Card):
        return f"[{s.id}] {s.pt if language == 'pt' else s.en}"
    if language == "pt":
        result = {"worked": "funcionou", "partly": "em parte", "failed": "não funcionou"}[s.result]
        lines = [f"[{s.id}] {s.year}, {', '.join(s.country)}, {s.models}. Resultado: {result}.",
                 s.finding.pt, "; ".join(f"{n.value} {n.pt}" for n in s.numbers),
                 *(f"Desafio: {c.text.pt}" for c in s.challenges),
                 f"Os autores recomendam: {s.recommendation.pt}" if s.recommendation else "",
                 s.note.pt if s.note else ""]
        return "\n".join(line for line in lines if line)
    numbers = "; ".join(f"{n.value} {n.en}" for n in s.numbers)
    checks = "; ".join(c.why for c in s.checks.values() if c.why)
    extra = " ".join([*(f"Challenge: {c.text.en}" for c in s.challenges),
                      f"Authors recommend: {s.recommendation.en}" if s.recommendation else "",
                      s.note.en if s.note else ""])
    return (f"[{s.id}] {s.year}, {', '.join(s.country)}, {s.models}. Result: {s.result}.\n"
            f"{s.finding.en} {numbers}. {checks}. {extra}".strip())


def invented(text: str, cited: list[Study | Card]) -> set[str]:
    """Numbers of a text that are not in the records it cites."""
    return figures(text) - figures(" ".join(
        f"{getattr(s, 'title', '')} {record(s)} {record(s, 'pt')}" for s in cited))


def accept(raw: dict, studies: dict[str, Study]) -> tuple[dict | None, str]:
    """The checks that need no model. Returns the clean insight or the reason to drop it."""
    title, facts = str(raw.get("title") or "").strip(), []
    for item in raw.get("facts") if isinstance(raw.get("facts"), list) else []:
        if not isinstance(item, dict):
            continue
        study, text = str(item.get("study")).strip("[] "), str(item.get("text") or "").strip()
        if study not in studies:
            return None, f"cites a study that does not exist: {study}"
        if wrong := invented(text, [studies[study]]):
            return None, f"number not found in {study}: {sorted(wrong)[0]}"
        if text:
            side = "against" if item.get("side") == "against" else "for"
            facts.append({"study": study, "side": side, "text": text})
    if not title:
        return None, "no title"
    if wrong := invented(title, [studies[f["study"]] for f in facts]):
        return None, f"number not found in the cited studies: {sorted(wrong)[0]}"
    return enough({"title": title, "facts": facts})


def enough(item: dict) -> tuple[dict | None, str]:
    if len({f["study"] for f in item["facts"] if f["side"] == "for"}) < 2:
        return None, "needs at least two studies"
    return item, ""


def judge(statement: str, study: Study, model: Model) -> str:
    verdict = str(model.ask(CHECKER.format(record=record(study), statement=statement))
                  .get("verdict", "")).lower()
    return verdict if verdict in ("supports", "contradicts") else "unrelated"


def themes(studies: list[Study]) -> list[tuple[str, list[Study]]]:
    by_id = {s.id: s for s in studies}
    found = [(f"What do these studies show together about this use: {u['en']}?",
              [by_id[i] for i in u["studies"]]) for u in uses(studies) if len(u["studies"]) > 1]
    for question in QUESTIONS.values():
        found.append((question, search(question, studies, 8)))
    return found


def sources(item: dict) -> set[str]:
    return {f["study"] for f in item["facts"]}


def cross(studies: list[Study], analyst: Model, checker: Model, log=print) -> Board:
    by_id, kept, proposed = {s.id: s for s in studies}, [], 0
    for question, group in themes(studies):
        log(f"\n{question}")
        try:
            raw = analyst.ask(ANALYST.format(question=question,
                                             records="\n\n".join(map(record, group))))
        except ValueError as error:
            log(f"  no usable reply: {error}")
            continue
        listed = raw.get("insights")
        for item in listed[:2] if isinstance(listed, list) else []:
            if not isinstance(item, dict):
                continue
            proposed += 1
            clean, reason = accept(item, {s.id: s for s in group})
            if clean and any(sources(k) == sources(clean) for k in kept):
                clean, reason = None, "repeats the studies of another insight"
            if clean:
                clean, reason = check_sources(clean, by_id, checker)
            if clean:
                clean, reason = translate(clean, analyst)
            log(f"  kept: {clean['title']['en']}" if clean
                else f"  dropped ({reason}): {item.get('title')}")
            if clean:
                kept.append(clean)
    return Board(model=analyst.name, checker=checker.name, created=date.today().isoformat(),
                 proposed=proposed, insights=kept)


def check_sources(item: dict, studies: dict[str, Study], checker: Model):
    """Keeps the facts that the checker confirms in their study, and tests the title."""
    facts = []
    try:
        for fact in item["facts"]:
            study = studies[fact["study"]]
            if judge(fact["text"], study, checker) != "supports":
                continue
            verdict = judge(item["title"], study, checker)
            if fact["side"] == "for" and verdict == "unrelated":
                continue
            facts.append(fact | {"side": "against" if verdict == "contradicts" else fact["side"]})
    except ValueError as error:
        return None, f"the checker failed: {error}"
    return enough(item | {"facts": facts})


def translate(item: dict, model: Model):
    texts = [item["title"], *(f["text"] for f in item["facts"])]
    content = "\n".join(f"{i}. {text}" for i, text in enumerate(texts, 1))
    try:
        new = model.ask(TRANSLATOR.format(count=len(texts), content=content)).get("texts")
    except ValueError:
        new = None
    if not isinstance(new, list) or len(new) != len(texts) or any(
            not isinstance(b, str) or not b.strip() or figures(a) != figures(b)
            for a, b in zip(texts, new, strict=True)):
        return None, "the translation lost or changed something"
    both = [{"en": a, "pt": b} for a, b in zip(texts, new, strict=True)]
    return {"title": both[0], "facts": [f | {"text": text} for f, text in
                                        zip(item["facts"], both[1:], strict=True)]}, ""


# Words that start in a different way in Portuguese and English, or that mean the same here.
SAME = {"eleic": "elect", "eleit": "elect", "voto": "elect", "votos": "elect", "vote": "elect",
        "votes": "elect", "voter": "elect", "brasi": "brazi", "merca": "marke", "grupo": "group"}


def words(text: str) -> list[str]:
    """Word beginnings without accents, a simple way to match plurals in both languages."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return [SAME.get(w[:5], w[:5]) for w in re.findall(r"[a-z0-9]{3,}", text)]


# Words people use to ask for each part of the explanation.
ASKED_AS = {
    "concept": "conceito definição concept definition persona sintética synthetic",
    "kind": "tipo tipos kind kinds type",
    "step": "como funciona etapas criadas feitas steps works made created",
    "limit": "limites substitui substituir limits replace cannot",
    "care": "cuidado risco saúde care risk health",
    "products": "aplicação produto produtos empresa application product company",
    "marketing": "aplicação marketing embalagem anúncio anúncios internet campanha packaging ads",
    "pharmacy": "aplicação farmácia remédio remédios bula application pharmacy medicine",
    "health": "aplicação medicina médico saúde paciente diagnóstico estudante vacina doctor",
    "finance": "aplicação finanças investidor banco opinião pública application finance"}


def everything(s: Study | Card) -> str:
    """All the text of a record in both languages, used only to search."""
    if isinstance(s, Card):
        return f"{ASKED_AS[s.id.rsplit('-', 1)[0]]} {s.en} {s.pt}"
    return " ".join([
        s.title, s.authors, record(s), s.finding.pt, *s.uses, *(c.text.pt for c in s.challenges),
        s.recommendation.pt if s.recommendation else "",
        "desafio futuro challenge" if s.challenges else "", *(n.pt for n in s.numbers),
        *("brasil brasileiro" for c in s.country if c == "Brazil")])


def search(question: str, studies: list[Study | Card], limit: int = 6) -> list[Study | Card]:
    """BM25 over the records in both languages."""
    docs = [Counter(words(everything(s))) for s in studies]
    size = sum(sum(d.values()) for d in docs) / len(docs)
    scores = [0.0] * len(docs)
    for word in set(words(question)):
        having = sum(word in d for d in docs)
        rare = math.log(1 + (len(docs) - having + 0.5) / (having + 0.5))
        for i, d in enumerate(docs):
            scores[i] += rare * d[word] * 2.2 / (d[word] + 0.3 + 0.9 * sum(d.values()) / size)
    order = sorted(range(len(docs)), key=lambda i: -scores[i])
    return [studies[i] for i in order[:limit] if scores[i] > 0]


def shape(ids: list[str]) -> dict:
    """The format of the answer. The model can only choose sources that exist."""
    return {"type": "object", "required": ["sentences"], "properties": {"sentences": {
        "type": "array", "maxItems": 4, "items": {
            "type": "object", "required": ["text", "studies"], "properties": {
                "text": {"type": "string"},
                "studies": {"type": "array", "items": {"type": "string", "enum": ids}}}}}}}


def cited(text: str, given, group: list[Study | Card]) -> list[Study | Card]:
    """The records a sentence cites. Small models misspell the id ("Concept 1", "[concept-1]").

    If no id is recognized, the source is the record that has most of the words of the sentence.
    If no record has at least 60% of them, there is no source.
    """
    given = given if isinstance(given, list) else [given]
    names = ["-".join(re.findall(r"[a-z0-9]+", str(i).lower())) for i in given]
    found = [s for s in group if any(f"-{s.id}-" in f"-{name}-" for name in names)]
    said = {w for w in words(text) if len(w) > 3}
    if found or not said:
        return found
    shared = [len(said & set(words(f"{record(s)} {record(s, 'pt')}"))) / len(said) for s in group]
    best = max(range(len(group)), key=shared.__getitem__)
    return [group[best]] if shared[best] >= 0.6 else []


def ask(question: str, studies: list[Study | Card], model: Model, history: list | None = None,
        language: str = "pt", only: list | None = None) -> dict:
    """Answers with citations. Sentences without a valid source or with new numbers are removed.

    The history is a list of earlier questions. They help to understand "and in Brazil?", but the
    earlier answers are not sent, so a mistake is never used as a source. With `only`, the page
    has already recognized the subject and says which records answer it.
    """
    earlier = [str(q)[:300] for q in (history or [])[-3:]]
    chosen = [s for s in studies if s.id in only][:6] if only else []
    group = chosen or search(question, studies)
    for study in search(" ".join([*earlier, question]), studies) if earlier and not chosen else []:
        if len(group) < 6 and study not in group:
            group.append(study)
    if not group:
        return {"sentences": [], "dropped": 0}
    raw = model.ask(ASK.format(
        example=group[0].id,
        language=LANGUAGES.get(language, "English"), question=question,
        records="\n\n".join(record(s, language) for s in group),
        history="\nEARLIER QUESTIONS: " + " | ".join(earlier) + "\n" if earlier else ""),
        shape([s.id for s in group]))
    given, kept = raw.get("sentences"), []
    given = given[:4] if isinstance(given, list) else []
    for item in given:
        text = str(item.get("text") or "") if isinstance(item, dict) else ""
        text = re.sub(r"^\s*(\d[.)]|[-•])\s+", "", text)
        sources = cited(text, item.get("studies"), group) if text else []
        if sources and not invented(text, sources):
            kept.append({"text": text, "studies": [s.id for s in sources]})
    return {"sentences": kept, "dropped": len(given) - len(kept)}


def load(studies: list[Study], folder: str | Path = "insights") -> list[Board]:
    """Saved boards. An insight that no longer matches the catalog stops the command."""
    by_id, boards = {s.id: s for s in studies}, []
    for path in sorted(Path(folder).glob("*.yaml")):
        board = Board(**yaml.safe_load(path.read_text(encoding="utf-8")))
        for item in board.insights:
            for lang in ("en", "pt"):
                raw = {"title": getattr(item.title, lang), "facts": [
                    f.model_dump() | {"text": getattr(f.text, lang)} for f in item.facts]}
                clean, reason = accept(raw, by_id)
                if not clean:
                    raise ValueError(f"{path}: {item.title.en}: {reason}")
        boards.append(board)
    return boards


def save(board: Board, folder: str | Path = "insights") -> Path:
    path = Path(folder, re.sub(r"[^\w.-]", "-", board.model) + ".yaml")
    path.parent.mkdir(exist_ok=True)
    path.write_text(yaml.safe_dump(board.model_dump(), sort_keys=False, allow_unicode=True,
                                   width=100), encoding="utf-8")
    return path


def test_checker(studies: list[Study], model: Model, path="evals/checker.yaml", log=print) -> dict:
    """Statements with known answers, half of them false: would the checker notice?"""
    by_id, counts = {s.id: s for s in studies}, Counter()
    for case in yaml.safe_load(Path(path).read_text(encoding="utf-8")):
        try:
            said = judge(case["statement"], by_id[case["study"]], model) == "supports"
        except ValueError:
            said = None
        counts[(case["true"], said)] += 1
        if said != case["true"]:
            log(f"  wrong: [{case['study']}] {case['statement']}")
    return {"true_ok": counts[(True, True)], "false_ok": counts[(False, False)],
            "true": sum(n for (t, _), n in counts.items() if t),
            "false": sum(n for (t, _), n in counts.items() if not t)}


