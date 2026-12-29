"""wiki serve: repo resolution, the cache mkdocs.yml, the mkdocs launch, the extra, and bad ports."""

import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

from wiki import serve

PYPROJECT = Path(__file__).resolve().parents[1] / "pyproject.toml"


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


def test_serve_writes_a_cache_mkdocs_yml_and_launches_mkdocs_on_loopback_4200(wiki, monkeypatch):
    launched = _capture_launch(monkeypatch)

    result = wiki.cli("serve", "wiki-market-making")

    config_path = _config_path()
    assert result.exit_code == 0 and config_path.is_file()
    assert yaml.safe_load(config_path.read_text(encoding="utf-8")) == {
        "site_name": "wiki-market-making",
        "docs_dir": str(wiki.repo.resolve()),
        "theme": {"name": "material"},
        "plugins": ["search", "roamlinks"],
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
