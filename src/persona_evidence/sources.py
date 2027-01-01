"""Finds new papers on arXiv and OpenAlex, and new versions of the ones already listed."""

import re
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass

import httpx

ARXIV = "https://export.arxiv.org/api/query"
OPENALEX = "https://api.openalex.org/works"
PHRASES = ("synthetic respondents", "silicon sampling", "silicon samples", "synthetic survey",
           "simulate survey respondents", "persona simulation", "synthetic personas")
# A paper must mention an AI model, a simulated person and real people or surveys.
TOPIC = (r"language model|\bllms?\b|\bgpt", r"persona|synthetic|silicon|\btwins?\b|simulat",
         r"survey|respondent|participant|human|poll|public opinion|consumer|voter")
ATOM = {"a": "http://www.w3.org/2005/Atom"}


@dataclass
class Paper:
    title: str
    authors: str
    year: int
    url: str
    abstract: str
    date: str
    version: int | None = None


def clean(text: str | None) -> str:
    return " ".join((text or "").split())


def key(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", title.lower())


def relevant(paper: Paper) -> bool:
    text = f"{paper.title} {paper.abstract}".lower()
    return all(re.search(pattern, text) for pattern in TOPIC)


def parse_arxiv(xml: str) -> list[Paper]:
    papers = []
    for entry in ET.fromstring(xml).findall("a:entry", ATOM):
        link = re.search(r"/abs/(.+?)(?:v(\d+))?$", clean(entry.findtext("a:id", "", ATOM)))
        if not link:
            continue
        names = [clean(n.text) for n in entry.findall("a:author/a:name", ATOM)]
        date = entry.findtext("a:published", "", ATOM)[:10]
        papers.append(Paper(clean(entry.findtext("a:title", "", ATOM)), people(names),
                            int(date[:4]), f"https://arxiv.org/abs/{link[1]}",
                            clean(entry.findtext("a:summary", "", ATOM)), date,
                            int(link[2]) if link[2] else None))
    return papers


def people(names: list[str]) -> str:
    return f"{names[0]} et al." if len(names) > 3 else ", ".join(names) or "Unknown"


def parse_openalex(data: dict) -> list[Paper]:
    papers = []
    for work in data["results"]:
        words = [(at, word) for word, places in (work.get("abstract_inverted_index") or {}).items()
                 for at in places]
        url = work.get("doi") or ""
        if not words or not url.startswith("https://") or not work.get("title"):
            continue
        names = [a["author"]["display_name"] for a in work.get("authorships", [])]
        papers.append(Paper(clean(work["title"]), people(names), work["publication_year"], url,
                            " ".join(w for _, w in sorted(words)), work["publication_date"]))
    return papers


def get(client: httpx.Client, url: str, params: dict) -> httpx.Response:
    for attempt in range(3):
        reply = client.get(url, params=params)
        if reply.status_code not in (429, 503):
            break
        time.sleep(5 * (attempt + 1))
    return reply.raise_for_status()


def search(since: str, client: httpx.Client, limit: int = 100) -> tuple[list[Paper], list[str]]:
    """Papers published since a date, newest first, and the sources that failed."""
    def arxiv():
        query = " OR ".join(f'abs:"{p}"' for p in PHRASES)
        return parse_arxiv(get(client, ARXIV, {
            "search_query": query, "sortBy": "submittedDate", "sortOrder": "descending",
            "max_results": limit}).text)

    def openalex():
        return parse_openalex(get(client, OPENALEX, {
            "search": " OR ".join(f'"{p}"' for p in PHRASES), "sort": "publication_date:desc",
            "filter": f"from_publication_date:{since}", "per-page": limit}).json())

    found, failed = {}, []
    for name, source in (("arXiv", arxiv), ("OpenAlex", openalex)):
        try:
            for paper in source():
                if paper.date >= since and relevant(paper):
                    found.setdefault(key(paper.title), paper)
        except (httpx.HTTPError, ET.ParseError, KeyError, ValueError) as error:
            failed.append(f"{name}: {type(error).__name__}")
    return sorted(found.values(), key=lambda p: p.date, reverse=True), failed


def by_id(ids: list[str], client: httpx.Client) -> dict[str, Paper]:
    """Current title, version and abstract of arXiv papers."""
    reply = get(client, ARXIV, {"id_list": ",".join(ids), "max_results": len(ids)})
    return {p.url.rsplit("/", 1)[1]: p for p in parse_arxiv(reply.text)}
