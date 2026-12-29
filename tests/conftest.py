"""A scaffolded wiki repository, note writers and CLI invocation for the index and query tests."""

from dataclasses import dataclass
from pathlib import Path

import pytest
from click.testing import CliRunner

from wiki.cli import main

MANIFEST = """name = "wiki-market-making"
domain = "market making"
version = "0.1.0"
topics = ["market-making", "microstructure", "market-making/hedging"]
notation_file = "notation.md"
ignore = ["papers/raw/"]
"""

OMIT = object()

MARKOUT_BODY = """# Markout

Markout is the mid after a fill minus the mid at the fill.

## Quoting

Quote skew widens with inventory.

## Hedging

Hedge inventory when it breaches the limit.
"""


@dataclass
class Wiki:
    repo: Path

    def cli(self, *args: str):
        return CliRunner().invoke(main, list(args))

    def note(self, relative_path: str, metadata: dict, body: str) -> Path:
        path = self.repo / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_frontmatter(metadata) + body, encoding="utf-8")
        return path

    def concept(
        self,
        filename: str = "markout.md",
        body: str = MARKOUT_BODY,
        note_id: str | None = None,
        **overrides,
    ) -> Path:
        metadata = {
            "id": note_id or Path(filename).stem,
            "type": "concept",
            "topics": ["market-making"],
            "status": "active",
            "summary": "How markout moves after fills.",
        }
        metadata.update(overrides)
        return self.note(f"concepts/{filename}", metadata, body)

    def paper(
        self,
        citekey: str = "avellaneda-stoikov-2008",
        body: str = "# Avellaneda-Stoikov 2008\n\nQuote around mid.\n",
        **overrides,
    ) -> Path:
        metadata = {
            "id": citekey,
            "type": "paper",
            "topics": ["market-making"],
            "status": "active",
            "summary": "Avellaneda-Stoikov quoting model.",
            "raw": f"{citekey}.pdf",
        }
        metadata.update(overrides)
        return self.note(f"papers/notes/{citekey}.md", metadata, body)

    def decision(
        self,
        note_id: str = "dec-001",
        slug: str = "adopt-avellaneda",
        body: str = "# Adopt Avellaneda-Stoikov\n\nAdopt the model.\n",
        **overrides,
    ) -> Path:
        metadata = {
            "id": note_id,
            "type": "decision",
            "topics": ["market-making"],
            "status": "accepted",
            "summary": "Adopt the Avellaneda-Stoikov model.",
        }
        metadata.update(overrides)
        return self.note(f"decisions/{note_id}-{slug}.md", metadata, body)

    def raw_pdf(self, filename: str = "avellaneda-stoikov-2008.pdf") -> Path:
        path = self.repo / "papers" / "raw" / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"%PDF-1.4\n")
        return path

    def seed(self) -> None:
        self.concept()
        self.raw_pdf()
        self.paper()
        self.decision()


def _frontmatter(metadata: dict) -> str:
    lines = ["---"]
    for key, value in metadata.items():
        if value is OMIT:
            continue
        if isinstance(value, list):
            lines.append(f"{key}:")
            lines.extend(f"  - {item}" for item in value)
        else:
            lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


@pytest.fixture
def wiki(tmp_path, monkeypatch) -> Wiki:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    repo = tmp_path / "wiki-market-making"
    repo.mkdir()
    monkeypatch.chdir(repo)
    result = CliRunner().invoke(main, ["init", "wiki-market-making"])
    assert result.exit_code == 0, result.output
    (repo / "WIKI.toml").write_text(MANIFEST, encoding="utf-8")
    return Wiki(repo)
