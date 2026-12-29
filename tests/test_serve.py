"""wiki serve: repo resolution, the cache mkdocs.yml, nav and titles, the mkdocs launch, the extra, bad ports."""

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from wiki import __version__, serve
from wiki.cli import main

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"

TITLED_MANIFEST = """name = "wiki-market-making"
title = "Market Making Knowledge"
domain = "market making"
version = "0.1.0"
topics = ["market-making"]
notation_file = "notation.md"
ignore = ["papers/raw/"]
"""


class _Completed:
    returncode = 0


def _capture_launch(monkeypatch) -> list[tuple[list[str], Path]]:
    launched: list[tuple[list[str], Path]] = []

    def fake_run(command, cwd):
        launched.append((list(command), Path(cwd)))
        return _Completed()

    monkeypatch.setattr(subprocess, "run", fake_run)
    return launched


def _config_path() -> Path:
    return Path.home() / ".cache" / "wiki" / "serve" / "wiki-market-making" / "mkdocs.yml"


def _served_config(wiki, monkeypatch) -> dict:
    _capture_launch(monkeypatch)
    result = wiki.cli("serve", "wiki-market-making")
    assert result.exit_code == 0, result.output
    return yaml.safe_load(_config_path().read_text(encoding="utf-8"))


def test_serve_writes_a_cache_mkdocs_yml_and_launches_mkdocs_on_loopback_4200(wiki, monkeypatch):
    launched = _capture_launch(monkeypatch)

    result = wiki.cli("serve", "wiki-market-making")

    config_path = _config_path()
    assert result.exit_code == 0 and config_path.is_file()
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert config == {
        "site_name": "wiki-market-making",
        "docs_dir": str(wiki.repo.resolve()),
        "theme": {"name": "material", "custom_dir": "overrides"},
        "plugins": ["search", "roamlinks"],
        "extra": {"wiki_version": __version__,
                  "repo_url": "https://github.com/algoboy-kevin/py-wiki"},
        "nav": [{"wiki-market-making": "README.md"}, {"Notation": "notation.md"}],
    }
    assert launched == [
        (
            [sys.executable, "-m", "mkdocs", "serve", "-f", str(config_path), "-a", "127.0.0.1:4200"],
            config_path.parent,
        )
    ]
    assert not (wiki.repo / "mkdocs.yml").exists()


def test_serve_resolves_a_catalogued_repo_from_another_directory(wiki, tmp_path, monkeypatch):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    launched = _capture_launch(monkeypatch)

    result = wiki.cli("serve", "wiki-market-making", "--port", "4311", "--host", "0.0.0.0")

    assert result.exit_code == 0
    assert yaml.safe_load(_config_path().read_text(encoding="utf-8"))["docs_dir"] == str(wiki.repo.resolve())
    assert launched[0][0][-1] == "0.0.0.0:4311"


def test_serve_falls_back_to_the_current_directory_when_the_name_is_not_catalogued(wiki, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "uncatalogued-home"))
    _capture_launch(monkeypatch)

    result = wiki.cli("serve", "wiki-market-making")

    assert result.exit_code == 0
    assert yaml.safe_load(_config_path().read_text(encoding="utf-8"))["docs_dir"] == str(wiki.repo.resolve())


def test_serve_exits_2_when_the_repo_is_neither_catalogued_nor_the_cwd(wiki, tmp_path, monkeypatch):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    launched = _capture_launch(monkeypatch)

    result = wiki.cli("serve", "no-such-wiki")

    assert result.exit_code == 2 and "no-such-wiki" in result.output and launched == []


@pytest.mark.parametrize("port_args", [["--port", "0"], ["--port", "65536"], ["--port=-1"]])
def test_port_outside_1_to_65535_exits_2(wiki, monkeypatch, port_args):
    launched = _capture_launch(monkeypatch)

    result = wiki.cli("serve", "wiki-market-making", *port_args)

    assert result.exit_code == 2 and "outside 1-65535" in result.output and launched == []


def test_missing_serve_extra_exits_2(wiki, monkeypatch):
    launched = _capture_launch(monkeypatch)
    monkeypatch.setattr(serve, "has_serve_extra", lambda: False)

    result = wiki.cli("serve", "wiki-market-making")

    assert result.exit_code == 2 and "serve extra" in result.output and "py-wiki[serve]" in result.output
    assert launched == []


