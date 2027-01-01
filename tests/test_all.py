import json
import threading
import tomllib
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path

import httpx
import pytest
import yaml

from persona_evidence import catalog, cli, evaluate, excerpts, guide, insights, site, sources
from persona_evidence.extract import Model, extract, grounded

ROOT = Path(__file__).parents[1]
ABSTRACT = ("We ask whether large language models can replace survey respondents. We compare "
            "synthetic personas with 500 human participants. Persona answers were not reliable "
            "and varied much less than human answers.")
ATOM = """<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/{id}</id>
<published>2026-12-20T00:00:00Z</published><title>{title}</title><summary>{abstract}</summary>
<author><name>Ana Silva</name></author></entry></feed>"""
FEED = ATOM.format(id="2612.00001v2", title="New  personas\n study", abstract=ABSTRACT)
REPLY = {"uses": ["opinion", "invented"], "result": "failed",
         "result_quote": "Persona answers were not reliable and varied much less",
         "finding_en": "It failed.", "finding_pt": "Falhou.",
         "checks": {"real_people": {"answer": "yes",
                                    "quote": "synthetic personas with 500 human participants"},
                    "baseline": {"answer": "yes", "quote": "we beat a random baseline by far"}}}


def model(reply):
    body = {"choices": [{"message": {"content": json.dumps(reply)}}]}
    return Model("fake", httpx.Client(transport=httpx.MockTransport(
        lambda request: httpx.Response(200, json=body))))


def web(answer):
    return httpx.Client(transport=httpx.MockTransport(answer))


@pytest.fixture
def project(tmp_path, monkeypatch):
    for name in ("studies", "inbox"):
        (tmp_path / name).mkdir()
    for path in (ROOT / "studies").glob("*.yaml"):
        (tmp_path / "studies" / path.name).write_text(path.read_text())
    for name in ("insights", "evals"):
        (tmp_path / name).mkdir()
        for path in (ROOT / name).glob("*.yaml"):
            (tmp_path / name / path.name).write_text(path.read_text())
    for name in ("uses.yaml", "challenges.yaml", "guide.yaml"):
        (tmp_path / name).write_text((ROOT / name).read_text())
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "Model", lambda name=None: model(REPLY))
    monkeypatch.setattr(cli, "web", lambda: web(lambda r: (
        httpx.Response(200, text=FEED) if "arxiv" in r.url.host
        else httpx.Response(200, json={"results": []}))))
    return tmp_path


def test_catalog_is_valid_and_every_use_has_studies(project):
    studies = catalog.load()
    rows = catalog.uses(studies)
    assert len(studies) >= 20 and all(row["studies"] for row in rows)
    assert len({s.url for s in studies}) == len(studies)


def test_uses_count_results_and_challenges_have_sources(project):
    studies = catalog.load()
    for use in catalog.uses(studies):
        assert sum(use["counts"].values()) == len(use["studies"])
    themes = catalog.challenges(studies)
    assert all(theme["items"] for theme in themes)
    assert sum(len(t["items"]) for t in themes) == sum(len(s.challenges) for s in studies)


def test_yes_without_a_reason_is_refused():
    with pytest.raises(ValueError, match="reason"):
        catalog.Check(answer="yes")


def test_arxiv_entry_is_read():
    paper = sources.parse_arxiv(FEED)[0]
    assert (paper.title, paper.version, paper.year) == ("New personas study", 2, 2026)
    assert paper.url == "https://arxiv.org/abs/2612.00001" and sources.relevant(paper)


def test_openalex_abstract_is_put_back_in_order():
    work = {"title": "T", "doi": "https://doi.org/1", "publication_year": 2026,
            "publication_date": "2026-12-01", "authorships": [],
            "abstract_inverted_index": {"world": [1], "hello": [0, 2]}}
    assert sources.parse_openalex({"results": [work]})[0].abstract == "hello world hello"


def test_one_source_down_does_not_stop_the_other():
    papers, failed = sources.search("2026-12-01", web(lambda r: (
        httpx.Response(200, text=FEED) if "arxiv" in r.url.host else httpx.Response(500))))
    assert len(papers) == 1 and failed[0].startswith("OpenAlex")


