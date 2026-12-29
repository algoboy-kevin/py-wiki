"""Per-type frontmatter schema for concept, paper and decision notes."""

from pathlib import PurePosixPath
from typing import TypeGuard

CONCEPT = "concept"
PAPER = "paper"
DECISION = "decision"

NOTE_DIRECTORIES = {
    "concepts": CONCEPT,
    "papers/notes": PAPER,
    "decisions": DECISION,
}

STATUS_CHOICES = {
    CONCEPT: ("active", "draft", "deprecated"),
    DECISION: ("accepted", "falsified", "superseded"),
}

REQUIRED_FIELDS = ("id", "type", "topics", "status", "summary")


def validate_frontmatter(metadata: dict, relative_path: str, note_type: str) -> list[str]:
    problems: list[str] = []
    for field in REQUIRED_FIELDS:
        if field not in metadata:
            problems.append(f"missing required frontmatter field '{field}'")
    if "id" in metadata and not _is_nonempty_string(metadata["id"]):
        problems.append("'id' must be a non-empty string")
    if "type" in metadata and metadata["type"] != note_type:
        problems.append(f"'type' must be '{note_type}'")
    if "topics" in metadata and not _is_string_list(metadata["topics"]):
        problems.append("'topics' must be a list of strings")
    if "summary" in metadata and not _is_nonempty_string(metadata["summary"]):
        problems.append("'summary' must be a non-empty string")
    if "title" in metadata and not _is_nonempty_string(metadata["title"]):
        problems.append("'title' must be a non-empty string")
    if "status" in metadata and not _is_valid_status(metadata["status"], note_type):
        choices = STATUS_CHOICES.get(note_type)
        if choices is None:
            problems.append("'status' must be a non-empty string")
        else:
            problems.append(f"'status' must be one of {'|'.join(choices)}")
    problems.extend(_filename_rules(metadata, relative_path, note_type))
    return problems


def validate_raw(raw: object) -> list[str]:
    if not _is_nonempty_string(raw):
        return ["'raw' must name a PDF under papers/raw/"]
    path = PurePosixPath(raw)
    if path.is_absolute() or len(path.parts) != 1 or path.suffix.lower() != ".pdf":
        return ["'raw' must name a PDF directly under papers/raw/"]
    return []


def _filename_rules(metadata: dict, relative_path: str, note_type: str) -> list[str]:
    problems: list[str] = []
    assumptions = metadata.get("assumptions")
    if assumptions is not None and note_type in (CONCEPT, PAPER) and not _is_string_list(assumptions):
        problems.append("'assumptions' must be a list of strings")

    stem = PurePosixPath(relative_path).stem
    note_id = metadata.get("id")
    if note_type == PAPER:
        if _is_nonempty_string(note_id) and note_id != stem:
            problems.append(f"paper id '{note_id}' must equal the citekey filename '{stem}'")
        if "raw" in metadata:
            problems.extend(validate_raw(metadata["raw"]))
    if note_type == DECISION and _is_nonempty_string(note_id):
        if not _matches_id_dash_slug(stem, note_id):
            problems.append(f"decision filename '{stem}.md' must be '<id>-<slug>' for id '{note_id}'")
    return problems


def _matches_id_dash_slug(stem: str, note_id: str) -> bool:
    prefix = f"{note_id}-"
    return stem.startswith(prefix) and len(stem) > len(prefix)


def _is_valid_status(status: object, note_type: str) -> bool:
    if not _is_nonempty_string(status):
        return False
    choices = STATUS_CHOICES.get(note_type)
    return choices is None or status in choices


def _is_nonempty_string(value: object) -> TypeGuard[str]:
    return isinstance(value, str) and bool(value.strip())


def _is_string_list(value: object) -> TypeGuard[list[str]]:
    return isinstance(value, list) and all(_is_nonempty_string(item) for item in value)
