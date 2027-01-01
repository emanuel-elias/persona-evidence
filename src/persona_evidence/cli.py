"""pev: open the review, cross the studies with AI, and keep it up to date."""

import argparse
import functools
import json
import os
import sys
from datetime import date, timedelta
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import httpx
import yaml

from . import catalog, evaluate, excerpts, guide, insights, site, sources
from .extract import Model, extract, figures

INBOX, REJECTED = Path("inbox"), Path("rejected.txt")


def web() -> httpx.Client:
    return httpx.Client(timeout=60, follow_redirects=True,
                        headers={"User-Agent": "persona-evidence/0.1"})


def save(path: Path, data: dict, comment: str = "") -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(comment + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100),
                    encoding="utf-8")


def drafts() -> dict[str, dict]:
    return {p.stem: yaml.safe_load(p.read_text(encoding="utf-8")) for p in INBOX.glob("*.yaml")}


def everything() -> list:
    """What the conversation can cite: the studies and the explanation."""
    return [*catalog.load(), *guide.cards(guide.load())]


class Page(SimpleHTTPRequestHandler):
    """The static page, plus the questions, which need a model on this computer."""

    def log_message(self, *args) -> None:
        pass

    def reply(self, status: int, data: dict) -> None:
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")   # always the newest page
        super().end_headers()

    def do_GET(self) -> None:
        if self.path == "/api/model":
            model = Model()
            self.reply(200, {"model": model.name if model.ready() else ""})
        else:
            super().do_GET()

    def do_POST(self) -> None:
        # Only this page may use the model: other sites cannot send JSON here without permission.
        host = self.headers.get("Host", "").split(":")[0]
        kind = self.headers.get("Content-Type", "")
        size = int(self.headers.get("Content-Length") or 0)
        if self.path != "/api/ask" or host not in ("localhost", "127.0.0.1") \
                or kind != "application/json" or not 0 < size < 5000:
            return self.reply(400, {"error": "invalid"})
        try:
            body = json.loads(self.rfile.read(size))
            history, only = body.get("history"), body.get("only")
            self.reply(200, insights.ask(
                str(body["question"]).strip()[:500], everything(), Model(),
                history if isinstance(history, list) else None, str(body.get("language")),
                only if isinstance(only, list) else None))
        except httpx.HTTPError:
            self.reply(503, {"error": "offline"})
        except (ValueError, KeyError, TypeError, AttributeError):
            self.reply(502, {"error": "invalid"})


def serve(args) -> None:
    folder = site.build().parent
    handler = functools.partial(Page, directory=str(folder))
    try:
        server = ThreadingHTTPServer((args.host, args.port), handler)
    except OSError:
        raise SystemExit(f"Port {args.port} is in use, maybe by an older pev serve. Close it with "
                         "Ctrl+C in its terminal, or run: pkill -f 'pev serve'") from None
    print(f"Open http://localhost:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


def show(args) -> None:
    studies = catalog.load()
    boards = insights.load(studies)
    guide.load()
    print(f"{len(studies)} studies, {sum(len(b.insights) for b in boards)} insights")
    for use in catalog.uses(studies):
        c = use["counts"]
        print(f"  {use['en']}: {c['worked']} worked, {c['partly']} in part, {c['failed']} did not")


def update(args) -> None:
    studies = catalog.load()
    seen = {sources.key(s.title) for s in studies}
    seen |= {sources.key(d["title"]) for d in drafts().values()}
    seen |= set(REJECTED.read_text().split()) if REJECTED.exists() else set()
    urls = {s.url for s in studies}
    since = args.since or (date.today() - timedelta(days=args.days)).isoformat()
    with web() as client:
        found, failed = sources.search(since, client)
    for problem in failed:
        print(f"Could not search {problem}")
    if len(failed) == 2:
        sys.exit("No source answered. Nothing was changed.")
    new = [p for p in found if sources.key(p.title) not in seen and p.url not in urls]
    print(f"{len(new)} new papers since {since}")
    model = None if args.list else Model(args.model)
    for paper in new[:args.limit]:
        print(f"- {paper.date}  {paper.title}\n  {paper.url}")
        if not model:
            continue
        try:
            draft, problems = extract(paper, model)
        except httpx.HTTPError as error:
            sys.exit(f"The model did not answer ({type(error).__name__}). Is Ollama running?")
        except (ValueError, KeyError) as error:
            print(f"  skipped: {error}")
            continue
        notes = "".join(f"# CHECK {p}\n" for p in problems)
        save(INBOX / f"{draft['id']}.yaml", draft, notes)
        print(f"  draft: inbox/{draft['id']}.yaml ({len(problems)} to check)")
    if model and new:
        print("\nRead each draft next to the paper, correct it, then: pev accept <id> --by 'Name'")


def accept(args) -> None:
    path = INBOX / f"{args.id}.yaml"
    if not path.exists():
        sys.exit(f"{path} does not exist")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) | {"reviewed_by": args.by}
    try:
        catalog.Study(**data)
    except ValueError as error:
        sys.exit(f"Correct {path} first:\n{error}")
    target = Path("studies", path.name)
    if target.exists():
        sys.exit(f"{target} already exists")
    save(target, data)
    path.unlink()
    print(f"Added {target}")


def reject(args) -> None:
    path = INBOX / f"{args.id}.yaml"
    if not path.exists():
        sys.exit(f"{path} does not exist")
    with REJECTED.open("a", encoding="utf-8") as f:
        f.write(sources.key(yaml.safe_load(path.read_text(encoding="utf-8"))["title"]) + "\n")
    path.unlink()
    print("It will not be suggested again.")


