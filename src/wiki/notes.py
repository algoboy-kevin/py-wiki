"""Read a wiki repository's notes into records shared by index, find and fetch."""

import re
from dataclasses import dataclass
from pathlib import Path

from wiki import scaffold
from wiki.frontmatter import FrontmatterError, parse_note
from wiki.schema import NOTE_DIRECTORIES

HEADING_LINE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


class NotAWikiRepo(Exception):
    """The directory holds no WIKI.toml manifest."""


@dataclass(frozen=True)
class NoteRecord:
    note_id: str
    title: str
    note_type: str
    topics: tuple[str, ...]
    status: str
    summary: str
    path: str
    year: int | str | None
    tags: tuple[str, ...]
    body: str

    def index_entry(self) -> dict:
        return {
            "id": self.note_id,
            "title": self.title,
            "type": self.note_type,
            "topics": list(self.topics),
            "path": self.path,
            "summary": self.summary,
        }


def require_wiki_repo(repo: Path) -> None:
    if not (repo / scaffold.MANIFEST_FILE).is_file():
        raise NotAWikiRepo(f"no {scaffold.MANIFEST_FILE} in {repo}")


def load_notes(repo: Path) -> list[NoteRecord]:
    records: list[NoteRecord] = []
    for directory, note_type in NOTE_DIRECTORIES.items():
        root = repo / directory
        if not root.is_dir():
            continue
        for path in sorted(root.glob("*.md")):
            record = _read_record(repo, path, note_type)
            if record is not None:
                records.append(record)
    return sorted(records, key=lambda record: record.path)


def _read_record(repo: Path, path: Path, note_type: str) -> NoteRecord | None:
    try:
        document = parse_note(path)
    except FrontmatterError:
        return None
    metadata = document.metadata
    note_id = metadata.get("id")
    if not isinstance(note_id, str) or not note_id.strip():
        return None
    return NoteRecord(
        note_id=note_id.strip(),
        title=_title(metadata, document.body, note_id.strip()),
        note_type=note_type,
        topics=tuple(_string_list(metadata.get("topics"))),
        status=_string(metadata.get("status")),
        summary=_string(metadata.get("summary")),
        path=path.relative_to(repo).as_posix(),
        year=_year(metadata.get("year")),
        tags=tuple(_string_list(metadata.get("tags"))),
        body=document.body,
    )


def page_title(path: Path) -> str:
    try:
        document = parse_note(path)
    except FrontmatterError:
        return _first_heading(path.read_text(encoding="utf-8", errors="replace")) or path.stem
    note_id = document.metadata.get("id")
    fallback = note_id.strip() if isinstance(note_id, str) and note_id.strip() else path.stem
    return _title(document.metadata, document.body, fallback)


def _title(metadata: dict, body: str, fallback: str) -> str:
    title = metadata.get("title")
    if isinstance(title, str) and title.strip():
        return title.strip()
    return _first_heading(body) or fallback


def _first_heading(text: str) -> str | None:
    for line in text.splitlines():
        match = HEADING_LINE.match(line)
        if match and len(match.group(1)) == 1:
            return match.group(2).strip()
    return None


def _year(value: object) -> int | str | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _string(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]
