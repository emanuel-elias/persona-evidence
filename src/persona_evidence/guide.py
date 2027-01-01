"""The explanation of synthetic personas, with the page behind each statement."""

from pathlib import Path

import yaml
from pydantic import Field

from .catalog import Strict, Text

ONLY_AN_IDEA = Text(en="This is an idea, with no example cited here.",
                    pt="É uma ideia, sem exemplo citado aqui.")


class Passage(Strict):
    text: Text
    sources: list[str] = Field(min_length=1)


class Named(Passage):
    name: Text


class Idea(Strict):
    """A possible project. Without evidence, the page marks it as only an idea."""
    name: Text
    text: Text
    evidence: Passage | None


class Area(Strict):
    id: str
    name: Text
    ideas: list[Idea] = Field(min_length=1)


class Care(Strict):
    """A warning. It may have no source when it is a recommendation of this project."""
    text: Text
    sources: list[str] = []


class Reference(Strict):
    """Who signs a source. Companies without a date have no year."""
    authors: str
    year: int | None = None
    pdf: str | None = None


class Guide(Strict):
    what: list[Passage]
    kinds: list[Named]
    steps: list[Named]
    applications: list[Area]
    care: list[Care]
    limits: list[Passage]
    checked: str
    references: dict[str, Reference]


class Card(Strict):
    """A piece of the guide that the conversation can search and cite."""
    id: str
    en: str
    pt: str
    sources: list[str] = []


def load(path: str | Path = "guide.yaml") -> Guide:
    return Guide(**yaml.safe_load(Path(path).read_text(encoding="utf-8")))


def cards(guide: Guide) -> list[Card]:
    """One card per statement, so that each answer can point to its own source."""
    def join(first: Text | None, *rest: Text) -> dict[str, str]:
        return {lang: (f"{getattr(first, lang)}: " if first else "")
                + " ".join(getattr(t, lang) for t in rest) for lang in ("en", "pt")}

    found = []
    for name, items in (("concept", guide.what), ("kind", guide.kinds), ("step", guide.steps),
                        ("limit", guide.limits), ("care", guide.care)):
        for n, item in enumerate(items, 1):
            found.append(Card(id=f"{name}-{n}", sources=item.sources,
                              **join(getattr(item, "name", None), item.text)))
    for area in guide.applications:
        for n, idea in enumerate(area.ideas, 1):
            proof = idea.evidence
            found.append(Card(id=f"{area.id}-{n}", sources=proof.sources if proof else [],
                              **join(idea.name, idea.text, proof.text if proof else ONLY_AN_IDEA)))
    return found
