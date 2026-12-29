---
id: F5
title: "find and fetch"
layer: "query"
state: planned
needs: ["F1", "F4"]
optional_needs: []
specs: ["S1"]
requirements: ["R5", "R6"]
paths: ["src/wiki/find.py", "src/wiki/fetch.py", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki find <query>` (text, one line per match; `--json`) and `wiki fetch <id> [--section <heading>]`.

## Boundary

Read-only; no network.