def test_unrelated_paper_is_ignored():
    paper = sources.parse_arxiv(ATOM.format(id="1v1", title="Silicon", abstract="Silicon chips"))[0]
    assert not sources.relevant(paper)


@pytest.mark.parametrize("quote,ok", [
    ("Persona answers were not reliable, and varied", True), ("not reliable", False),
    ("persona answers were very reliable and varied", False), (None, False)])
def test_quote_must_be_in_the_abstract(quote, ok):
    assert grounded(quote, ABSTRACT) is ok


def test_claims_without_a_real_quote_are_dropped():
    draft, problems = extract(sources.parse_arxiv(FEED)[0], model(REPLY))
    assert draft["result"] == "failed" and draft["uses"] == ["opinion"]
    assert draft["checks"]["real_people"]["answer"] == "yes"
    assert draft["checks"]["baseline"]["answer"] == "unknown"
    assert any("baseline" in p for p in problems)


def test_strange_reply_does_not_crash():
    draft, problems = extract(sources.parse_arxiv(FEED)[0],
                              model({"checks": "x", "uses": None, "result": ["a"]}))
    assert draft["result"] is None and problems


def test_update_accept_and_no_repeat(project, capsys):
    cli.main(["update", "--since", "2026-12-01"])
    draft = next((project / "inbox").glob("*.yaml"))
    cli.main(["update", "--since", "2026-12-01"])
    assert "0 new papers" in capsys.readouterr().out
    cli.main(["accept", draft.stem, "--by", "Ana"])
    assert not draft.exists()
    assert {s.id: s for s in catalog.load()}[draft.stem].reviewed_by == "Ana"


def test_incomplete_draft_is_not_accepted(project):
    cli.main(["update", "--since", "2026-12-01"])
    path = next((project / "inbox").glob("*.yaml"))
    path.write_text(yaml.safe_dump(yaml.safe_load(path.read_text()) | {"result": None}))
    with pytest.raises(SystemExit, match="Correct"):
        cli.main(["accept", path.stem, "--by", "Ana"])
    assert path.exists()


def test_rejected_paper_does_not_come_back(project, capsys):
    cli.main(["update", "--since", "2026-12-01"])
    cli.main(["reject", next((project / "inbox").glob("*.yaml")).stem])
    capsys.readouterr()
    cli.main(["update", "--since", "2026-12-01"])
    assert "0 new papers" in capsys.readouterr().out


def test_check_finds_new_version(project, monkeypatch, capsys):
    feed = ATOM.format(id="2602.18462v3", title="x", abstract="y")
    monkeypatch.setattr(cli, "web", lambda: web(lambda r: httpx.Response(200, text=feed)))
    cli.main(["check"])
    assert "morocho-2026: version 1 was read, now it is 3" in capsys.readouterr().out


def test_evaluation_counts_and_kappa(project):
    study = next(s for s in catalog.load() if s.id == "morocho-2026")
    paper = sources.parse_arxiv(FEED)[0]
    scores = evaluate.score([study], {study.arxiv: paper}, model(REPLY), log=lambda _: None)
    assert scores["pairs"]["result"] == [("failed", "failed")] and scores["dropped"] == 1
    assert "| result | 100% |" in evaluate.report(scores)
    assert evaluate.kappa([("a", "a"), ("b", "b")]) == 1
    assert evaluate.kappa([("a", "b"), ("b", "a")]) == -1
    assert evaluate.wilson(10, 10)[1] < 0.8


def test_page_contains_the_catalog_safely(project):
    text = site.build().read_text()
    assert "/*DATA*/null" not in text and "argyle-2023" in text
    assert text.count("</script>") == 1


GOOD = {"title": "Personas add little", "facts": [
    {"study": "morocho-2026", "side": "for", "text": "It was 0.398 against 0.391."},
    {"study": "peng-2025", "side": "for", "text": "The correlation was 0.20."}]}


