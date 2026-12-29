"""wiki — the knowledge-repository CLI.

Import set: click and the standard library only. Heavier modules are imported inside
the command that needs them.
"""

from pathlib import Path

import click

from wiki import __version__

VERBS = {
    "init": "PYW-1",
    "index": "PYW-3",
    "find": "PYW-3",
    "fetch": "PYW-3",
    "check": "PYW-2",
    "doctor": "PYW-1",
    "serve": "PYW-4",
}


def _todo(verb: str) -> None:
    click.echo(f"wiki {verb}: not implemented yet — see card {VERBS[verb]}", err=True)
    raise SystemExit(2)


@click.group(help="Knowledge repositories: init, index, find, fetch, check, doctor, serve.")
@click.version_option(__version__, prog_name="wiki")
def main() -> None:
    pass


@main.command("init", help="Scaffold a knowledge repository.")
@click.argument("name")
def cmd_init(name: str) -> None:
    from wiki.scaffold import AlreadyInitialized, scaffold

    try:
        path = scaffold(name, Path.cwd())
    except AlreadyInitialized as exc:
        click.echo(f"wiki init: {exc}", err=True)
        raise SystemExit(2)
    click.echo(f"initialised {name} at {path}")


@main.command("index", help="Rebuild the derived index.")
def cmd_index() -> None:
    _todo("index")


@main.command("find", help="Search topics, subtopics and papers.")
@click.argument("query")
@click.option("--json", "as_json", is_flag=True, help="Machine-readable output.")
def cmd_find(query: str, as_json: bool) -> None:
    _todo("find")


@main.command("fetch", help="Print a note body or one section.")
@click.argument("id")
@click.option("--section", default=None, help="Print only this heading's section.")
@click.option("--json", "as_json", is_flag=True, help="Machine-readable output.")
def cmd_fetch(id: str, section: str | None, as_json: bool) -> None:
    _todo("fetch")


@main.command("check", help="Fail-closed gate: schema, links, citations, index freshness.")
def cmd_check() -> None:
    from wiki.check import run_checks

    result = run_checks(Path.cwd())
    for finding in result.findings:
        click.echo(finding)
    for notice in result.notices:
        click.echo(notice)
    if result.findings:
        raise SystemExit(2)
    click.echo("wiki check: clean")


@main.command("doctor", help="Report what check cannot.")
def cmd_doctor() -> None:
    from wiki.doctor import collect_notices

    notices = collect_notices(Path.cwd())
    for notice in notices:
        click.echo(notice)
    if not notices:
        click.echo("wiki doctor: no notices")


@main.command("serve", help="Serve the wiki over HTTP for humans.")
@click.argument("repo")
@click.option("--port", type=int, default=4200, show_default=True)
@click.option("--host", default="127.0.0.1", show_default=True)
def cmd_serve(repo: str, port: int, host: str) -> None:
    _todo("serve")
