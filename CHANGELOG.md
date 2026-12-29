# Changelog

## v0.1.1 — served wiki navigation and page titles from metadata (2026-12-29)

- `WIKI.toml` gains a human `title` (`name` stays the catalogue slug); `wiki init` scaffolds
  `title = ""` and a README whose H1 is `# Home` rather than the slug.
- `wiki serve` writes `site_name` from `title` (falling back to `name`) and an explicit `nav`:
  the manifest-titled home (`README.md`), then Concepts, Papers, Decisions and Notation.
  `AGENTS.md`, paths under `ignore` and the derived `index/` are never listed; sections with
  no pages are omitted.
- Note pages are labelled by frontmatter `title` (optional, now validated as a non-empty
  string), then the first heading, then the slug; the nav label, the served page title and
  `index.json` `title` use the same order. Existing wikis with no manifest or note `title`
  serve through the fallbacks.
- End-to-end served HTML check: MkDocs renders `<title>` from the nav label for the home and
  for notes with and without a frontmatter title.
- Version visibility (issue #8): `wiki serve` writes `extra.wiki_version` (the running
  `wiki.__version__`, never a constant) and `extra.repo_url` into the generated `mkdocs.yml`
  and overrides the theme footer so every page shows `wiki v<X.Y.Z> — github.com/algoboy-kevin/py-wiki`
  linking the repository; `wiki --version` prints the package version (tested).

## v0.1.0 — the wiki CLI: init, check, index, find, fetch, serve (2026-12-29)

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
- `wiki serve <repo> [--port 4200] [--host 127.0.0.1]` serves the wiki's notes as a MkDocs
  Material site: `<repo>` resolves from the `~/.config/wiki/repos.toml` catalogue (else the
  current directory), a `mkdocs.yml` is written to `$XDG_CACHE_HOME/wiki/serve/<repo>/` (default
  `~/.cache/wiki/serve/<repo>/`), and `mkdocs serve -a host:port` runs with the `search` and
  `roamlinks` plugins; a port outside 1–65535 or a missing `serve` extra exits 2.
- The `serve` optional dependency extra (`py-wiki[serve]`) declares `mkdocs-material` and
  `mkdocs-roamlinks-plugin`; the core install stays click + PyYAML + tomlkit.
- End-to-end test of the owner's flow: `wiki init wiki-market-making`, concept and paper notes,
  `index`, `find`, `fetch`, `check`, then `wiki serve` answers rendered HTML from another
  directory; CI installs the serve extra for the pytest gate.
- Dependencies: PyYAML, tomlkit; optional extra `serve`: mkdocs-material, mkdocs-roamlinks-plugin.

## v0.0.0 — scaffold

- Initial repository skeleton.
