# py-wiki — the `wiki` CLI for knowledge repositories

`py-wiki` manages **knowledge repositories**: plain-markdown corpora (concepts, paper notes,
decisions, notation) that are initialised, indexed, searched, fetched, validated and served by a
single CLI — for agents and humans alike.

A knowledge repo is not a research thesis (that is `julian`). It has no runs and no verdicts: it is
a growing, cross-referenced body of knowledge on a topic — `wiki-market-making`,
`wiki-it-security` — with the same three gates everywhere: valid frontmatter, resolvable links, a
fresh index.

```
wiki init wiki-market-making          # scaffold a knowledge repository
wiki index                            # rebuild the derived index
wiki find "markout"                   # search topics, subtopics, papers (text or --json)
wiki fetch avellaneda-stoikov-2008    # print a note, or one section of it
wiki check                            # fail-closed gate: schema, links, citations, index freshness
wiki serve wiki-market-making --port 4200   # serve the wiki for humans (localhost only)
```

## A wiki repository

```
wiki-<topic>/
├── AGENTS.md            # rules for agents working in this corpus
├── llms.txt             # generated: flat map of every file, one line each
├── notation.md          # canonical symbols and sign conventions
├── WIKI.toml            # the manifest: id, slug, title
├── index/
│   ├── index.json       # generated: every note with id, title, type, topics, path, summary
│   ├── topics.md        # generated: topic -> subtopic -> notes & papers
│   └── papers.yaml      # generated: machine-readable catalogue
├── concepts/            # evergreen, synthesised knowledge (one topic per file)
├── papers/
│   ├── notes/           # per-paper structured summaries (<citekey>.md)
│   └── raw/             # original PDFs (LFS, never searched)
└── decisions/           # ADRs: accepted / falsified / superseded
```

Every markdown note carries YAML frontmatter (`id`, `type`, `topics`, `status`, …) and uses
`[[wikilinks]]` for cross references.

## Install

```
uv tool install git+https://github.com/algoboy-kevin/py-wiki
```

## Commands

| command | what it does |
|---|---|
| `wiki init <name>` | scaffold a new knowledge repository |
| `wiki index` | rebuild `index/index.json`, `index/topics.md`, `index/papers.yaml`, `llms.txt` |
| `wiki find <query>` | search topics, subtopics and papers; token-efficient text or `--json` |
| `wiki fetch <id>` | print a note body, or `--section <heading>` |
| `wiki check` | fail-closed gate; exits 2 on findings |
| `wiki doctor` | report what check cannot: unmanaged files, stale index |
| `wiki serve <repo> --port` | serve the wiki over HTTP for humans (thin renderer wrapper) |

## Status / known limits

- v0.1.0 in progress: `wiki init` (scaffold + catalogue registration), `wiki check` (fail-closed
  gate over manifest, per-type frontmatter schema for concept/paper/decision, unique ids, topic
  taxonomy, wikilink resolution, declared `raw:` PDFs and derived-index freshness; exits 2 on
  findings), `wiki index` (deterministic `index/index.json`, `index/topics.md`,
  `index/papers.yaml`, `llms.txt`), `wiki find` (compact rows or `--json`, exit 1 on no match),
  `wiki fetch` (body or `--section`, exit 2 on an unknown id) and a minimal `wiki doctor`
  (catalogue entries pointing at a missing path, missing derived index) are implemented; `serve`
  still exits `2` and names its card.
- The derived index subtopic axis is read from hierarchical topics (`topic/subtopic`); a topic
  with no notes is listed as `(no notes)`.
- `wiki check` treats a wiki with no derived files at all as unindexed (`wiki doctor` reports the
  missing index) and reports a stale index only once some derived file exists.
- Product brief: `docs/supporting/DOC1-py-wiki-brief.md`; the corpus lives in `docs/`.
- v0.1.0 scope: `init`, `index`, `find`, `fetch`, `check`, `doctor`, `serve`. `wiki new` (note
  templates), notation-drift lint, deep `doctor` and a graph view are v0.2 backlog.
