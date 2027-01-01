"""Builds the page: one HTML file with the catalog inside, ready for GitHub Pages."""

import json
from pathlib import Path

from . import excerpts, guide, insights
from .catalog import challenges, load, uses


def document(d) -> dict:
    """What the conversation in the browser needs: the record, and the text used to search."""
    record = {lang: insights.record(d, lang) for lang in insights.LANGUAGES}
    return {"id": d.id, "record": record, "find": insights.everything(d),
            "proof": f"{getattr(d, 'title', '')} {' '.join(record.values())}"}


def build(out: str | Path = "site") -> Path:
    studies, cards = load(), guide.cards(guide.load())
    data = json.dumps({"studies": [s.model_dump() for s in studies], "uses": uses(studies),
                       "challenges": challenges(studies),
                       "guide": guide.load().model_dump(),
                       "cards": [c.model_dump() for c in cards],
                       "docs": [document(d) for d in [*studies, *cards]],
                       "same": insights.SAME, "excerpts": excerpts.load(),
                       "prompt": insights.ASK.replace("{{", "{").replace("}}", "}"),
                       "languages": insights.LANGUAGES,
                       "boards": [b.model_dump() for b in insights.load(studies)]},
                      ensure_ascii=False).replace("<", "\\u003c")
    page = Path(__file__).with_name("page.html").read_text(encoding="utf-8")
    path = Path(out, "index.html")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page.replace("/*DATA*/null", data), encoding="utf-8")
    return path


def local(number: str) -> str:
    """0.121 becomes 0,121 and 1,052 becomes 1.052."""
    return number.translate(str.maketrans(".,", ",.")).replace(" vs ", " × ").replace(" to ", " a ")


def references(lang: str) -> str:
    """The page of the documentation that lists every study, taken from the catalog."""
    pt = lang == "pt"
    said = {"worked": ("worked", "funcionou"), "partly": ("in part", "em parte"),
            "failed": ("did not work", "não funcionou")}
    lines = ["# Estudos" if pt else "# Studies", "",
             ("Lista gerada a partir de `studies/`. Abra o original antes de citar." if pt else
              "List generated from `studies/`. Open the original before citing."), ""]
    for s in sorted(load(), key=lambda s: (-s.year, s.id)):
        authors = s.authors.replace(" and ", " e ") if pt else s.authors
        lines += [f"## {authors} ({s.year})", "", f"*{s.title}*. <{s.url}>", "",
                  f"**{'Resultado' if pt else 'Result'}:** {said[s.result][pt]}. "
                  f"{getattr(s.finding, lang)}", ""]
        lines += [f"- **{local(n.value) if pt else n.value}** {getattr(n, lang)}"
                  for n in s.numbers]
        if s.challenges:
            lines += ["", f"**{'Desafio' if pt else 'Challenge'}:** "
                      + " ".join(getattr(c.text, lang) for c in s.challenges)]
        lines.append("")
    return "\n".join(lines)


def explanation(lang: str) -> str:
    """The page of the documentation that explains the subject, taken from guide.yaml."""
    g, pt = guide.load(), lang == "pt"

    def text(item) -> str:
        return getattr(item, lang)

    def links(urls: list[str]) -> str:
        return " ".join(f"[({i})]({url})" for i, url in enumerate(urls, 1))

    lines = ["# O que é uma persona sintética" if pt else "# What a synthetic persona is", ""]
    for p in g.what:
        lines += [f"{text(p.text)} {links(p.sources)}", ""]
    for title, items in ((("Tipos" if pt else "Kinds"), g.kinds),
                         (("Como funciona" if pt else "How it works"), g.steps)):
        lines += [f"## {title}", ""]
        mark = "1." if items is g.steps else "-"
        lines += [f"{mark} **{text(i.name)}.** {text(i.text)} {links(i.sources)}" for i in items]
        lines.append("")
    lines += ["## Aplicações" if pt else "## Applications", ""]
    for area in g.applications:
        lines += [f"### {text(area.name)}", ""]
        for i in area.ideas:
            proof = "*Ideia, sem exemplo citado.*" if pt else "*Idea, with no example cited.*"
            if i.evidence:
                proof = (f"**{'Exemplo real' if pt else 'Real example'}:** "
                         f"{text(i.evidence.text)} {links(i.evidence.sources)}")
            lines.append(f"- **{text(i.name)}.** {text(i.text)} {proof}")
        lines.append("")
    lines += ["### Cuidados na saúde" if pt else "### Care in health", ""]
    lines += [f"- {text(i.text)} {links(i.sources)}".rstrip() for i in g.care]
    lines += ["", "## Limites" if pt else "## Limits", ""]
    lines += [f"- {text(i.text)} {links(i.sources)}" for i in g.limits]
    return "\n".join([*lines, ""])
