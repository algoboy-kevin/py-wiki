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
- Dependencies: PyYAML, tomlkit.

## v0.0.0 — scaffold

- Initial repository skeleton.
