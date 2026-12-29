"""Scaffold a knowledge repository: layout, manifest, static guides and catalogue entry."""

import subprocess
from pathlib import Path

import tomlkit

from wiki import catalogue

MANIFEST_FILE = "WIKI.toml"

DIRECTORIES = (
    "concepts",
    "papers/notes",
    "papers/raw",
    "decisions",
    "index",
)

AGENTS_MD = """# AGENTS.md

This is a knowledge wiki: plain markdown notes with YAML frontmatter and `[[wikilinks]]`.
The layout below is the whole structure.

## Layout

- `WIKI.toml` — manifest: name, domain, version, topics taxonomy, notation_file, ignore
- `concepts/<slug>.md` — evergreen, synthesised notes (`type: concept`)
- `papers/notes/<citekey>.md` — per-paper structured summaries (`type: paper`)
- `papers/raw/<citekey>.pdf` — original PDFs (Git LFS, ignored by search and gates)
- `decisions/<id>-<slug>.md` — ADRs (`type: decision`)
- `notation.md` — canonical symbols and sign conventions
- `index/` — derived index; rebuild with `wiki index`

## Rules

- Every note is markdown with YAML frontmatter: `id`, `type`, `topics`, `status`, `summary`;
  add `title` (optional, the page and nav label), `assumptions` on concept/paper notes when
  relevant and `raw` on a paper note.
- Every topic in a note must appear in the `topics` taxonomy in `WIKI.toml`.
- `status`: concept `active|draft|deprecated`; decision `accepted|falsified|superseded`.
- Cross-reference notes with `[[wikilinks]]` to an id or a path in this repository.
- `papers/raw/` holds immutable PDFs only — never edit or search them.
- Run `wiki check` before committing; it fails closed with exit 2 on findings.
"""

NOTATION_MD = """# Notation

Canonical symbols and sign conventions for this wiki. Record every symbol used in notes here.

| symbol | meaning | units / sign convention |
|---|---|---|
|  |  |  |
"""

GITATTRIBUTES = "papers/raw/*.pdf filter=lfs diff=lfs merge=lfs -text\n"

README_MD = """# Home

A knowledge repository managed by the `wiki` CLI.

## Layout

- `WIKI.toml` — manifest and topics taxonomy
- `concepts/` — evergreen synthesised notes
- `papers/notes/` — per-paper structured summaries; `papers/raw/` — original PDFs (Git LFS)
- `decisions/` — accepted, falsified and superseded decisions
- `notation.md` — canonical symbols and sign conventions
- `index/` — derived index, rebuilt by `wiki index`

## Commands

```
wiki index
wiki find "<query>"
wiki fetch <id>
wiki check
```
"""


class AlreadyInitialized(Exception):
    """The target directory already holds a WIKI.toml."""


def scaffold(name: str, target: Path) -> Path:
    if (target / MANIFEST_FILE).exists():
        raise AlreadyInitialized(f"{target} already holds a {MANIFEST_FILE}; refusing to overwrite")

    for directory in DIRECTORIES:
        path = target / directory
        path.mkdir(parents=True, exist_ok=True)
        (path / ".gitkeep").touch()

    (target / "AGENTS.md").write_text(AGENTS_MD)
    (target / "README.md").write_text(README_MD)
    (target / "notation.md").write_text(NOTATION_MD)
    (target / ".gitattributes").write_text(GITATTRIBUTES)
    (target / MANIFEST_FILE).write_text(_manifest_toml(name))

    subprocess.run(["git", "init", "-q"], cwd=target, check=True, capture_output=True)
    catalogue.register(name, target.resolve())
    return target.resolve()


def _manifest_toml(name: str) -> str:
    doc = tomlkit.document()
    doc["name"] = name
    doc["title"] = ""
    doc["domain"] = ""
    doc["version"] = "0.1.0"
    doc["topics"] = []
    doc["notation_file"] = "notation.md"
    doc["ignore"] = ["papers/raw/"]
    return tomlkit.dumps(doc)
