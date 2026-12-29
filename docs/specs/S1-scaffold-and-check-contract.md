---
id: S1
title: "Scaffold and check contract"
summary: "What WIKI.toml holds, the frontmatter schema per note type, the layout, the catalogue and the findings `wiki check` reports."
state: draft
requirements: ["R1", "R2", "R3", "R8"]
needs: []
paths: ["src/wiki/","tests/"]
blocked: false
body: ""
---

## The layout `wiki init` writes

    WIKI.toml               manifest: name, domain, version, topics[] (taxonomy), notation_file, ignore[]
    AGENTS.md               rules for agents working in the corpus
    notation.md             canonical symbols and sign conventions
    llms.txt                generated (R4)
    index/                  derived: index.json, topics.md, papers.yaml (R4)
    concepts/<slug>.md      type: concept
    papers/notes/<citekey>.md  type: paper
    papers/raw/<citekey>.pdf   immutable, LFS, ignored by search and gates
    decisions/<id>-<slug>.md   type: decision

## Frontmatter

`id`, `type`, `topics[]`, `status`, `summary` on every note — plus `assumptions[]` on concept/paper when
relevant and `raw:` on a paper note. `status` enums: concept `active|draft|deprecated`; decision
`accepted|falsified|superseded`. Every topic must appear in `WIKI.toml`'s taxonomy.

## Catalogue

`~/.config/wiki/repos.toml` — `name -> path`, written by `wiki init`, read by `wiki serve` (R7) and
`wiki doctor` (R8). A name resolves to exactly one path.

## `wiki check` findings (exit 2)

manifest and required dirs present; frontmatter schema per type; unique ids; topics in taxonomy;
`[[wikilink]]` -> an id or path in the repo; declared `raw:` exists (an unclaimed PDF is a notice);
derived index freshness (S2). Clean repository -> exit 0.
