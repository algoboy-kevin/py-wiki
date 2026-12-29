"""wiki check: per-type frontmatter schema, ids, taxonomy, wikilinks, raw PDFs and the clean exit."""

from click.testing import CliRunner

from wiki.cli import main

MANIFEST = """name = "wiki-market-making"
domain = "market making"
version = "0.1.0"
topics = ["market-making", "microstructure"]
notation_file = "notation.md"
ignore = ["papers/raw/"]
"""

OMIT = object()


def _wiki(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    repo = tmp_path / "wiki-market-making"
    repo.mkdir()
    monkeypatch.chdir(repo)
    result = CliRunner().invoke(main, ["init", "wiki-market-making"])
    assert result.exit_code == 0, result.output
    (repo / "WIKI.toml").write_text(MANIFEST)
    return repo


def _check(repo, monkeypatch):
    monkeypatch.chdir(repo)
    return CliRunner().invoke(main, ["check"])


def _note(path, metadata, body):
    lines = ["---"]
    for key, value in metadata.items():
        if value is OMIT:
            continue
        if isinstance(value, list):
            lines.append(f"{key}:")
            lines.extend(f"  - {item}" for item in value)
        else:
            lines.append(f"{key}: {value}")
    lines.append("---")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n\n" + body)


def _concept(repo, filename="markout.md", body="Markout after fills.\n", **overrides):
    metadata = {
        "id": "markout",
        "type": "concept",
        "topics": ["market-making"],
        "status": "active",
        "summary": "How markout moves after fills.",
    }
    metadata.update(overrides)
    _note(repo / "concepts" / filename, metadata, body)


def _paper(repo, citekey="avellaneda-stoikov-2008", body="Quote around mid.\n", **overrides):
    metadata = {
        "id": citekey,
        "type": "paper",
        "topics": ["market-making"],
        "status": "active",
        "summary": "Avellaneda-Stoikov quoting model.",
        "raw": f"{citekey}.pdf",
    }
    metadata.update(overrides)
    _note(repo / "papers" / "notes" / f"{citekey}.md", metadata, body)


def _decision(repo, note_id="dec-001", slug="adopt-avellaneda", body="Adopt the model.\n", **overrides):
    metadata = {
        "id": note_id,
        "type": "decision",
        "topics": ["market-making"],
        "status": "accepted",
        "summary": "Adopt the Avellaneda-Stoikov model.",
    }
    metadata.update(overrides)
    _note(repo / "decisions" / f"{note_id}-{slug}.md", metadata, body)


def _raw_pdf(repo, filename="avellaneda-stoikov-2008.pdf"):
    path = repo / "papers" / "raw" / filename
    path.write_bytes(b"%PDF-1.4\n")
    return path


def test_clean_wiki_exits_0_and_prints_no_findings(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, body="Links [[dec-001]] and [[concepts/markout.md]].\n")
    _raw_pdf(repo)
    _paper(repo)
    _decision(repo)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 0 and "finding:" not in result.output
    assert "wiki check: clean" in result.output


def test_empty_scaffold_is_clean(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 0 and "finding:" not in result.output


def test_concept_accepts_valid_frontmatter(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 0


def test_concept_requires_id_type_topics_status_and_summary(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    required = ("id", "type", "topics", "status", "summary")
    outcomes = []

    for field in required:
        _concept(repo, **{field: OMIT})
        result = _check(repo, monkeypatch)
        outcomes.append(result.exit_code == 2 and f"missing required frontmatter field '{field}'" in result.output)

    _concept(repo, status="archived")
    bad_status = _check(repo, monkeypatch)
    assert all(outcomes) and bad_status.exit_code == 2 and "'status' must be one of active|draft|deprecated" in bad_status.output


def test_concept_type_must_be_concept(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, type="paper")

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "'type' must be 'concept'" in result.output


def test_concept_title_is_optional_and_must_be_a_non_empty_string(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, title="Markout after fills")
    assert _check(repo, monkeypatch).exit_code == 0

    _concept(repo, title='""')
    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "'title' must be a non-empty string" in result.output


def test_paper_requires_type_paper_and_summary(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _raw_pdf(repo)
    _paper(repo, type="concept", summary=OMIT)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "'type' must be 'paper'" in result.output
    assert "missing required frontmatter field 'summary'" in result.output


def test_paper_note_schema_citekey_type_and_raw(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _raw_pdf(repo, filename="quant-2010.pdf")
    _paper(repo, citekey="quant-2010", body="Valid paper.\n")
    assert _check(repo, monkeypatch).exit_code == 0, "valid paper note rejected"

    _paper(repo, citekey="quant-2010", id="other-key", type="concept", raw="../escape.pdf")
    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "citekey filename 'quant-2010'" in result.output and "'type' must be 'paper'" in result.output and "'raw' must name a PDF directly under papers/raw/" in result.output


def test_paper_raw_is_optional(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _paper(repo, raw=OMIT)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 0 and "finding:" not in result.output


def test_decision_note_schema_filename_type_and_status(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _decision(repo, note_id="dec-001", slug="adopt-avellaneda")
    assert _check(repo, monkeypatch).exit_code == 0, "valid decision note rejected"

    (repo / "decisions" / "dec-001-adopt-avellaneda.md").rename(repo / "decisions" / "adopt-avellaneda.md")
    _decision(repo, note_id="dec-002", slug="adopt-avellaneda", type="concept", status="active")
    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "must be '<id>-<slug>' for id 'dec-001'" in result.output and "'type' must be 'decision'" in result.output and "'status' must be one of accepted|falsified|superseded" in result.output


def test_check_reports_topic_outside_wiki_taxonomy(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, topics=["market-making", "astrology"])

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "topic 'astrology' is not in the WIKI.toml taxonomy" in result.output


def test_check_reports_duplicate_ids_across_note_types(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, filename="markout.md")
    _concept(repo, filename="markout-copy.md")

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "duplicate id 'markout'" in result.output


def test_check_reports_unresolved_wikilink(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, body="See [[no-such-note]] for details.\n")

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "unresolved wikilink '[[no-such-note]]'" in result.output


def test_wikilink_resolves_to_id_or_repo_path(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _concept(repo, body="Links [[dec-001]], [[concepts/markout.md]] and [[papers/notes/avellaneda-stoikov-2008]].\n")
    _raw_pdf(repo)
    _paper(repo)
    _decision(repo)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 0 and "unresolved wikilink" not in result.output


def test_raw_pdf_missing_is_finding_and_unclaimed_pdf_is_notice(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _raw_pdf(repo, filename="orphan.pdf")
    _paper(repo)

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "raw PDF 'avellaneda-stoikov-2008.pdf' is missing from papers/raw/" in result.output and "notice: papers/raw/orphan.pdf: unclaimed PDF" in result.output and "finding: papers/raw/orphan.pdf" not in result.output


def test_unclaimed_pdf_alone_is_a_notice_not_a_failure(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    _raw_pdf(repo, filename="orphan.pdf")

    result = _check(repo, monkeypatch)

    assert result.exit_code == 0 and "notice: papers/raw/orphan.pdf: unclaimed PDF" in result.output
    assert "finding:" not in result.output


def test_check_reports_missing_manifest_and_required_directories(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    (repo / "WIKI.toml").unlink()
    (repo / "decisions" / ".gitkeep").unlink()
    (repo / "decisions").rmdir()

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "finding: WIKI.toml: manifest is missing" in result.output and "finding: decisions/: required directory is missing" in result.output


def test_note_without_frontmatter_is_a_finding(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    (repo / "concepts" / "markout.md").write_text("# Markout\n\nNo frontmatter here.\n")

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "missing frontmatter fence" in result.output


def test_note_with_invalid_yaml_frontmatter_is_a_finding(tmp_path, monkeypatch):
    repo = _wiki(tmp_path, monkeypatch)
    (repo / "concepts" / "markout.md").write_text("---\nid: [unclosed\n---\n\nBody.\n")

    result = _check(repo, monkeypatch)

    assert result.exit_code == 2 and "invalid YAML frontmatter" in result.output
