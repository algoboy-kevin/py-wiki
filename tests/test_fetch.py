"""wiki fetch: the note body, one section, the path form and the unknown-id exit."""

import json

MARKOUT_INTRO = "Markout is the mid after a fill minus the mid at the fill."


def test_fetch_by_id_prints_the_markdown_body_without_frontmatter(wiki):
    wiki.seed()

    result = wiki.cli("fetch", "markout")

    assert result.exit_code == 0 and result.output.startswith("# Markout\n") and MARKOUT_INTRO in result.output and "summary:" not in result.output and "---" not in result.output


def test_fetch_accepts_a_repository_path(wiki):
    wiki.seed()

    by_path = wiki.cli("fetch", "concepts/markout.md")
    by_stem = wiki.cli("fetch", "concepts/markout")

    assert by_path.exit_code == 0 and by_stem.exit_code == 0 and by_path.output == by_stem.output and MARKOUT_INTRO in by_path.output


def test_fetch_section_prints_only_that_section(wiki):
    wiki.seed()

    result = wiki.cli("fetch", "markout", "--section", "Quoting")
    lower = wiki.cli("fetch", "markout", "--section", "quoting")

    assert result.exit_code == 0 and result.output == "## Quoting\n\nQuote skew widens with inventory.\n" and "Hedging" not in result.output and MARKOUT_INTRO not in result.output
    assert lower.exit_code == 0 and lower.output == result.output


def test_fetch_unknown_id_exits_2_and_names_it(wiki):
    wiki.seed()

    result = wiki.cli("fetch", "no-such-note")

    assert result.exit_code == 2 and "no-such-note" in result.output


def test_fetch_unknown_section_exits_2_and_names_it(wiki):
    wiki.seed()

    result = wiki.cli("fetch", "markout", "--section", "Not A Heading")

    assert result.exit_code == 2 and "Not A Heading" in result.output and "markout" in result.output


def test_fetch_json_emits_the_note_record_and_the_body(wiki):
    wiki.seed()

    result = wiki.cli("fetch", "markout", "--json")

    payload = json.loads(result.output)
    assert result.exit_code == 0 and payload["id"] == "markout" and payload["path"] == "concepts/markout.md" and payload["section"] is None and MARKOUT_INTRO in payload["body"]


def test_fetch_does_not_escape_the_repository(wiki):
    wiki.seed()

    result = wiki.cli("fetch", "../outside.md")

    assert result.exit_code == 2 and "../outside.md" in result.output


def test_fetch_outside_a_wiki_repository_exits_2(wiki):
    (wiki.repo / "WIKI.toml").unlink()

    result = wiki.cli("fetch", "markout")

    assert result.exit_code == 2 and "WIKI.toml" in result.output
