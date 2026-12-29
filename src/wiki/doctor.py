"""Report what wiki check cannot: broken catalogue entries and unbuilt derived indexes."""

import tomllib
from pathlib import Path

from wiki import catalogue


def collect_notices(cwd: Path) -> list[str]:
    notices: list[str] = []
    checked: set[Path] = set()

    for name, raw_path in catalogue.read_catalogue().items():
        repo = Path(raw_path)
        if not repo.exists():
            notices.append(f"notice: catalogue entry '{name}' points at a missing path: {raw_path}")
            continue
        resolved = repo.resolve()
        checked.add(resolved)
        notices.extend(_index_notices(name, repo))

    resolved_cwd = cwd.resolve()
    manifest = cwd / "WIKI.toml"
    if manifest.exists() and resolved_cwd not in checked:
        notices.extend(_index_notices(_manifest_name(manifest, cwd), cwd))

    return notices


def _manifest_name(manifest: Path, repo: Path) -> str:
    name = tomllib.loads(manifest.read_text()).get("name")
    return name if isinstance(name, str) and name else repo.name


def _index_notices(name: str, repo: Path) -> list[str]:
    if not (repo / "WIKI.toml").exists():
        return []
    if (repo / "index" / "index.json").exists():
        return []
    return [f"notice: {name}: missing derived index (no index/index.json at {repo})"]
