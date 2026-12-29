---
id: F3
title: "Serve"
layer: "serve"
state: planned
needs: ["F2"]
optional_needs: []
specs: ["S3"]
requirements: ["R7"]
paths: ["src/wiki/", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki serve <repo> [--port] [--host]` — a thin mkdocs-material wrapper behind the `serve` extra; `<repo>` resolves from the catalogue.

## Boundary

No publish, no remote.
