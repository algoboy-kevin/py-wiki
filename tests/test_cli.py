"""The CLI surface: version, help, and the scaffold's fail-closed verbs."""

import subprocess
import sys

import click
from click.testing import CliRunner

from wiki import __version__
from wiki.cli import VERBS, main


def test_version():
    r = CliRunner().invoke(main, ["--version"])
    assert r.exit_code == 0
    assert __version__ in r.output


def test_help_lists_every_verb():
    r = CliRunner().invoke(main, ["--help"])
    assert r.exit_code == 0
    for verb in VERBS:
        assert verb in r.output


def test_every_declared_verb_exits_2_and_names_its_card():
    runner = CliRunner()
    args = {
        "init": ["wiki-x"],
        "new": ["concept", "t"],
        "index": [],
        "find": ["q"],
        "fetch": ["id"],
        "check": [],
        "doctor": [],
        "serve": ["wiki-x"],
    }
    for verb, extra in args.items():
        r = runner.invoke(main, [verb, *extra])
        assert r.exit_code == 2, verb
        assert VERBS[verb] in r.output, verb


def test_import_set_is_click_and_stdlib_only():
    code = "import wiki.cli, sys; print(sorted(m for m in sys.modules if m.split('.')[0] not in sys.stdlib_module_names and m != '__main__'))"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    third_party = [m for m in eval(out.stdout) if m.split(".")[0] in ("click", "yaml", "rich", "tomlkit", "httpx")]
    assert third_party in (["click"], ["click", "click.core"], ["click", "click.testing"]) or all(
        m.startswith("click") for m in third_party
    ), third_party
    assert click is not None
