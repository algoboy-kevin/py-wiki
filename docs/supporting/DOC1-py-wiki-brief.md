---
id: DOC1
title: "py-wiki product brief"
kind: brief
summary: "What py-wiki is: a david-style CLI for knowledge repositories (wiki init, new, index, find, fetch, check, serve) — owner brief, wiki-repo layout, CLI surface, gates, open questions."
state: current
links: []
body: ""
---

# py-wiki — product brief

## 1. The owner's ask

- "a repo for a knowledge repository … a topic about market making in one repo, indexed, cli
  enforced" (the design sketch: progressive disclosure, `llms.txt`, `index/`, `concepts/`,
  `papers/notes/`, `papers/raw/`, `decisions/`, `notation.md`, YAML frontmatter on every note).
- "served for human and agent use: cli wiki for indexing to find topics and subtopics, papers, as
  well fetching the content via cli, just like david but for knowledge management, plus repo
  initialization so i can create wiki-market-making, wiki-it-security."
- "later i want it can be served: `wiki serve <repo name> port …`"
- Repo: `algoboy-kevin/py-wiki`, public. Scaffold only: no verb implemented yet.

## 2. What it is not

It is not a research-thesis tool (`julian`): no thesis, claims, runs or verdicts. The differences are
the gates: a wiki is checked for schema-valid frontmatter, resolvable links and citations, and a
fresh derived index — never for a falsifiable argument.

## 3. A knowledge repository

```
wiki-<topic>/
├── AGENTS.md            # rules for agents working in this corpus
├── llms.txt             # generated: flat map of every file, one line each
├── notation.md          # canonical symbols and sign conventions
├── WIKI.toml            # manifest: id, slug, title
├── index/topics.md      # generated: topic -> subtopic -> notes & papers
├── index/papers.yaml    # generated: machine-readable catalogue
├── concepts/            # evergreen, synthesised notes
├── papers/notes/        # per-paper structured summaries (<citekey>.md)
├── papers/raw/          # original PDFs (LFS, search-ignored)
└── decisions/           # ADRs: accepted / falsified / superseded
```

Every note is markdown with YAML frontmatter (`id`, `type`, `topics`, `status`, …) and `[[wikilinks]]`
for cross references. `concepts/` is synthesised knowledge; `papers/notes/` records what one author
claimed; `decisions/` records what was adopted or falsified and why.

## 4. The CLI surface (proposed; the contract is S1)

| verb | job |
|---|---|
| `wiki init <name>` | scaffold a knowledge repository: manifest, dirs, templates, AGENTS.md, `notation.md`, git init |
| `wiki new <kind> <title>` | add a note from a per-kind template (concept, paper note, decision); mint its id |
| `wiki index` | rebuild the derived index: `llms.txt`, `index/topics.md`, `index/papers.yaml` |
| `wiki find <query>` | search topics, subtopics, notes and papers; token-efficient text or `--json` |
| `wiki fetch <id>` | print a note body, or one section with `--section <heading>`; `--json` when asked |
| `wiki check` | fail-closed gate; exits 2 on findings, 0 clean |
| `wiki doctor` | what check cannot: unmanaged files, template drift, stale index |
| `wiki serve <repo> --port` | serve the wiki over HTTP for humans (localhost only by default) |

Output is agent-first: `find` emits id, title, one-line summary, path, topics — never the body;
`fetch` returns the body or the requested section.

## 5. Gates

- `wiki check`: frontmatter per kind (required keys, valid types), resolvable `[[wikilinks]]` and
  citations, index freshness (regenerate and diff), notation references. Exit 2 on findings.
- CI: `uv run pytest` on every PR; `david validate/check/doctor` on PRs into `development` only.

## 6. Design rulings (tech-lead consultation, 2026-12-29)

1. **Separate small CLI**, not a mode of `julian` — different object model. Copy py-julian's shell:
   click + hatchling, `src/wiki/`, `docs/` = david model, exit 2 fail-closed. Add PyYAML for
   frontmatter/`papers.yaml`; stdlib `tomllib` for reads, `tomlkit` for writes.
2. **Manifest `WIKI.toml`** (name, domain, version, topics[] taxonomy, notation_file, ignore[]) plus
   a global catalogue `~/.config/wiki/repos.toml` (name -> path) so `wiki serve <repo>` resolves by
   name outside cwd.
3. **Objects**: concepts/<slug>.md, papers/notes/<citekey>.md, papers/raw/<citekey>.pdf (LFS,
   search-ignored), decisions/<id>-<slug>.md, notation.md, AGENTS.md; derived: index/index.json,
   index/topics.md, index/papers.yaml, llms.txt.
4. **Index in-repo** (committed, freshness-gated) — no hidden state, identical in CI and for agents.
5. **Serve = mkdocs-material** behind the `serve` extra, generating a temp mkdocs.yml in cache;
   wikilinks via mkdocs-roamlinks.
6. **Decomposition v0.1.0**: F1/S1 scaffold & check (R1–R3, R8), F2/S2 index & query (R4–R6),
   F3/S3 serve (R7). Cards: PYW-1 scaffold/catalogue/init/doctor -> PYW-2 parser + check ->
   PYW-3 index + freshness + find + fetch -> PYW-4 serve extra + e2e owner flow.
7. **v0.2 backlog**: `wiki new` templates, notation-drift lint, deep doctor, SQLite FTS, Quartz/graph.