def test_serve_extra_declares_mkdocs_material_and_the_roamlinks_plugin():
    project = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    requirements = project["project"]["optional-dependencies"]["serve"]
    names = {
        requirement.split("=")[0].split(">")[0].split("<")[0].split("[")[0].strip() for requirement in requirements
    }
    assert {"mkdocs-material", "mkdocs-roamlinks-plugin"} <= names


def test_site_name_is_the_manifest_title_falling_back_to_the_name_when_empty(wiki, monkeypatch):
    (wiki.repo / "WIKI.toml").write_text(TITLED_MANIFEST, encoding="utf-8")
    titled = _served_config(wiki, monkeypatch)["site_name"]
    (wiki.repo / "WIKI.toml").write_text(
        TITLED_MANIFEST.replace('title = "Market Making Knowledge"', 'title = ""'), encoding="utf-8"
    )
    empty = _served_config(wiki, monkeypatch)["site_name"]

    assert (titled, empty) == ("Market Making Knowledge", "wiki-market-making")


def test_site_name_falls_back_to_the_manifest_name_when_title_is_absent(wiki, monkeypatch):
    config = _served_config(wiki, monkeypatch)

    assert config["site_name"] == "wiki-market-making"


def test_scaffolded_wiki_nav_is_the_titled_home_then_notation(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    repo = tmp_path / "wiki-market-making"
    repo.mkdir()
    monkeypatch.chdir(repo)
    assert CliRunner().invoke(main, ["init", "wiki-market-making"]).exit_code == 0
    stored = tomllib.loads((repo / "WIKI.toml").read_text(encoding="utf-8"))
    _capture_launch(monkeypatch)

    result = CliRunner().invoke(main, ["serve", "wiki-market-making"])

    config = yaml.safe_load(_config_path().read_text(encoding="utf-8"))
    assert result.exit_code == 0 and stored["title"] == "" and config["site_name"] == "wiki-market-making"
    assert config["nav"] == [{"wiki-market-making": "README.md"}, {"Notation": "notation.md"}]


def test_nav_lists_the_titled_home_then_sections_and_never_agents_md_or_the_derived_index(wiki, monkeypatch):
    (wiki.repo / "WIKI.toml").write_text(TITLED_MANIFEST, encoding="utf-8")
    wiki.seed()
    wiki.cli("index")

    config = _served_config(wiki, monkeypatch)

    nav = config["nav"]
    assert nav[0] == {"Market Making Knowledge": "README.md"} and "AGENTS.md" not in yaml.safe_dump(nav)
    assert nav == [
        {"Market Making Knowledge": "README.md"},
        {"Concepts": [{"Markout": "concepts/markout.md"}]},
        {"Papers": [{"Avellaneda-Stoikov 2008": "papers/notes/avellaneda-stoikov-2008.md"}]},
        {"Decisions": [{"Adopt Avellaneda-Stoikov": "decisions/dec-001-adopt-avellaneda.md"}]},
        {"Notation": "notation.md"},
    ]
    assert "index/" not in yaml.safe_dump(nav)


CONCEPT_PAGES = {
    "concepts/titled.md": "concepts/titled/index.html",
    "concepts/headed.md": "concepts/headed/index.html",
    "concepts/bare.md": "concepts/bare/index.html",
}


def _rendered_title(path: Path) -> str:
    match = re.search(r"<title>(.*?)</title>", path.read_text(encoding="utf-8"))
    assert match is not None
    return match.group(1)


def test_note_title_drives_the_nav_label_page_title_and_index_title_with_fallbacks(wiki, tmp_path):
    (wiki.repo / "WIKI.toml").write_text(TITLED_MANIFEST, encoding="utf-8")
    wiki.concept(filename="titled.md", title="Custom Title", body="# Heading Ignored\n\nText.\n")
    wiki.concept(filename="headed.md", body="# From Heading\n\nText.\n")
    wiki.concept(filename="bare.md", body="No heading at all.\n")
    wiki.cli("index")
    config_path = serve.render_config(wiki.repo, tmp_path / "serve-config")
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    site_dir = tmp_path / "rendered-site"

    build = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "-f", str(config_path), "-d", str(site_dir)],
        capture_output=True,
        text=True,
        env={**os.environ, "NO_MKDOCS_2_WARNING": "1"},
    )

    assert build.returncode == 0, build.stderr
    nav_labels = {path: label for entry in config["nav"][1]["Concepts"] for label, path in entry.items()}
    index_titles = {
        entry["path"]: entry["title"]
        for entry in json.loads((wiki.repo / "index" / "index.json").read_text(encoding="utf-8"))["notes"]
    }
    page_titles = {
        note: _rendered_title(site_dir / page).removesuffix(" - Market Making Knowledge")
        for note, page in CONCEPT_PAGES.items()
    }
    expected = {"concepts/titled.md": "Custom Title", "concepts/headed.md": "From Heading", "concepts/bare.md": "bare"}

    assert nav_labels == index_titles == page_titles == expected


