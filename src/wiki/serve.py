"""Serve a wiki repository through MkDocs Material behind the optional serve extra."""

import importlib.metadata
import importlib.util
import os
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml

import wiki
from wiki import catalogue, scaffold
from wiki.index import ignored_prefixes, is_ignored
from wiki.notes import page_title

ROAMLINKS_PLUGIN = "roamlinks"
HOME_PAGE = "README.md"
NOTATION_LABEL = "Notation"
DEFAULT_NOTATION_FILE = "notation.md"
NOTE_SECTIONS = (("Concepts", "concepts"), ("Papers", "papers/notes"), ("Decisions", "decisions"))
REPO_URL = "https://github.com/algoboy-kevin/py-wiki"
FOOTER_OVERRIDE_DIR = "overrides"
FOOTER_PARTIAL = """<div class="md-copyright">
  <div class="md-copyright__highlight">
    wiki v{{ config.extra.wiki_version }} — <a href="{{ config.extra.repo_url }}" target="_blank" rel="noopener">{{ config.extra.repo_url | replace("https://", "") }}</a>
  </div>
</div>
"""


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
    _write_footer_override(config_dir)
    config_path = config_dir / "mkdocs.yml"
    manifest = _load_manifest(repo)
    site_title = _site_title(repo, manifest)
    config = {
        "site_name": site_title,
        "docs_dir": str(repo),
        "theme": {"name": "material", "custom_dir": FOOTER_OVERRIDE_DIR},
        "plugins": ["search", ROAMLINKS_PLUGIN],
        "extra": {"wiki_version": wiki.__version__, "repo_url": REPO_URL},
        "nav": _render_nav(repo, manifest, site_title),
    }
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    return config_path


def _write_footer_override(config_dir: Path) -> None:
    partials = config_dir / FOOTER_OVERRIDE_DIR / "partials"
    partials.mkdir(parents=True, exist_ok=True)
    (partials / "copyright.html").write_text(FOOTER_PARTIAL, encoding="utf-8")


def serve_repo(repo_name: str, cwd: Path, port: int, host: str) -> int:
    validate_port(port)
    repo = resolve_repo(repo_name, cwd)
    require_serve_extra()
    config_path = render_config(repo, cache_root() / "serve" / repo.name)
    command = [sys.executable, "-m", "mkdocs", "serve", "-f", str(config_path), "-a", f"{host}:{port}"]
    return subprocess.run(command, cwd=config_path.parent).returncode


def _load_manifest(repo: Path) -> dict:
    return tomllib.loads((repo / scaffold.MANIFEST_FILE).read_text(encoding="utf-8"))


def _site_title(repo: Path, manifest: dict) -> str:
    title = manifest.get("title")
    if isinstance(title, str) and title.strip():
        return title.strip()
    name = manifest.get("name")
    return name.strip() if isinstance(name, str) and name.strip() else repo.name


def _render_nav(repo: Path, manifest: dict, site_title: str) -> list[dict]:
    ignored = ignored_prefixes(manifest)
    entries: list[dict] = []
    home = _page_entry(repo, HOME_PAGE, site_title, ignored)
    if home is not None:
        entries.append(home)
    for label, directory in NOTE_SECTIONS:
        pages = _section_entries(repo, directory, ignored)
        if pages:
            entries.append({label: pages})
    notation = _page_entry(repo, _notation_file(manifest), NOTATION_LABEL, ignored)
    if notation is not None:
        entries.append(notation)
    return entries


def _page_entry(repo: Path, relative_path: str, label: str, ignored: tuple[str, ...]) -> dict | None:
    if any(is_ignored(relative_path, prefix) for prefix in ignored):
        return None
    if not (repo / relative_path).is_file():
        return None
    return {label: relative_path}


def _section_entries(repo: Path, directory: str, ignored: tuple[str, ...]) -> list[dict]:
    root = repo / directory
    if not root.is_dir():
        return []
    entries: list[dict] = []
    for path in sorted(root.rglob("*.md")):
        relative_path = path.relative_to(repo).as_posix()
        if any(is_ignored(relative_path, prefix) for prefix in ignored):
            continue
        entries.append({page_title(path): relative_path})
    return entries


def _notation_file(manifest: dict) -> str:
    notation_file = manifest.get("notation_file")
    if isinstance(notation_file, str) and notation_file.strip():
        return notation_file.strip()
    return DEFAULT_NOTATION_FILE
