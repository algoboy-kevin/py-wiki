---
id: F7
title: "wiki serve"
layer: "serve"
state: planned
needs: ["F1", "F4"]
optional_needs: []
specs: ["S1"]
requirements: ["R7"]
paths: ["src/wiki/serve.py", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki serve <repo> --port <n> [--host <h>]` serves the rendered notes over HTTP, 127.0.0.1 by default.

## Boundary

Thin wrapper over one renderer; no publish, no remote.
