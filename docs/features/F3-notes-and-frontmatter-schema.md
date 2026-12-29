---
id: F3
title: "notes and frontmatter schema"
layer: "model"
state: planned
needs: ["F1"]
optional_needs: []
specs: ["S1"]
requirements: ["R2"]
paths: ["src/wiki/notes.py", "src/wiki/frontmatter.py", "tests/"]
blocked: false
body: ""
---

## Outcome

Per-kind frontmatter schemas (concept, paper-note, decision) and `wiki new <kind> <title>` writing a note from the kind"s template with a minted id and slug filename.

## Boundary

No check of links or the index here.
