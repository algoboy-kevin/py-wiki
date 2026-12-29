---
id: S5
title: "Version visibility in the served site"
summary: "The served wiki names the wiki CLI version that built it and links the py-wiki repository; wiki --version prints the package version."
state: implemented
requirements: ["R10"]
needs: []
paths: ["src/wiki/serve.py","tests/"]
blocked: false
body: ""
---

## Rules

1. `wiki --version` prints `wiki, version <X.Y.Z>` from the package (`wiki.__version__`, the same value as `pyproject.toml`).
2. `wiki serve` renders the running `wiki.__version__` into the site — e.g. `mkdocs.yml` `extra.wiki_version` + the theme footer (`wiki v<X.Y.Z> — github.com/algoboy-kevin/py-wiki`) — never a hard-coded string.
3. The footer links to https://github.com/algoboy-kevin/py-wiki ("if you like this project").
4. The value is read at serve time, so `wiki serve` from a newer install shows the newer version without a scaffold change.
