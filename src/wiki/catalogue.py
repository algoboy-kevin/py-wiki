"""The global catalogue: ~/.config/wiki/repos.toml maps wiki names to repository paths."""

import tomllib
from pathlib import Path

import tomlkit


def catalogue_path() -> Path:
    return Path.home() / ".config" / "wiki" / "repos.toml"


def read_catalogue() -> dict[str, str]:
    path = catalogue_path()
    if not path.exists():
        return {}
    repos = tomllib.loads(path.read_text()).get("repos")
    if not isinstance(repos, dict):
        return {}
    return {str(name): str(value) for name, value in repos.items()}


def register(name: str, repo_path: Path) -> None:
    path = catalogue_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = tomlkit.parse(path.read_text()) if path.exists() else tomlkit.document()
    if "repos" not in doc:
        doc.add("repos", tomlkit.table())
    doc["repos"][name] = str(repo_path.resolve())
    path.write_text(tomlkit.dumps(doc))
