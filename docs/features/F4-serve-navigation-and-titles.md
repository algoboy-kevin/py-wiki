---
id: F4
title: "Serve navigation and titles"
layer: "serve"
state: shipped
needs: ["F3"]
optional_needs: []
specs: ["S4"]
requirements: ["R9"]
paths: ["src/wiki/serve.py","src/wiki/schema.py","src/wiki/scaffold.py","src/wiki/index.py","tests/"]
blocked: false
body: ""
---

## Outcome

`wiki serve` writes an explicit `nav:` (home from README titled by the manifest title, Concepts, Papers, Decisions, Notation; AGENTS.md and ignored paths excluded); note frontmatter gains an optional `title` used for the nav label, page title and `index.json`.

## Boundary

No change to the note schema beyond the optional `title`; no publish.
