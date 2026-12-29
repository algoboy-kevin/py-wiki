---
id: F6
title: "check and doctor"
layer: "gate"
state: planned
needs: ["F1", "F3", "F4"]
optional_needs: []
specs: ["S1"]
requirements: ["R3", "R8"]
paths: ["src/wiki/check.py", "src/wiki/doctor.py", "tests/"]
blocked: false
body: ""
---

## Outcome

`wiki check` fails closed on frontmatter, unresolved links/citations, duplicate ids and stale index (exit 2), 0 on clean; `wiki doctor` reports unmanaged files and missing index.

## Boundary

Never mutates the repository.
