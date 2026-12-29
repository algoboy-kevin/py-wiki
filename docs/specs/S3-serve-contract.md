---
id: S3
title: "Serve contract"
summary: "How `wiki serve` resolves a repo and serves it through the renderer behind an optional extra."
state: implemented
requirements: ["R7"]
needs: []
paths: ["src/wiki/","tests/"]
blocked: false
body: ""
---

`wiki serve <repo> [--port 4200] [--host 127.0.0.1]` resolves `<repo>` from the catalogue (or the
current directory), writes a temporary `mkdocs.yml` in a cache directory (the repo stays plain
markdown) and runs `mkdocs serve -a host:port`. mkdocs-material and the wikilink plugin live behind the
`serve` extra (`py-wiki[serve]`), so the core install stays click + PyYAML (+ tomlkit).
A port outside 1-65535, or a missing extra, exits 2 with a clear message.
