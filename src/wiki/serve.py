"""Serve a wiki repository through MkDocs Material behind the optional serve extra."""

import importlib.metadata
import importlib.util
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

from wiki import catalogue, scaffold

ROAMLINKS_PLUGIN = "roamlinks"


class ServeError(Exception):
    """wiki serve cannot run: an invalid port, an unresolved repo or a missing serve extra."""


def cache_root() -> Path:
    xdg_cache = os.environ.get("XDG_CACHE_HOME")
    return (Path(xdg_cache) if xdg_cache else Path.home() / ".cache") / "wiki"


def validate_port(port: int) -> None:
    if not 1 <= port <= 65535:
        raise ServeError(f"port {port} is outside 1-65535")


def resolve_repo(name: str, cwd: Path) -> Path:
    catalogued = catalogue.read_catalogue().get(name)
    if catalogued is not None:
        repo = Path(catalogued)
        if not (repo / scaffold.MANIFEST_FILE).is_file():
            raise ServeError(f"catalogue entry '{name}' points at {repo}, which holds no {scaffold.MANIFEST_FILE}")
        return repo.resolve()
    if (cwd / scaffold.MANIFEST_FILE).is_file():
        return cwd.resolve()
    raise ServeError(
        f"no wiki repository named '{name}' in the catalogue, and {cwd} holds no {scaffold.MANIFEST_FILE}"
    )


def has_serve_extra() -> bool:
    if importlib.util.find_spec("mkdocs") is None or importlib.util.find_spec("material") is None:
        return False
    plugin_names = {entry_point.name for entry_point in importlib.metadata.entry_points(group="mkdocs.plugins")}
    return ROAMLINKS_PLUGIN in plugin_names


def require_serve_extra() -> None:
    if not has_serve_extra():
        raise ServeError("the serve extra is missing — install it with `uv tool install 'py-wiki[serve]'`")


def render_config(repo: Path, config_dir: Path) -> Path:
    config_dir.mkdir(parents=True, exist_ok=True)
    config_path = config_dir / "mkdocs.yml"
    config = {
        "site_name": _manifest_name(repo),
        "docs_dir": str(repo),
        "theme": {"name": "material"},
        "plugins": ["search", ROAMLINKS_PLUGIN],
    }
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    return config_path


def serve_repo(repo_name: str, cwd: Path, port: int, host: str) -> int:
    validate_port(port)
    repo = resolve_repo(repo_name, cwd)
    require_serve_extra()
    config_path = render_config(repo, cache_root() / "serve" / repo.name)
    command = [sys.executable, "-m", "mkdocs", "serve", "-f", str(config_path), "-a", f"{host}:{port}"]
    return subprocess.run(command, cwd=config_path.parent).returncode


def _manifest_name(repo: Path) -> str:
    name = tomllib.loads((repo / scaffold.MANIFEST_FILE).read_text()).get("name")
    return name if isinstance(name, str) and name else repo.name
