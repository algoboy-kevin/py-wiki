---
id: F1
title: "Scaffold and check"
layer: "model"
state: in_progress
needs: []
optional_needs: []
specs: ["S1"]
requirements: ["R1", "R2", "R3", "R8"]
paths: ["src/wiki/", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki init` (WIKI.toml, catalogue registration, layout), the YAML-frontmatter parser and per-type schema, `wiki check` (fail-closed) and a minimal `wiki doctor`.

## Boundary

No index, no query, no serve.
