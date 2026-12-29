---
id: S1
title: "The wiki repository contract and CLI surface"
summary: "The files a wiki repository holds, the frontmatter schema per kind, the derived index and the CLI verbs with their exit codes."
state: draft
requirements: ["R1","R2","R3","R4","R5","R6","R7","R8"]
needs: []
paths: ["src/wiki/","tests/"]
blocked: false
body: ""
---

## Status

Draft — pending the tech-lead design consultation. Open questions are listed in DOC1 §6: manifest
name, index storage, serve renderer, frontmatter keys per kind, find matching/ranking, whether
`wiki init` creates a git repository.

## The repository layout (target)

    WIKI.toml               manifest: id (slug), title, schema version
    AGENTS.md               rules for agents working in the corpus
    notation.md             canonical symbols and sign conventions
    llms.txt                generated: one line per file
    index/topics.md         generated: topic -> subtopic -> notes
    index/papers.yaml       generated: machine-readable paper catalogue
    concepts/               evergreen synthesized notes
    papers/notes/           per-paper notes (<citekey>.md)
    papers/raw/             original PDFs (LFS, search-ignored)
    decisions/              ADRs: accepted / falsified / superseded

## CLI verbs

    wiki init <name>                              scaffold a wiki repository
    wiki new <kind> <title>                       add a note from the kind's template
    wiki index                                    rebuild the derived index
    wiki find <query> [--json]                    search topics, subtopics, papers
    wiki fetch <id> [--section <heading>] [--json] print a note body or one section
    wiki check                                    fail-closed gate (exit 2 on findings)
    wiki doctor                                   notices check does not fail on
    wiki serve <repo> --port <n> [--host <h>]     serve the wiki over HTTP

Exit codes: 0 success/clean; 1 find with no match; 2 usage error or check findings.
