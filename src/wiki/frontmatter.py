"""Parse a markdown note's YAML frontmatter and body."""

from dataclasses import dataclass
from pathlib import Path

import yaml


class FrontmatterError(ValueError):
    """The note has no parsable YAML frontmatter mapping."""


@dataclass(frozen=True)
class ParsedDocument:
    metadata: dict
    body: str


def parse_note(path: Path) -> ParsedDocument:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise FrontmatterError(f"note is not valid UTF-8: {exc}") from exc
    raw, body = _split_fences(text)
    try:
        metadata = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        raise FrontmatterError(f"invalid YAML frontmatter: {exc}") from exc
    if not isinstance(metadata, dict):
        raise FrontmatterError("frontmatter must be a YAML mapping")
    return ParsedDocument(metadata=metadata, body=body)


def _split_fences(text: str) -> tuple[str, str]:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("missing frontmatter fence: the note must open with ---")
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "".join(lines[1:index]), "".join(lines[index + 1:])
    raise FrontmatterError("unterminated frontmatter: no closing --- fence")