def check(args) -> None:
    """Papers change after they are published. This finds the records that fell behind."""
    studies = [s for s in catalog.load() if s.arxiv]
    with web() as client:
        current = sources.by_id([s.arxiv for s in studies], client)
    behind = 0
    for study in studies:
        paper = current.get(study.arxiv)
        if not paper:
            print(f"- {study.id}: not found on arXiv")
            continue
        if study.version and paper.version and paper.version > study.version:
            behind += 1
            print(f"- {study.id}: version {study.version} was read, now it is {paper.version}")
        if sources.key(paper.title) != sources.key(study.title):
            print(f"- {study.id}: the title is now \"{paper.title}\"")
        if study.version is None or study.authors.startswith("arXiv "):
            print(f"- {study.id}: fill in version {paper.version} and authors {paper.authors}")
    print(f"{behind} records to read again")


def cross(args) -> None:
    analyst = Model(args.model)
    checker = Model(args.checker or os.environ.get("PEV_CHECKER", "llama3.2:3b"))
    board = insights.cross(catalog.load(), analyst, checker)
    print(f"\n{len(board.insights)} of {board.proposed} proposed insights were kept")
    if not board.insights:
        sys.exit("Nothing was saved.")
    print(f"Saved in {insights.save(board)}. See them with: pev serve")


def ask(args) -> None:
    answer = insights.ask(args.question, everything(), Model(args.model))
    for item in answer["sentences"]:
        print(f"- {item['text']} [{', '.join(item['studies'])}]")
    if not answer["sentences"]:
        print("The studies listed here do not answer this.")
    if answer["dropped"]:
        print(f"({answer['dropped']} sentences removed: no valid source)")


def checker(args) -> None:
    model = Model(args.model or os.environ.get("PEV_CHECKER", "llama3.2:3b"))
    r = insights.test_checker(catalog.load(), model)
    for name, hits, total in (("true statements accepted", r["true_ok"], r["true"]),
                              ("false statements refused", r["false_ok"], r["false"])):
        p, low, high = evaluate.wilson(hits, total)
        print(f"{model.name}: {name} {hits}/{total} = {p:.0%} "
              f"(95% interval {low:.0%} to {high:.0%})")


def quotes(args) -> None:
    """Saves the original sentences. The page works without them, so a failure is not an error."""
    studies, text = catalog.load(), guide.load()
    with web() as client:
        saved = excerpts.fetch(studies, text, client)
    total = len(excerpts.addresses(studies, text))
    print(f"{len(saved)} of {total} sources have an original excerpt in {excerpts.FILE}")


def verify(args) -> None:
    """Compares the numbers of each record with the current abstract on arXiv."""
    studies = [s for s in catalog.load() if s.arxiv]
    with web() as client:
        papers = sources.by_id([s.arxiv for s in studies], client)
    for study in studies:
        paper = papers.get(study.arxiv)
        if not paper:
            print(f"- {study.id}: not found on arXiv")
            continue
        text = " ".join([study.finding.en, *(f"{n.value} {n.en}" for n in study.numbers)])
        missing = sorted(n for n in figures(text) - figures(paper.abstract) if len(n) > 1)
        print(f"- {study.id}: " + (f"look in the full paper for {', '.join(missing)}" if missing
                                   else "every number is in the abstract"))


def evaluation(args) -> None:
    studies, model = catalog.load(), Model(args.model)
    with web() as client:
        papers = sources.by_id([s.arxiv for s in studies if s.arxiv], client)
    text = evaluate.report(evaluate.score(studies, papers, model))
    path = Path("results", f"extraction-{model.name.replace(':', '-').replace('/', '-')}.md")
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(f"\n{text}\nSaved in {path}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="pev", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, function, help):
        command = commands.add_parser(name, help=help)
        command.set_defaults(run=function)
        return command

    command = add("serve", serve, "open the page")
    command.add_argument("--port", type=int, default=8020)
    command.add_argument("--host", default="127.0.0.1",
                         help="only this computer by default; the container uses 0.0.0.0")
    add("show", show, "validate the catalog and print the conclusions")
    add("build", lambda a: print(f"Created {site.build()}"), "create the page in site/")
    command = add("insights", cross, "cross the studies with two models")
    command.add_argument("--model", help="who proposes")
    command.add_argument("--checker", help="who checks; use another family of models")
    command = add("ask", ask, "ask the studies a question")
    command.add_argument("question")
    command.add_argument("--model")
    add("eval-checker", checker, "can the checker notice false statements?").add_argument("--model")
    command = add("update", update, "look for new studies and draft their records")
    command.add_argument("--since", help="date as 2026-12-01")
    command.add_argument("--days", type=int, default=30)
    command.add_argument("--limit", type=int, default=10)
    command.add_argument("--list", action="store_true", help="only list, without a model")
    command.add_argument("--model")
    command = add("accept", accept, "move a corrected draft to the catalog")
    command.add_argument("id")
    command.add_argument("--by", required=True, help="who read the paper")
    add("reject", reject, "discard a draft for good").add_argument("id")
    add("check", check, "find papers with a newer version")
    add("excerpts", quotes, "get the original sentences of the sources")
    add("verify", verify, "compare the numbers of the records with the abstracts")
    add("eval", evaluation, "measure the model against the catalog").add_argument("--model")

    args = parser.parse_args(argv)
    try:
        args.run(args)
    except httpx.HTTPError as error:
        sys.exit(f"No answer from the server: {type(error).__name__}")
    except ValueError as error:
        sys.exit(str(error))
