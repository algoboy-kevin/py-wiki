"""wiki — the knowledge-repository CLI.

Import set: click and the standard library only. Heavier modules are imported inside
the command that needs them.
"""

import click

from wiki import __version__

VERBS = {
    "init": "PYW-2",
    "new": "PYW-3",
    "index": "PYW-4",
    "find": "PYW-5",
    "fetch": "PYW-6",
    "check": "PYW-7",
    "doctor": "PYW-7",
    "serve": "PYW-8",
}


def _todo(verb: str) -> None:
    click.echo(f"wiki {verb}: not implemented yet — see card {VERBS[verb]}", err=True)
    raise SystemExit(2)


@click.group(help="Knowledge repositories: init, new, index, find, fetch, check, doctor, serve.")
@click.version_option(__version__, prog_name="wiki")
def main() -> None:
    pass


@main.command("init", help="Scaffold a knowledge repository.")
@click.argument("name")
def cmd_init(name: str) -> None:
    _todo("init")


@main.command("new", help="Add a note from its kind template.")
@click.argument("kind")
@click.argument("title")
def cmd_new(kind: str, title: str) -> None:
    _todo("new")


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
    _todo("check")


@main.command("doctor", help="Report what check cannot.")
def cmd_doctor() -> None:
    _todo("doctor")


@main.command("serve", help="Serve the wiki over HTTP for humans.")
@click.argument("repo")
@click.option("--port", type=int, default=4200, show_default=True)
@click.option("--host", default="127.0.0.1", show_default=True)
def cmd_serve(repo: str, port: int, host: str) -> None:
    _todo("serve")
