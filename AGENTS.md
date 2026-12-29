# py-wiki — rules for an agent working here

`py-wiki` is the `wiki` CLI: knowledge repositories (a markdown corpus with YAML frontmatter and
`[[wikilinks]]`) that are initialised, indexed, searched, fetched, checked and served by a tool
that holds no domain knowledge. The product brief is `docs/supporting/DOC1-py-wiki-brief.md` (DOC1).
Read it before changing behaviour.

## Non-negotiables

- **The scaffold stays a scaffold until its card lands.** A declared verb that is not implemented
  exits `2` and names its card. Never let a verb return success without doing what the brief promises,
  and never implement a verb outside a card.
- **The CLI stays cheap.** `src/wiki/cli.py` imports `click` and the standard library only; heavier
  modules are imported inside the command that needs them. `tests/test_cli.py` asserts the import set —
  fix the code, never the assertion.
- **A wiki repository is plain markdown.** No database of truth, no sidecar JSON beside the authored
  files; the derived index is a cache that `wiki check` keeps honest.
- **`wiki check` fails closed** (exit 2 on findings, 0 on clean); `wiki doctor` reports what check
  cannot. Warnings never fail a build.
- **No network at rest.** `check`, `doctor`, `index`, `find` and `fetch` work offline. `serve` binds
  localhost only unless `--host` is explicit.
- **Hermetic scaffolds.** A `wiki init` repository carries no dependency on this package at rest: its
  files are plain markdown plus its own checker invocation.

## Branch model and gates

- `main` is released state; `development` is the next release; task branches are `<pfx>/<CARD>-<slug>`
  and `pm-<slug>` for owner-instructed PM work. Never push to `main`; every change is a PR into
  `development`.
- Gates: `uv run pytest`, and on PRs into `development` only — `david validate`, `david check`,
  `david doctor`. Job names are the branch-protection contexts.
- Status lives in `README.md` (Status / known limits) and `CHANGELOG.md`; this file is a static guide
  and never a log. Report instead of improvising.

<!-- david:begin template=1 sha256=b3ff0dd027ae0dde -->
# Working in this repository with david

This text is managed by `david`: `init` refreshes everything between its
markers. Your task card is the authority for which files you may change.

## What is where

Product files live under the docs root named in `.david/config.yaml` — read
that file first (`docs_root` defaults to `docs`). One item is one file whose
name starts with its ID: `R` requirements, `F` features, `S` specs, `REV`
reviews, `DOC` supporting documents. IDs are a kind letter and a number, such
as `R12`; a child is `R12.1`. The config also names active card statuses,
approval gates and phases. Schemas are in `.david/schema/`.

## Read the files, not your memory

`ls`, `grep` and `cat` are enough: `grep -R '^id: R12' docs`, then `cat` the
file. Read the requirement's statements and criteria; read a feature's needs
and criteria. Evidence is quoted text plus `file:line` at a named revision —
the word `passed` alone is never evidence. Shortcuts such as `david show R12`,
`list`, `graph`, `trace` and `check` are optional; the files are the truth.

## The loop: validate, check, decide

1. `david validate` — fix the field and fix named in each error, then re-run.
2. `david check` — resolve broken references, duplicate IDs, cycles and
   state gates. A pending high-severity review blocks the items it names.
3. Decide what is unblocked from `david next` and the rules in the docs.
   Work one card. By default edit no product file unless the card names it.
4. Re-run `validate` and `check`. Never write a state such as `verified`
   without its evidence, and never rewrite a state silently.

## When to stop

If docs and code disagree, a card is ambiguous, a choice is irreversible or
outside your write roots, or a review item is pending: stop and raise a
review item instead of choosing. Do not invent evidence, loosen an assertion
or skip a gate to get green. Do not create plan, progress or report files;
report in the card or your final message.

For depth, read `.david/guides/items.md`, `reviews.md` and `workflow.md`.
<!-- david:end -->
