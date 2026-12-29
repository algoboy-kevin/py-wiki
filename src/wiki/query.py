"""Query wiki notes: compact find rows and fetch of a note body or one section."""

from dataclasses import dataclass
from pathlib import Path

from wiki.notes import HEADING_LINE, NoteRecord, load_notes, require_wiki_repo

ROW_SEPARATOR = "  "


class UnknownNote(Exception):
    """No note id or repository path matches the reference."""


class UnknownSection(Exception):
    """The note has no heading matching the requested section."""


@dataclass(frozen=True)
class FetchedNote:
    record: NoteRecord | None
    path: str
    text: str
    section: str | None

    def entry(self) -> dict:
        entry = self.record.index_entry() if self.record is not None else {"path": self.path}
        return {**entry, "section": self.section, "body": self.text}


def find_notes(
    records: list[NoteRecord],
    query: str,
    topics: tuple[str, ...] = (),
    note_type: str | None = None,
) -> list[NoteRecord]:
    terms = query.casefold().split()
    if not terms:
        return []
    return [
        record
        for record in records
        if (note_type is None or record.note_type == note_type)
        and (not topics or _has_any_topic(record, topics))
        and _matches_all_terms(record, terms)
    ]


def format_row(record: NoteRecord) -> str:
    return ROW_SEPARATOR.join(
        [record.note_id, record.title, record.note_type, record.path, ",".join(record.topics), record.summary]
    )


def fetch_note(repo: Path, reference: str, section: str | None = None) -> FetchedNote:
    require_wiki_repo(repo)
    records = load_notes(repo)
    record = next((candidate for candidate in records if candidate.note_id == reference), None)
    if record is not None:
        path, body = record.path, record.body
    else:
        located = _resolve_path(repo, reference)
        if located is None:
            raise UnknownNote(f"no note with id or path '{reference}'")
        path, body = located
        record = next((candidate for candidate in records if candidate.path == path), None)
        if record is not None:
            body = record.body
    text = _select_section(body, section, reference)
    return FetchedNote(record=record, path=path, text=text, section=section)


def extract_section(body: str, heading: str) -> str | None:
    wanted = _normalise_heading(heading)
    lines = body.splitlines()
    for index, line in enumerate(lines):
        match = HEADING_LINE.match(line)
        if match is None or _normalise_heading(match.group(2)) != wanted:
            continue
        level = len(match.group(1))
        end = len(lines)
        for following in range(index + 1, len(lines)):
            nested = HEADING_LINE.match(lines[following])
            if nested and len(nested.group(1)) <= level:
                end = following
                break
        return "\n".join(lines[index:end]).strip("\n")
    return None


def _select_section(body: str, section: str | None, label: str) -> str:
    if section is None:
        return body.strip("\n")
    extracted = extract_section(body, section)
    if extracted is None:
        raise UnknownSection(f"no section '{section}' in '{label}'")
    return extracted


def _resolve_path(repo: Path, reference: str) -> tuple[str, str] | None:
    root = repo.resolve()
    for candidate in (reference, f"{reference}.md"):
        target = (root / candidate).resolve()
        if not target.is_relative_to(root) or target.suffix != ".md" or not target.is_file():
            continue
        return target.relative_to(root).as_posix(), target.read_text(encoding="utf-8")
    return None


def _has_any_topic(record: NoteRecord, wanted: tuple[str, ...]) -> bool:
    return any(
        topic == item or topic.startswith(f"{item}/") for topic in record.topics for item in wanted
    )


def _matches_all_terms(record: NoteRecord, terms: list[str]) -> bool:
    haystack = " ".join([record.note_id, record.title, record.summary, *record.topics]).casefold()
    return all(term in haystack for term in terms)


def _normalise_heading(text: str) -> str:
    return " ".join(text.strip().strip("#").strip().split()).casefold()
