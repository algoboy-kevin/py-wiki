---
id: F5
title: "Version visibility"
layer: "serve"
state: planned
needs: ["F3"]
optional_needs: []
specs: ["S5"]
requirements: ["R10"]
paths: ["src/wiki/cli.py","src/wiki/serve.py","tests/"]
blocked: false
body: ""
---

## Outcome

`wiki --version` keeps printing the package version; `wiki serve` passes the running version and the py-wiki repository URL into the site (footer on every page) so a reader sees which wiki version served the wiki and where the project lives.

## Boundary

No publish, no telemetry.