class Team:
    """A stand-in model that answers by the kind of prompt."""
    name = "team"

    def __init__(self, verdict="supports", texts=None, answer=None):
        self.verdict, self.answer, self.prompts = verdict, answer, []
        self.texts = texts or ["Ajudam pouco", "Foi 0,398 contra 0,391.", "A correlação foi 0,20."]

    def ask(self, prompt, schema=None):
        self.prompts.append(prompt)
        if prompt.startswith("You compare"):
            return {"insights": [GOOD, "x"]}
        if prompt.startswith("Decide"):
            return {"verdict": self.verdict}
        return {"texts": self.texts} if prompt.startswith("Translate") else self.answer


@pytest.mark.parametrize("facts,reason", [
    (GOOD["facts"], ""), (GOOD["facts"][:1], "two studies"),
    ([*GOOD["facts"], {"study": "smith-1999", "text": "a"}], "does not exist"),
    # 0.398 is real, but it belongs to the other study
    ([GOOD["facts"][0], {"study": "peng-2025", "text": "It was 0.398."}], "not found in peng")])
def test_code_drops_invented_sources_and_misplaced_numbers(project, facts, reason):
    clean, why = insights.accept({"title": "a", "facts": facts},
                                 {s.id: s for s in catalog.load()})
    assert bool(clean) == (not reason) and reason in why


def test_insights_are_crossed_checked_translated_and_saved(project):
    studies = catalog.load()
    board = insights.cross(studies, Team(), Team(), log=lambda _: None)
    assert len(board.insights) == 1 and board.proposed > 1     # the same studies only once
    insights.save(board)
    assert {b.model for b in insights.load(studies)} == {"team", "claude-opus-5.6"}


@pytest.mark.parametrize("team", [
    (Team(), Team(verdict="unrelated")), (Team(), Team(verdict="contradicts")),
    (Team(texts=["a", "Foi 0,5.", "b"]), Team())])
def test_unconfirmed_or_badly_translated_insight_is_dropped(project, team):
    assert not insights.cross(catalog.load(), *team, log=lambda _: None).insights


def test_search_works_in_portuguese(project):
    found = insights.search("funciona com dados brasileiros?", catalog.load())
    assert {"aguiar-2027", "fuentes-jofre-2026"} <= {s.id for s in found}


def test_election_question_finds_both_election_studies(project):
    found = {s.id for s in insights.search("eleições", catalog.load())}
    assert {"von-der-heyde-2025", "li-catch-2025"} <= found


def test_guide_has_a_source_for_everything(project):
    found = guide.load()
    items = [*found.what, *found.kinds, *found.steps, *found.limits,
             *(i.evidence for a in found.applications for i in a.ideas if i.evidence)]
    assert all(url.startswith("https://") for item in items for url in item.sources)


@pytest.mark.parametrize("question,expected", [
    ("o que é uma persona sintética?", "concept"), ("como ela funciona?", "step"),
    ("a IA substitui pessoas?", "limit"),
    ("como usar em farmácia?", "pharmacy"), ("serve para medicina?", "health"),
    ("investir em anúncios na internet", "marketing"), ("treinar diagnóstico", "health")])
def test_conversation_finds_the_explanation(project, question, expected):
    assert any(d.id.startswith(expected) for d in insights.search(question, cli.everything()))


def test_answer_can_cite_the_explanation_but_not_change_its_number(project):
    answer = {"sentences": [{"text": "Foram 1.498 personas.", "studies": ["products-1"]},
                            {"text": "Foram 9.999 personas.", "studies": ["products-1"]}]}
    got = insights.ask("pesquisa de produtos", cli.everything(), Team(answer=answer))
    assert [s["text"] for s in got["sentences"]] == ["Foram 1.498 personas."]


def test_answer_keeps_only_sentences_with_a_source(project):
    answer = {"sentences": [{"text": "A distância foi 0,121.", "studies": ["aguiar-2027"]},
                            {"text": "Sempre funciona.", "studies": []},
                            {"text": "Acertou 99%.", "studies": ["aguiar-2027"]}, None]}
    got = insights.ask("E no Brasil?", catalog.load(), Team(answer=answer))
    assert len(got["sentences"]) == 1 and got["dropped"] == 3


