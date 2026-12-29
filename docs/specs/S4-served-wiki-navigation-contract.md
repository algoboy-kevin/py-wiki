---
id: S4
title: "The served wiki navigation contract"
summary: "site_name and nav from metadata: manifest title, note frontmatter title, AGENTS.md excluded, ignore honoured."
state: implemented
requirements: ["R9"]
needs: []
paths: ["src/wiki/serve.py","src/wiki/schema.py","tests/"]
blocked: false
body: ""
---

## Rules

1. `site_name` = `WIKI.toml` `title` when present, else `name`.
2. `nav:` is generated explicitly: `Home: README.md` labelled with the manifest title, then `Concepts`, `Papers`, `Decisions`, `Notation`; `AGENTS.md` and any path under `ignore` are never listed; derived `index/` files are excluded (or last).
3. Note pages are labelled by frontmatter `title` (optional) → first heading → slug.
4. `index.json` `title` uses the same frontmatter `title` → first heading → slug order.
5. `wiki init` writes `title = ""` (placeholder) in WIKI.toml and a README whose H1 is not the slug.
