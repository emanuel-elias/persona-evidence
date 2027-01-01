"""Builds the English site and, inside it, the Portuguese one. Warnings are errors."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

from persona_evidence.site import explanation, references

docs = Path(__file__).parent.resolve()
out = docs / "_build/html"

os.chdir(docs.parent)
for folder, lang in ((docs, "en"), (docs / "pt", "pt")):
    (folder / "studies.md").write_text(references(lang), encoding="utf-8")
    (folder / "concept.md").write_text(explanation(lang), encoding="utf-8")

names = [{p.name for p in folder.glob("*.md")} for folder in (docs, docs / "pt")]
if names[0] != names[1]:
    sys.exit(f"these pages exist in only one language: {sorted(names[0] ^ names[1])}")

# Start clean, so that pages removed from the sources do not stay in the site.
shutil.rmtree(docs / "_build", ignore_errors=True)

for source, target, tags in ((docs, out, []), (docs / "pt", out / "pt", ["-t", "pt"])):
    command = [sys.executable, "-m", "sphinx", "-W", "-q", "-E", "-c", docs, *tags,
               "-d", docs / "_build/cache" / source.name, source, target]
    subprocess.run(command, check=True)
print(f"Open {out / 'index.html'}")