def test_conversation_sends_earlier_questions_but_not_answers(project):
    team = Team(answer={"sentences": []})
    insights.ask("E no Brasil?", catalog.load(), team, ["Funciona em eleições?"])
    assert "Funciona em eleições?" in team.prompts[0] and "aguiar-2027" in team.prompts[0]


def test_finding_with_a_number_that_is_not_in_the_abstract_is_dropped():
    draft, problems = extract(sources.parse_arxiv(FEED)[0],
                              model(REPLY | {"finding_en": "It was right in 93% of cases."}))
    assert not draft["finding"]["en"] and any("finding" in p for p in problems)


def test_verify_points_to_numbers_outside_the_abstract(project, monkeypatch, capsys):
    feed = ATOM.format(id="2602.18462v1", title="x", abstract="0.398 and 0.391")
    monkeypatch.setattr(cli, "web", lambda: web(lambda r: httpx.Response(200, text=feed)))
    cli.main(["verify"])
    line = next(x for x in capsys.readouterr().out.splitlines() if "morocho" in x)
    assert "0273" in line and "0398" not in line


def test_checker_exam_is_balanced_and_scored(project):
    yes = insights.test_checker(catalog.load(), Team(), log=lambda _: None)
    assert yes["true"] == yes["false"] == yes["true_ok"] and yes["false_ok"] == 0


def test_question_from_another_site_is_refused(project, monkeypatch):
    answer = {"sentences": [{"text": "Poucos.", "studies": ["aguiar-2027"]}]}
    monkeypatch.setattr(cli, "Model", lambda name=None: Team(answer=answer))
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(cli.Page, directory="."))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}/api/ask"
    with httpx.Client(trust_env=False) as client:
        assert client.post(url, json={"question": "No Brasil?"}).json()["sentences"]
        assert client.post(url, content='{"question": "a"}',
                           headers={"Content-Type": "text/plain"}).status_code == 400
        assert client.post(url, json={"question": "a"},
                           headers={"Host": "evil.com"}).status_code == 400
    server.shutdown()


@pytest.mark.parametrize("url,number", [
    ("https://doi.org/10.1017/pan.2024.5", "10.1017/pan.2024.5"),
    ("https://dl.acm.org/doi/full/10.1145/3844212.3844265", "10.1145/3844212.3844265"),
    ("https://www.jmir.org/2026/1/e89003", "10.2196/89003"),
    ("https://papers.ssrn.com/abstract=4395751", "10.2139/ssrn.4395751"),
    ("https://pmc.ncbi.nlm.nih.gov/articles/PMC11605890", "10.1186/s12909-024-06399-7"),
    ("https://syntheticusers.com/", None)])
def test_doi_is_found_in_the_address(url, number):
    assert excerpts.doi(url) == number


def answer(request):
    """arXiv answers for one paper, OpenAlex is down and Crossref has the abstract."""
    if "arxiv" in request.url.host:
        return httpx.Response(200, text=ATOM.format(id="2602.18462v1", title="T", abstract=(
            "Personas did not help in general. Small groups were distorted the most.")))
    if "crossref" in request.url.host and "pan.2024.5" in request.url.path:
        return httpx.Response(200, json={"message": {"title": ["Perils"], "abstract": (
            "<jats:p>This sentence talks about something else. The averages were close, but the "
            "answers varied less.</jats:p>")}})
    return httpx.Response(404)


def test_excerpts_are_original_and_failures_keep_what_was_saved(project):
    studies, text = catalog.load(), guide.load()
    old = "https://arxiv.org/abs/2209.06899"
    excerpts.FILE.write_text(json.dumps({old: {"title": "O", "sentences": ["x"], "from": "arXiv"},
                                         "https://gone.com": {}}))
    saved = excerpts.fetch(studies, text, web(answer), log=lambda _: None)
    assert len(saved["https://arxiv.org/abs/2602.18462"]["sentences"]) == 2     # arXiv: all
    assert saved["https://doi.org/10.1017/pan.2024.5"]["sentences"] == [        # others: one
        "The averages were close, but the answers varied less."]
    assert old in saved and "https://gone.com" not in saved


