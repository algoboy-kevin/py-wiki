"""wiki find: compact rows, the JSON array, topic and type filters and the no-match exit."""

import json


def test_find_prints_one_compact_row_per_match_and_never_the_body(wiki):
    wiki.seed()
    wiki.concept(
        filename="body-leak.md",
        note_id="body-leak",
        body="# Leak\n\nBODY SENTINEL never printed by find.\n",
        summary="Body sentinel probe.",
    )

    result = wiki.cli("find", "sentinel")

    rows = result.output.splitlines()
    assert result.exit_code == 0 and rows == ["body-leak  Leak  concept  concepts/body-leak.md  market-making  Body sentinel probe."] and "BODY SENTINEL never printed by find." not in result.output


def test_find_json_emits_an_array_of_row_objects(wiki):
    wiki.seed()

    result = wiki.cli("find", "avellaneda", "--type", "paper", "--json")

    assert result.exit_code == 0 and json.loads(result.output) == [{"id": "avellaneda-stoikov-2008", "title": "Avellaneda-Stoikov 2008", "type": "paper", "topics": ["market-making"], "path": "papers/notes/avellaneda-stoikov-2008.md", "summary": "Avellaneda-Stoikov quoting model."}]


def test_find_with_no_match_prints_nothing_and_exits_1(wiki):
    wiki.seed()

    result = wiki.cli("find", "no-such-term-at-all")

    assert result.exit_code == 1 and result.output == ""


def test_find_json_with_no_match_prints_nothing_and_exits_1(wiki):
    wiki.seed()

    result = wiki.cli("find", "no-such-term-at-all", "--json")

    assert result.exit_code == 1 and result.output == ""


def test_find_rows_are_ordered_by_path(wiki):
    wiki.seed()

    result = wiki.cli("find", "market")

    assert result.exit_code == 0
    assert [row.split("  ")[3] for row in result.output.splitlines()] == [
        "concepts/markout.md",
        "decisions/dec-001-adopt-avellaneda.md",
        "papers/notes/avellaneda-stoikov-2008.md",
    ]


def test_find_matches_topics_subtopics_titles_and_summaries(wiki):
    wiki.seed()
    wiki.concept(
        filename="hedge-band.md",
        note_id="hedge-band",
        topics=["market-making/hedging"],
        body="# Hedge band\n\nBand.\n",
        summary="Hedge inventory past the band.",
    )

    by_subtopic = wiki.cli("find", "hedging")
    by_title = wiki.cli("find", "2008")
    by_summary = wiki.cli("find", "past")

    assert [row.split("  ")[0] for row in by_subtopic.output.splitlines()] == ["hedge-band"]
    assert [row.split("  ")[0] for row in by_title.output.splitlines()] == ["avellaneda-stoikov-2008"]
    assert [row.split("  ")[0] for row in by_summary.output.splitlines()] == ["hedge-band"]


def test_find_topics_filter_narrows_to_the_listed_topics(wiki):
    wiki.seed()
    wiki.concept(
        filename="queue.md",
        note_id="queue",
        topics=["microstructure"],
        body="# Queue\n\nFIFO.\n",
        summary="Limit order queue position.",
    )

    inside = wiki.cli("find", "limit", "--topics", "microstructure")
    outside = wiki.cli("find", "limit", "--topics", "market-making")

    assert [row.split("  ")[0] for row in inside.output.splitlines()] == ["queue"]
    assert outside.exit_code == 1 and outside.output == ""


def test_find_topics_filter_accepts_a_parent_of_a_subtopic(wiki):
    wiki.concept(
        filename="hedge-band.md",
        note_id="hedge-band",
        topics=["market-making/hedging"],
        body="# Hedge band\n\nBand.\n",
        summary="Hedge inventory past the band.",
    )

    result = wiki.cli("find", "band", "--topics", "market-making")

    assert [row.split("  ")[0] for row in result.output.splitlines()] == ["hedge-band"]


def test_find_type_filter_narrows_to_one_note_type(wiki):
    wiki.seed()

    everything = wiki.cli("find", "avellaneda")
    only_decision = wiki.cli("find", "avellaneda", "--type", "decision")

    assert [row.split("  ")[0] for row in everything.output.splitlines()] == ["dec-001", "avellaneda-stoikov-2008"]
    assert [row.split("  ")[0] for row in only_decision.output.splitlines()] == ["dec-001"]


def test_find_outside_a_wiki_repository_exits_2(wiki):
    (wiki.repo / "WIKI.toml").unlink()

    result = wiki.cli("find", "markout")

    assert result.exit_code == 2 and "WIKI.toml" in result.output
