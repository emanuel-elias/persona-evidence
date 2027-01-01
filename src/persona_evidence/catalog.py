"""The studies, one YAML file each, and the rules that every file must follow."""

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

CHECKS = ("real_people", "baseline", "beyond_average", "variation", "several_models", "new_data")
USES = ("opinion", "market", "experiments", "individuals", "groups", "elections",
        "statistics", "work", "ux")
THEMES = ("groups", "repeat", "validate", "statistics", "personas", "responsible")
RESULTS = ("worked", "partly", "failed")


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Text(Strict):
    en: str = Field(min_length=1)
    pt: str = Field(min_length=1)


class Number(Strict):
    value: str
    en: str
    pt: str


class Check(Strict):
    """Yes and no need the reason found in the source. Otherwise the answer is unknown."""
    answer: Literal["yes", "no", "unknown"]
    why: str = ""

    @model_validator(mode="after")
    def reason(self):
        if self.answer != "unknown" and not self.why.strip():
            raise ValueError("yes and no need a reason")
        return self


class Challenge(Strict):
    """An open problem that the study itself points out."""
    theme: Literal[THEMES]
    text: Text


class Study(Strict):
    id: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str
    authors: str
    year: int
    url: str = Field(pattern=r"^https://")
    status: Literal["peer-reviewed", "preprint", "working-paper", "report"]
    uses: list[Literal[USES]] = Field(min_length=1)
    country: list[str]
    models: str
    result: Literal[RESULTS]
    finding: Text
    numbers: list[Number] = []
    recommendation: Text | None = None   # only when the authors recommend something
    challenges: list[Challenge] = []
    checks: dict[Literal[CHECKS], Check]
    read: str          # what was actually read: abstract, excerpt, repository...
    also_read: list[str] = []
    checked: str       # date of the last check
    version: int | None = None
    note: Text | None = None
    reviewed_by: str | None = None

    @model_validator(mode="after")
    def complete(self):
        if missing := set(CHECKS) - set(self.checks):
            raise ValueError(f"missing checks: {sorted(missing)}")
        return self

    @property
    def arxiv(self) -> str | None:
        return self.url.rsplit("/", 1)[1].split("v")[0] if "arxiv.org/abs/" in self.url else None


def load(folder: str | Path = "studies") -> list[Study]:
    studies = []
    for path in sorted(Path(folder).glob("*.yaml")):
        try:
            study = Study(**yaml.safe_load(path.read_text(encoding="utf-8")))
        except (ValueError, TypeError) as error:
            raise ValueError(f"{path}: {error}") from error
        if study.id != path.stem:
            raise ValueError(f"{path}: the id must be equal to the file name")
        studies.append(study)
    if not studies:
        raise ValueError(f"no studies in {folder}. Run the command in the project folder.")
    return studies


def uses(studies: list[Study], path: str | Path = "uses.yaml") -> list[dict]:
    """Each real-world use with the number of studies by result. It counts and does not judge."""
    rows = []
    for use in yaml.safe_load(Path(path).read_text(encoding="utf-8")):
        found = [s for s in studies if use["id"] in s.uses]
        rows.append(use | {"studies": [s.id for s in found],
                           "counts": {r: sum(s.result == r for s in found) for r in RESULTS}})
    return rows


def challenges(studies: list[Study], path: str | Path = "challenges.yaml") -> list[dict]:
    """The open problems pointed out by the studies, grouped by theme."""
    return [theme | {"items": [{"study": s.id} | c.text.model_dump()
                               for s in studies for c in s.challenges if c.theme == theme["id"]]}
            for theme in yaml.safe_load(Path(path).read_text(encoding="utf-8"))]
