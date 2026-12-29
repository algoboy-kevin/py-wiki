"""Deterministically render and write the derived wiki index: index.json, topics.md, papers.yaml, llms.txt."""

import json
import os
import tomllib
from pathlib import Path

import yaml

from wiki import scaffold
from wiki.notes import NoteRecord, load_notes
from wiki.schema import PAPER

DERIVED_FILES = ("index/index.json", "index/topics.md", "index/papers.yaml", "llms.txt")
DERIVED_DIRECTORY = "index"


class ManifestError(Exception):
    """The directory is not a wiki repository or its WIKI.toml is unreadable."""


def render_index(repo: Path) -> dict[str, str]:
    manifest = load_manifest(repo)
    records = load_notes(repo)
    contents = (
        _render_json(repo, manifest, records),
        _render_topics(manifest, records),
        _render_papers(records),
        _render_llms(repo, manifest, records),
    )
    return dict(zip(DERIVED_FILES, contents))


def write_index(repo: Path) -> list[str]:
    rendered = render_index(repo)
    for relative_path, content in rendered.items():
        target = repo / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
    return list(rendered)


def load_manifest(repo: Path) -> dict:
    path = repo / scaffold.MANIFEST_FILE
    if not path.is_file():
        raise ManifestError(f"no {scaffold.MANIFEST_FILE} in {repo}")
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        raise ManifestError(f"{scaffold.MANIFEST_FILE} is not valid TOML: {exc}") from exc


def _manifest_name(repo: Path, manifest: dict) -> str:
    name = manifest.get("name")
    return name.strip() if isinstance(name, str) and name.strip() else repo.name


def _taxonomy(manifest: dict) -> list[str]:
    topics = manifest.get("topics")
    if not isinstance(topics, list):
        return []
    return [topic.strip() for topic in topics if isinstance(topic, str) and topic.strip()]


def _ignored_prefixes(manifest: dict) -> tuple[str, ...]:
    entries = manifest.get("ignore")
    if not isinstance(entries, list):
        return ()
    return tuple(entry.strip() for entry in entries if isinstance(entry, str) and entry.strip())


def _render_json(repo: Path, manifest: dict, records: list[NoteRecord]) -> str:
    payload = {"name": _manifest_name(repo, manifest), "notes": [record.index_entry() for record in records]}
    return json.dumps(payload, indent=2, ensure_ascii=False) + "\n"


def _topic_tree(manifest: dict, records: list[NoteRecord]) -> dict[str, dict[str | None, list[NoteRecord]]]:
    tree: dict[str, dict[str | None, list[NoteRecord]]] = {}
    for topic in _taxonomy(manifest):
        parent, _, subtopic = topic.partition("/")
        tree.setdefault(parent, {}).setdefault(subtopic or None, [])
    for record in records:
        for topic in record.topics:
            parent, _, subtopic = topic.partition("/")
            branch = tree.setdefault(parent, {}).setdefault(subtopic or None, [])
            if record not in branch:
                branch.append(record)
    return tree


def _render_topics(manifest: dict, records: list[NoteRecord]) -> str:
    lines = ["# Topics", ""]
    for topic, branches in _topic_tree(manifest, records).items():
        lines.extend([f"## {topic}", ""])
        if not any(branches.values()):
            lines.extend(["(no notes)", ""])
            continue
        for subtopic, branch in branches.items():
            if subtopic is not None:
                lines.extend([f"### {subtopic}", ""])
            if not branch:
                lines.extend(["(no notes)", ""])
                continue
            lines.extend(_topic_entry(record) for record in branch)
            lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def _topic_entry(record: NoteRecord) -> str:
    return f"- {record.note_id} ({record.note_type}) — {record.path} — {record.summary}"


def _render_papers(records: list[NoteRecord]) -> str:
    papers = [
        {
            "citekey": record.note_id,
            "year": record.year,
            "tags": list(record.tags),
            "status": record.status,
        }
        for record in records
        if record.note_type == PAPER
    ]
    return yaml.safe_dump({"papers": papers}, sort_keys=False, default_flow_style=False, allow_unicode=True, width=4096)


def _render_llms(repo: Path, manifest: dict, records: list[NoteRecord]) -> str:
    summaries = {record.path: record.summary for record in records}
    lines = [f"# {_manifest_name(repo, manifest)}", ""]
    domain = manifest.get("domain")
    if isinstance(domain, str) and domain.strip():
        lines.extend([f"> {domain.strip()}", ""])
    for relative_path in _corpus_markdown_files(repo, _ignored_prefixes(manifest)):
        summary = summaries.get(relative_path)
        lines.append(f"- {relative_path} — {summary}" if summary else f"- {relative_path}")
    return "\n".join(lines) + "\n"


def _corpus_markdown_files(repo: Path, ignored: tuple[str, ...]) -> list[str]:
    found: list[str] = []
    for root, directories, names in os.walk(repo):
        directories[:] = sorted(name for name in directories if _walks_into(Path(root) / name, repo))
        for name in names:
            if not name.endswith(".md"):
                continue
            relative_path = (Path(root) / name).relative_to(repo).as_posix()
            if any(_is_ignored(relative_path, prefix) for prefix in ignored):
                continue
            found.append(relative_path)
    return sorted(found)


def _walks_into(directory: Path, repo: Path) -> bool:
    relative_path = directory.relative_to(repo).as_posix()
    return relative_path != ".git" and relative_path != DERIVED_DIRECTORY


def _is_ignored(relative_path: str, prefix: str) -> bool:
    directory = prefix.rstrip("/")
    return relative_path == directory or relative_path.startswith(f"{directory}/")