def test_page_works_without_excerpts_and_carries_the_conversation(project):
    data = json.loads(site.build().read_text().split("const D=", 1)[1].split(",$=", 1)[0])
    assert data["excerpts"] == {} and "{records}" in data["prompt"] and "{{" not in data["prompt"]
    assert {d["id"] for d in data["docs"]} == {d.id for d in cli.everything()}


def test_model_reads_the_records_in_the_language_of_the_question():
    team, every = Team(answer={"sentences": []}), cli.everything()
    insights.ask("O que é uma persona sintética?", every, team, only=["concept-1", "concept-2"])
    asked = team.prompts[-1]
    assert "Uma persona sintética é" in asked and "[concept-2]" in asked
    assert "synthetic persona is" not in asked and "[marketing" not in asked
    insights.ask("What is a synthetic persona?", every, team, language="en", only=["concept-1"])
    assert "synthetic persona is" in team.prompts[-1]


def test_every_study_has_a_record_in_portuguese():
    for s in catalog.load():
        assert s.finding.pt in insights.record(s, "pt")
        assert insights.figures(insights.record(s, "pt")), s.id


REAL = "Uma persona sintética é uma pessoa simulada, criada com IA a partir de dados reais."


@pytest.mark.parametrize("text,ids,kept", [
    (REAL, ["concept-1"], ["concept-1"]), (REAL, ["[Concept 1]"], ["concept-1"]),
    (REAL, "concept-1", ["concept-1"]), (f"1. {REAL}", ["study-id"], ["concept-1"]),
    (REAL, [], ["concept-1"]), (REAL, None, ["concept-1"]),
    ("O futebol nasceu na Inglaterra e chegou ao Brasil de navio.", ["study-id"], None),
    ("Uma persona sintética acerta 99% das vezes.", ["concept-1"], None)])
def test_misspelled_source_is_recovered_and_invention_is_removed(text, ids, kept):
    team = Team(answer={"sentences": [{"text": text, "studies": ids}]})
    got = insights.ask("O que é uma persona sintética?", cli.everything(), team,
                       only=["concept-1", "concept-2", "concept-3"])
    assert [s["studies"] for s in got["sentences"]] == ([kept] if kept else [])
    assert got["dropped"] == (0 if kept else 1)


def test_concept_10_is_not_concept_1():
    first = cli.everything()[-1]
    assert insights.cited("", [f"{first.id}0"], [first]) == []


def test_every_source_of_the_conversation_has_authors():
    found, studies = guide.load(), {s.url for s in catalog.load()}
    cited_urls = {url for c in guide.cards(found) for url in c.sources}
    assert cited_urls - studies == set(found.references)


@pytest.mark.parametrize("reply,ready", [
    (httpx.Response(200, json={"data": [{"id": "qwen3.5:4b"}]}), True),
    (httpx.Response(200, json={"data": [{"id": "other"}]}), False),
    (httpx.Response(200, json={"data": None}), False), (httpx.Response(500), False)])
def test_ai_is_offered_only_when_the_model_is_there(reply, ready):
    client = httpx.Client(transport=httpx.MockTransport(lambda request: reply))
    assert Model("qwen3.5:4b", client).ready() is ready


def test_page_links_to_the_author(project):
    text = site.build().read_text()
    assert 'href="https://emanuelelias.eng.br/"' in text
    assert 'href="https://www.linkedin.com/in/emanuel-elias/"' in text


def test_requirements_match_the_package():
    root = Path(__file__).parent.parent
    listed = {line for line in (root / "requirements.txt").read_text().splitlines()
              if line and not line.startswith("#")}
    package = tomllib.loads((root / "pyproject.toml").read_text())["project"]["dependencies"]
    assert listed == set(package)
