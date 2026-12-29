"""The frontmatter parser: fenced YAML mapping plus body, and its failure modes."""

import pytest

from wiki.frontmatter import FrontmatterError, parse_note


def test_parse_note_splits_frontmatter_and_body(tmp_path):
    path = tmp_path / "note.md"
    path.write_text("---\nid: markout\ntopics:\n  - market-making\n---\n\n# Heading\n\nBody text.\n")

    document = parse_note(path)

    assert document.metadata == {"id": "markout", "topics": ["market-making"]}
    assert document.body.lstrip().startswith("# Heading")


def test_parse_note_rejects_a_note_without_an_opening_fence(tmp_path):
    path = tmp_path / "note.md"
    path.write_text("# Heading\n")

    with pytest.raises(FrontmatterError, match="missing frontmatter fence"):
        parse_note(path)


def test_parse_note_rejects_an_unterminated_fence(tmp_path):
    path = tmp_path / "note.md"
    path.write_text("---\nid: markout\n")

    with pytest.raises(FrontmatterError, match="unterminated frontmatter"):
        parse_note(path)


def test_parse_note_rejects_invalid_yaml(tmp_path):
    path = tmp_path / "note.md"
    path.write_text("---\nid: [unclosed\n---\n\nBody.\n")

    with pytest.raises(FrontmatterError, match="invalid YAML frontmatter"):
        parse_note(path)


def test_parse_note_rejects_a_non_mapping_frontmatter(tmp_path):
    path = tmp_path / "note.md"
    path.write_text("---\n- one\n- two\n---\n\nBody.\n")

    with pytest.raises(FrontmatterError, match="YAML mapping"):
        parse_note(path)
