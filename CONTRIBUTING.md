# Contributing to py-wiki

## Branch model

| branch | role |
|---|---|
| `main` | released state; protected; only a `development → main` release PR lands |
| `development` | the next release; protected; every task PR targets it |
| `<pfx>/<CARD>-<slug>` | one task branch |
| `pm-<slug>` | owner-instructed PM work |

Never push to `main`. Every change is a PR into `development`, green gates, squash-merge.

## Gates

```
uv run pytest                       # logic lane
david validate && david check && david doctor   # product model (PRs into development only)
```

Job names in `.github/workflows/gates.yml` are the branch-protection contexts.

## Task loop

1. Read the card and its requirement(s) in `docs/requirements/`.
2. Branch from `origin/development`.
3. Implement, test, add evidence to the criterion (`david pass R<n>.<m> --evidence ... --path ...`).
4. PR into `development`; paste the gate output; never self-merge.

## Product model

`docs/` is the david workspace: `requirements/` (YAML, `R<n>`), `features/` (F), `specs/` (S),
`supporting/` (DOC), `reviews/` (REV). Every requirement criterion carries a state and, when passed,
quoted-text evidence at a `path:line`. A requirement moved to `in_progress` needs an approved spec.

## Release

A release is a `development → main` PR plus a version commit and tag; `CHANGELOG.md` gets the
release block before the tag.
