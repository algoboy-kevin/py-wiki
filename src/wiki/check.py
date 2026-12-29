"""Fail-closed validation of a wiki repository: manifest, notes, links, raw PDFs, index freshness."""

import os
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from wiki import scaffold
from wiki.frontmatter import FrontmatterError, parse_note
from wiki.index import ManifestError, render_index
from wiki.schema import NOTE_DIRECTORIES, PAPER, validate_frontmatter, validate_raw

WIKILINK = re.compile(r"\[\[([^\[\]]+)\]\]")


@dataclass(frozen=True)
class CheckResult:
    findings: list[str]
    notices: list[str]


@dataclass(frozen=True)
class ParsedNote:
    relative_path: str
    note_type: str
    metadata: dict
    body: str


def run_checks(repo: Path) -> CheckResult:
    findings: list[str] = []
    notices: list[str] = []

    taxonomy = _load_taxonomy(repo, findings)
    _check_required_directories(repo, findings)
    notes = _collect_notes(repo, findings)
    known_ids = _check_unique_ids(notes, findings)
    _check_topics(notes, taxonomy, findings)
    _check_wikilinks(repo, notes, known_ids, findings)
    claimed_raw = _check_declared_raw_pdfs(repo, notes, findings)
    _notice_unclaimed_pdfs(repo, claimed_raw, notices)
    findings.extend(index_freshness_findings(repo))

    return CheckResult(findings=findings, notices=notices)


def index_freshness_findings(repo: Path) -> list[str]:
    try:
        rendered = render_index(repo)
    except ManifestError:
        return []
    if not any((repo / name).exists() for name in rendered):
        return []
    findings: list[str] = []
    for name, expected in rendered.items():
        target = repo / name
        if not target.is_file():
            findings.append(_finding(name, "derived index is stale (missing; regenerate with 'wiki index')"))
        elif target.read_bytes() != expected.encode("utf-8"):
            findings.append(_finding(name, "derived index is stale (differs; regenerate with 'wiki index')"))
    return findings


def _load_taxonomy(repo: Path, findings: list[str]) -> set[str] | None:
    path = repo / scaffold.MANIFEST_FILE
    if not path.is_file():
        findings.append(_finding(scaffold.MANIFEST_FILE, "manifest is missing"))
        return None
    try:
        manifest = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        findings.append(_finding(scaffold.MANIFEST_FILE, f"manifest is not valid TOML: {exc}"))
        return None
    topics = manifest.get("topics")
    if not isinstance(topics, list) or not all(isinstance(topic, str) for topic in topics):
        findings.append(_finding(scaffold.MANIFEST_FILE, "'topics' must be a list of strings"))
        return None
    return set(topics)


def _check_required_directories(repo: Path, findings: list[str]) -> None:
    for directory in scaffold.DIRECTORIES:
        if not (repo / directory).is_dir():
            findings.append(_finding(f"{directory}/", "required directory is missing"))


def _collect_notes(repo: Path, findings: list[str]) -> list[ParsedNote]:
    notes: list[ParsedNote] = []
    for directory, note_type in NOTE_DIRECTORIES.items():
        expected_root = repo / directory
        if not expected_root.is_dir():
            continue
        for path in sorted(expected_root.rglob("*.md")):
            relative_path = path.relative_to(repo).as_posix()
            if path.parent != expected_root:
                findings.append(_finding(relative_path, f"note must live directly in {directory}/"))
            try:
                document = parse_note(path)
            except FrontmatterError as exc:
                findings.append(_finding(relative_path, str(exc)))
                continue
            for problem in validate_frontmatter(document.metadata, relative_path, note_type):
                findings.append(_finding(relative_path, problem))
            notes.append(ParsedNote(relative_path, note_type, document.metadata, document.body))
    return notes


def _check_unique_ids(notes: list[ParsedNote], findings: list[str]) -> set[str]:
    paths_by_id: dict[str, list[str]] = {}
    for note in notes:
        note_id = note.metadata.get("id")
        if isinstance(note_id, str) and note_id.strip():
            paths_by_id.setdefault(note_id, []).append(note.relative_path)
    for note_id, paths in paths_by_id.items():
        if len(paths) < 2:
            continue
        for path in paths:
            others = ", ".join(other for other in paths if other != path)
            findings.append(_finding(path, f"duplicate id '{note_id}' also in {others}"))
    return set(paths_by_id)


def _check_topics(notes: list[ParsedNote], taxonomy: set[str] | None, findings: list[str]) -> None:
    if taxonomy is None:
        return
    for note in notes:
        topics = note.metadata.get("topics")
        if not isinstance(topics, list):
            continue
        for topic in topics:
            if isinstance(topic, str) and topic not in taxonomy:
                findings.append(_finding(note.relative_path, f"topic '{topic}' is not in the WIKI.toml taxonomy"))


def _check_wikilinks(repo: Path, notes: list[ParsedNote], known_ids: set[str], findings: list[str]) -> None:
    targets = known_ids | _repo_paths(repo)
    for note in notes:
        for match in WIKILINK.finditer(note.body):
            target = _link_target(match.group(1))
            if target and target not in targets:
                findings.append(_finding(note.relative_path, f"unresolved wikilink '[[{match.group(1)}]]'"))


def _link_target(inner: str) -> str:
    target = inner.split("|", 1)[0].split("#", 1)[0].strip()
    while target.startswith("./"):
        target = target[2:]
    return target


def _repo_paths(repo: Path) -> set[str]:
    paths: set[str] = set()
    for root, directories, files in os.walk(repo):
        directories[:] = [name for name in directories if name != ".git"]
        for name in files:
            relative = (Path(root) / name).relative_to(repo).as_posix()
            paths.add(relative)
            if relative.endswith(".md"):
                paths.add(relative[:-3])
    return paths


def _check_declared_raw_pdfs(repo: Path, notes: list[ParsedNote], findings: list[str]) -> set[str]:
    claimed: set[str] = set()
    for note in notes:
        if note.note_type != PAPER:
            continue
        raw = note.metadata.get("raw")
        if raw is None or validate_raw(raw):
            continue
        claimed.add(raw)
        if not (repo / "papers" / "raw" / raw).is_file():
            findings.append(_finding(note.relative_path, f"raw PDF '{raw}' is missing from papers/raw/"))
    return claimed


def _notice_unclaimed_pdfs(repo: Path, claimed: set[str], notices: list[str]) -> None:
    raw_directory = repo / "papers" / "raw"
    if not raw_directory.is_dir():
        return
    for path in sorted(raw_directory.rglob("*.pdf")):
        if path.name in claimed:
            continue
        relative = path.relative_to(repo).as_posix()
        notices.append(f"notice: {relative}: unclaimed PDF (no paper note declares raw: {path.name})")


def _finding(location: str, message: str) -> str:
    return f"finding: {location}: {message}"
