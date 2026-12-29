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

## 6. Open questions for the spec (S1)

1. Manifest: `WIKI.toml` (owner-scoped, one per repo) and no global catalogue in v0.1.0?
2. Index storage: derived files in-repo (committed, freshness-gated) vs a cache under `~/.cache`.
3. Serve renderer: thin wrapper — mkdocs-material (Python) vs Quartz (Node, backlinks/graph) vs
   docsify (zero-build)? The repo stays plain markdown either way.
4. Frontmatter schema per kind (`concept`, `paper-note`, `decision`) — exact keys and enums.
5. `wiki find` matching: frontmatter topic tags and titles only, or full text? Ranking?
6. Whether `wiki init` also creates a git repository and initial commit.
