# Changelog

## Unreleased

- Repository bootstrapped: david workspace (`.david/`, `docs/`), AGENTS/CONTRIBUTING/README, CI
  gates workflow.
- `wiki init <name>` scaffolds WIKI.toml, AGENTS.md, README.md, notation.md, `.gitattributes`
  (`papers/raw/*.pdf` via Git LFS) and the concepts/, papers/notes/, papers/raw/, decisions/,
  index/ layout, then registers name -> path in `~/.config/wiki/repos.toml`; it refuses with
  exit 2 and writes nothing when WIKI.toml already exists.
- Minimal `wiki doctor` reports a catalogue entry pointing at a missing path and a wiki with no
  derived index (`index/index.json`); notices exit 0.
- `wiki check` (fail-closed, exit 2 on findings): manifest and required directories, YAML
  frontmatter parser with per-type schema for concept, paper and decision notes, unique ids,
  topics in the `WIKI.toml` taxonomy, `[[wikilink]]` resolution to an id or repo path, declared
  `raw:` PDFs (an unclaimed PDF is a notice), and the index-freshness hook for `wiki index`.
- `wiki index` rebuilds the derived index deterministically (byte-identical on a second run):
  `index/index.json` (id, title, type, topics, path, summary per note), `index/topics.md`
  (topic -> subtopic -> notes), `index/papers.yaml` (citekey, year, tags, status) and `llms.txt`
  (one line per corpus markdown file). Topics may be hierarchical (`topic/subtopic`).
- `wiki check` diffs the derived index against a fresh regeneration and exits 2 reporting a stale
  index; a wiki that has never built one is left to `wiki doctor`'s missing-index notice.
- `wiki find <query> [--topics A,B] [--type concept|paper|decision] [--json]` searches ids,
  titles, summaries and topics, prints one compact row per match (id, title, type, path, topics,
  summary — never the body), and exits 1 printing nothing when nothing matches.
- `wiki fetch <id|path> [--section <heading>] [--json]` prints the note body or only the named
  section; an unknown id, path or section exits 2 naming it.
- Dependencies: PyYAML, tomlkit.

## v0.0.0 — scaffold

- Initial repository skeleton.
