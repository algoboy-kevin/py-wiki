---
id: F1
title: "CLI skeleton and package layout"
layer: "cli"
state: planned
needs: []
optional_needs: []
specs: ["S1"]
requirements: ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]
paths: ["pyproject.toml", "src/wiki/", "tests/"]
blocked: false
body: ""
---

## Outcome

A `wiki` console script (Python 3.11+, click) with `--version` and `--help`, the package layout `src/wiki/`, and a test that pins the CLI"s import set. Every declared verb exists and exits 2 naming its card.

## Boundary

No verb does work yet.
