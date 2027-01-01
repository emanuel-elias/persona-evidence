"""Gets the original words of each source, so that the page can quote it and link to it.

The text is never typed by hand or written by a model. It comes from the public services of arXiv,
OpenAlex and Crossref. Abstracts on arXiv are free to reuse (CC0), so all their sentences are kept.
From other publishers, only the sentence closest to what the record says is kept, as a citation.
"""

import html
import json
import re
from pathlib import Path

import httpx

from . import sources
from .catalog import Study
from .guide import Guide
from .insights import words

FILE = Path("excerpts.json")
CROSSREF = "https://api.crossref.org/works/"
# Pages that do not show their DOI in the address.
KNOWN = {"PMC11605890": "10.1186/s12909-024-06399-7"}


def arxiv_id(url: str) -> str | None:
    found = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", url)
    return found[1] if found else None


def doi(url: str) -> str | None:
    if found := re.search(r"(?:doi\.org|/doi)/(?:full/|abs/|pdf/)?(10\.[^?#]+)", url):
        return found[1].rstrip("/")
    if found := re.search(r"jmir\.org/\d{4}/\d+/e(\d+)", url):
        return f"10.2196/{found[1]}"
    if found := re.search(r"ssrn\.com/abstract=(\d+)", url):
        return f"10.2139/ssrn.{found[1]}"
    return next((value for page, value in KNOWN.items() if page in url), None)


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", sources.clean(text))
    return [p for p in parts if len(p) > 30]


def closest(options: list[str], text: str) -> str:
    wanted = set(words(text))
    return max(options, key=lambda s: len(wanted & set(words(s))))


def addresses(studies: list[Study], guide: Guide) -> dict[str, str]:
    """Every source of the page, with what the project says about it in English."""
    found = {s.url: s.finding.en for s in studies}
    passages = [*guide.what, *guide.kinds, *guide.steps, *guide.limits, *guide.care,
                *(i.evidence for a in guide.applications for i in a.ideas if i.evidence)]
    for passage in passages:
        for url in passage.sources:
            found[url] = f"{found.get(url, '')} {passage.text.en}".strip()
    return found


def by_doi(number: str, client: httpx.Client) -> tuple[str, str, str] | None:
    """Title, abstract and the service that answered."""
    for name, url in (("OpenAlex", f"{sources.OPENALEX}/doi:{number}"),
                      ("Crossref", CROSSREF + number)):
        try:
            data = sources.get(client, url, {}).json()
            if name == "OpenAlex":
                paper = sources.parse_openalex({"results": [data]})
                title, text = (paper[0].title, paper[0].abstract) if paper else ("", "")
            else:
                title = " ".join(data["message"].get("title") or [])
                text = re.sub(r"<[^>]+>", " ", html.unescape(data["message"].get("abstract") or ""))
        except (httpx.HTTPError, KeyError, ValueError, TypeError, AttributeError):
            continue
        if sentences(text):
            return sources.clean(title), text, name
    return None


def fetch(studies: list[Study], guide: Guide, client: httpx.Client, log=print) -> dict:
    """What is missing or failed keeps the excerpt that was saved before."""
    wanted, saved = addresses(studies, guide), load()
    papers = {}
    try:
        papers = sources.by_id(sorted({i for u in wanted if (i := arxiv_id(u))}), client)
    except (httpx.HTTPError, ValueError) as error:
        log(f"  arXiv did not answer: {type(error).__name__}")
    for url, said in wanted.items():
        if paper := papers.get(arxiv_id(url) or ""):
            saved[url] = {"title": paper.title, "sentences": sentences(paper.abstract),
                          "from": "arXiv"}
        elif number := doi(url):
            if found := by_doi(number, client):
                title, text, name = found
                saved[url] = {"title": title, "sentences": [closest(sentences(text), said)],
                              "from": name}
            else:
                log(f"  no abstract for {url}")
    saved = {url: saved[url] for url in wanted if url in saved}
    FILE.write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding="utf-8")
    return saved


def load() -> dict:
    return json.loads(FILE.read_text(encoding="utf-8")) if FILE.exists() else {}
