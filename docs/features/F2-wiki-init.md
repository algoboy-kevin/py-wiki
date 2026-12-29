---
id: F2
title: "wiki init"
layer: "scaffold"
state: planned
needs: ["F1"]
optional_needs: []
specs: ["S1"]
requirements: ["R1"]
paths: ["src/wiki/init.py", "src/wiki/templates/", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki init <name>` writes a knowledge repository: `WIKI.toml`, `AGENTS.md`, `notation.md`, the directory tree, per-kind note templates and the generated-index placeholders. Refuses when a `WIKI.toml` already exists.

## Boundary

Writes text only; creates no remote and pushes nothing.
