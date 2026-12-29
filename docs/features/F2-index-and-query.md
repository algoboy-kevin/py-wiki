---
id: F2
title: "Index and query"
layer: "query"
state: shipped
needs: ["F1"]
optional_needs: []
specs: ["S2"]
requirements: ["R4", "R5", "R6"]
paths: ["src/wiki/", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki index` (index/index.json, index/topics.md, index/papers.yaml, llms.txt) with the freshness gate in `wiki check`; `wiki find` and `wiki fetch --section`.

## Boundary

Read-only queries; no network.
