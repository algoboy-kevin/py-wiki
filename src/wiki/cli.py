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
    from wiki.index import ManifestError, write_index

    try:
        written = write_index(Path.cwd())
    except ManifestError as exc:
        click.echo(f"wiki index: {exc}", err=True)
        raise SystemExit(2)
    click.echo(f"wiki index: wrote {', '.join(written)}")


@main.command("find", help="Search topics, subtopics and papers.")
@click.argument("query")
@click.option("--topics", default=None, help="Only notes tagged with at least one of these topics (comma-separated).")
@click.option(
    "--type",
    "note_type",
    type=click.Choice(["concept", "paper", "decision"]),
    default=None,
    help="Only notes of this type.",
)
@click.option("--json", "as_json", is_flag=True, help="Machine-readable output.")
def cmd_find(query: str, topics: str | None, note_type: str | None, as_json: bool) -> None:
    import json

    from wiki.notes import NotAWikiRepo, load_notes, require_wiki_repo
    from wiki.query import find_notes, format_row

    try:
        require_wiki_repo(Path.cwd())
    except NotAWikiRepo as exc:
        click.echo(f"wiki find: {exc}", err=True)
        raise SystemExit(2)
    wanted = tuple(topic.strip() for topic in topics.split(",") if topic.strip()) if topics else ()
    matches = find_notes(load_notes(Path.cwd()), query, wanted, note_type)
    if not matches:
        raise SystemExit(1)
    if as_json:
        click.echo(json.dumps([record.index_entry() for record in matches], indent=2, ensure_ascii=False))
        return
    for record in matches:
        click.echo(format_row(record))


@main.command("fetch", help="Print a note body or one section.")
@click.argument("id")
@click.option("--section", default=None, help="Print only this heading's section.")
@click.option("--json", "as_json", is_flag=True, help="Machine-readable output.")
def cmd_fetch(id: str, section: str | None, as_json: bool) -> None:
    import json

    from wiki.notes import NotAWikiRepo
    from wiki.query import UnknownNote, UnknownSection, fetch_note

    try:
        fetched = fetch_note(Path.cwd(), id, section)
    except (NotAWikiRepo, UnknownNote, UnknownSection) as exc:
        click.echo(f"wiki fetch: {exc}", err=True)
        raise SystemExit(2)
    if as_json:
        click.echo(json.dumps(fetched.entry(), indent=2, ensure_ascii=False))
        return
    click.echo(fetched.text)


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
    from wiki.serve import ServeError, serve_repo

    try:
        code = serve_repo(repo, Path.cwd(), port, host)
    except ServeError as exc:
        click.echo(f"wiki serve: {exc}", err=True)
        raise SystemExit(2)
    if code:
        raise SystemExit(code)
