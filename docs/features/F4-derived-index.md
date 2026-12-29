---
id: F4
title: "derived index"
layer: "index"
state: planned
needs: ["F1", "F3"]
optional_needs: []
specs: ["S1"]
requirements: ["R4"]
paths: ["src/wiki/index.py", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki index` regenerates `llms.txt`, `index/topics.md` and `index/papers.yaml` from note frontmatter, deterministically.

## Boundary

Rewrites the derived files only, never a note.