def test_rendered_home_page_title_is_the_manifest_title(wiki, tmp_path):
    (wiki.repo / "WIKI.toml").write_text(TITLED_MANIFEST, encoding="utf-8")
    config_path = serve.render_config(wiki.repo, tmp_path / "serve-config")
    site_dir = tmp_path / "rendered-site"

    build = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "-f", str(config_path), "-d", str(site_dir)],
        capture_output=True,
        text=True,
        env={**os.environ, "NO_MKDOCS_2_WARNING": "1"},
    )

    assert build.returncode == 0, build.stderr
    home_title = _rendered_title(site_dir / "index.html")
    assert home_title == "Market Making Knowledge"


def test_ignored_paths_never_appear_in_the_nav(wiki, monkeypatch):
    ignored = TITLED_MANIFEST.replace(
        'ignore = ["papers/raw/"]',
        'ignore = ["papers/raw/", "concepts/archive/", "decisions/"]',
    )
    (wiki.repo / "WIKI.toml").write_text(ignored, encoding="utf-8")
    wiki.concept(filename="kept.md", body="# Kept\n\nText.\n")
    wiki.concept(filename="archive/old.md", note_id="old", body="# Old\n\nText.\n")
    wiki.decision()

    config = _served_config(wiki, monkeypatch)

    nav = config["nav"]
    assert nav[1] == {"Concepts": [{"Kept": "concepts/kept.md"}]} and "archive" not in yaml.safe_dump(nav) and "decisions/" not in yaml.safe_dump(nav)


def _build_site(config_path: Path, site_dir: Path) -> Path:
    build = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "-f", str(config_path), "-d", str(site_dir)],
        capture_output=True,
        text=True,
        env={**os.environ, "NO_MKDOCS_2_WARNING": "1"},
    )
    assert build.returncode == 0, build.stderr
    return site_dir


def test_served_config_carries_the_running_wiki_version_and_repo_url(wiki, monkeypatch):
    import wiki as wiki_package

    config = _served_config(wiki, monkeypatch)

    assert config["extra"] == {"wiki_version": wiki_package.__version__, "repo_url": "https://github.com/algoboy-kevin/py-wiki"}


def test_rendered_pages_footer_shows_the_running_wiki_version_and_repo_link(wiki, tmp_path, monkeypatch):
    import wiki as wiki_package

    monkeypatch.setattr(wiki_package, "__version__", "9.9.9")
    wiki.concept()
    config_path = serve.render_config(wiki.repo, tmp_path / "serve-config")
    site_dir = _build_site(config_path, tmp_path / "rendered-site")

    for page in (site_dir / "index.html", site_dir / "concepts" / "markout" / "index.html"):
        html = page.read_text(encoding="utf-8")
        assert "wiki v9.9.9" in html and '<a href="https://github.com/algoboy-kevin/py-wiki"' in html
        assert "github.com/algoboy-kevin/py-wiki</a>" in html


def test_configured_extra_tracks_a_newer_installed_version_without_re_scaffolding(wiki, tmp_path, monkeypatch):
    import wiki as wiki_package

    installed_version = wiki_package.__version__
    (wiki.repo / "WIKI.toml").write_text(TITLED_MANIFEST, encoding="utf-8")
    config_dir = tmp_path / "serve-config"
    first = serve.render_config(wiki.repo, config_dir)
    first_version = yaml.safe_load(first.read_text(encoding="utf-8"))["extra"]["wiki_version"]
    monkeypatch.setattr(wiki_package, "__version__", "0.2.0")
    second = serve.render_config(wiki.repo, config_dir)
    site_dir = _build_site(second, tmp_path / "rendered-site")

    assert first_version == installed_version
    assert yaml.safe_load(second.read_text(encoding="utf-8"))["extra"]["wiki_version"] == "0.2.0"
    assert "wiki v0.2.0" in (site_dir / "index.html").read_text(encoding="utf-8")
