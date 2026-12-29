"""wiki index: the four derived files, their content, determinism, and the stale-index gate."""

import json

import yaml

DERIVED = ["index/index.json", "index/topics.md", "index/papers.yaml", "llms.txt"]


def _derived_bytes(repo) -> dict[str, bytes]:
    return {name: (repo / name).read_bytes() for name in DERIVED if (repo / name).is_file()}


def _papers(files: dict[str, bytes]) -> list[dict]:
    return yaml.safe_load(files["index/papers.yaml"].decode("utf-8"))["papers"]


def _llms_entries(files: dict[str, bytes]) -> list[str]:
    return [line for line in files["llms.txt"].decode("utf-8").splitlines() if line.startswith("- ")]


def test_index_writes_the_four_derived_files_byte_identically_with_the_contracted_content(wiki):
    wiki.seed()
    wiki.paper(year=2008, tags=["quoting"])
    wiki.concept(
        filename="hedge-band.md",
        note_id="hedge-band",
        topics=["market-making/hedging"],
        body="# Hedge band\n\nBand.\n",
        summary="Hedge inventory past the band.",
    )
    assert wiki.cli("index").exit_code == 0
    first = _derived_bytes(wiki.repo)
    again = wiki.cli("index")

    assert again.exit_code == 0 and sorted(first) == sorted(DERIVED) and _derived_bytes(wiki.repo) == first and "### hedging" in first["index/topics.md"].decode("utf-8") and _papers(first) == [{"citekey": "avellaneda-stoikov-2008", "year": 2008, "tags": ["quoting"], "status": "active"}] and len(_llms_entries(first)) == 7


def test_index_json_lists_every_note_with_its_route(wiki):
    wiki.seed()

    wiki.cli("index")

    payload = json.loads((wiki.repo / "index" / "index.json").read_text(encoding="utf-8"))
    assert payload["name"] == "wiki-market-making"
    assert [entry["id"] for entry in payload["notes"]] == ["markout", "dec-001", "avellaneda-stoikov-2008"]
    assert payload["notes"][0] == {
        "id": "markout",
        "title": "Markout",
        "type": "concept",
        "topics": ["market-making"],
        "path": "concepts/markout.md",
        "summary": "How markout moves after fills.",
    }


def test_index_title_prefers_frontmatter_then_first_heading_then_id(wiki):
    wiki.concept(filename="titled.md", title="Custom Title", body="# Heading Ignored\n\nText.\n")
    wiki.concept(filename="headed.md", body="# From Heading\n\nText.\n")
    wiki.concept(filename="bare.md", body="No heading at all.\n")

    wiki.cli("index")

    titles = {entry["id"]: entry["title"] for entry in json.loads((wiki.repo / "index" / "index.json").read_text())["notes"]}
    assert titles == {"titled": "Custom Title", "headed": "From Heading", "bare": "bare"}


def test_topics_md_routes_topic_and_subtopic_to_notes(wiki):
    wiki.seed()
    wiki.concept(
        filename="hedge-band.md",
        note_id="hedge-band",
        topics=["market-making/hedging"],
        body="# Hedge band\n\nBand.\n",
        summary="Hedge inventory past the band.",
    )

    wiki.cli("index")

    text = (wiki.repo / "index" / "topics.md").read_text(encoding="utf-8")
    assert "## market-making\n" in text and "### hedging\n" in text
    assert "- markout (concept) — concepts/markout.md — How markout moves after fills." in text
    assert "- hedge-band (concept) — concepts/hedge-band.md — Hedge inventory past the band." in text
    assert "## microstructure\n\n(no notes)\n" in text
    assert text.index("### hedging") < text.index("## microstructure")


def test_papers_yaml_records_citekey_year_tags_and_status(wiki):
    wiki.paper(year=2008, tags=["quoting", "inventory"])
    wiki.paper(citekey="guéant-2013", body="# Guéant 2013\n\nText.\n", year=2013, tags=[])

    wiki.cli("index")

    papers = yaml.safe_load((wiki.repo / "index" / "papers.yaml").read_text(encoding="utf-8"))
    assert papers == {
        "papers": [
            {"citekey": "avellaneda-stoikov-2008", "year": 2008, "tags": ["quoting", "inventory"], "status": "active"},
            {"citekey": "guéant-2013", "year": 2013, "tags": [], "status": "active"},
        ]
    }


def test_papers_yaml_without_papers_is_an_empty_catalogue(wiki):
    wiki.concept()

    wiki.cli("index")

    assert yaml.safe_load((wiki.repo / "index" / "papers.yaml").read_text(encoding="utf-8")) == {"papers": []}


def test_llms_txt_lists_one_line_per_corpus_file(wiki):
    wiki.seed()

    wiki.cli("index")

    lines = (wiki.repo / "llms.txt").read_text(encoding="utf-8").splitlines()
    assert lines[0] == "# wiki-market-making" and "> market making" in lines
    assert [line for line in lines if line.startswith("- ")] == [
        "- AGENTS.md",
        "- README.md",
        "- concepts/markout.md — How markout moves after fills.",
        "- decisions/dec-001-adopt-avellaneda.md — Adopt the Avellaneda-Stoikov model.",
        "- notation.md",
        "- papers/notes/avellaneda-stoikov-2008.md — Avellaneda-Stoikov quoting model.",
    ]


def test_index_skips_an_unparsable_note_without_failing(wiki):
    wiki.seed()
    (wiki.repo / "concepts" / "broken.md").write_text("# Broken\n\nNo frontmatter.\n", encoding="utf-8")

    result = wiki.cli("index")

    indexed = [entry["path"] for entry in json.loads((wiki.repo / "index" / "index.json").read_text(encoding="utf-8"))["notes"]]
    assert result.exit_code == 0 and "concepts/broken.md" not in indexed


def test_check_is_clean_after_index(wiki):
    wiki.seed()
    wiki.cli("index")

    result = wiki.cli("check")

    assert result.exit_code == 0 and "stale" not in result.output


def test_check_reports_stale_index_after_a_note_is_added(wiki):
    wiki.seed()
    wiki.cli("index")
    assert wiki.cli("check").exit_code == 0
    wiki.concept(filename="slippage.md", summary="Slippage after a fill.")

    result = wiki.cli("check")

    assert result.exit_code == 2 and "derived index is stale" in result.output


def test_check_reports_a_missing_derived_file_as_stale(wiki):
    wiki.seed()
    wiki.cli("index")
    (wiki.repo / "llms.txt").unlink()

    result = wiki.cli("check")

    assert result.exit_code == 2 and "finding: llms.txt: derived index is stale" in result.output


def test_check_accepts_a_wiki_that_never_built_an_index(wiki):
    wiki.seed()

    result = wiki.cli("check")

    assert result.exit_code == 0 and "stale" not in result.output


def test_index_outside_a_wiki_repository_exits_2(wiki):
    (wiki.repo / "WIKI.toml").unlink()

    result = wiki.cli("index")

    assert result.exit_code == 2 and "WIKI.toml" in result.output
