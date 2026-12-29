"""wiki init: scaffold layout, manifest fields, catalogue registration and the refusal path."""

import tomllib

from click.testing import CliRunner

from wiki.cli import main


def _run_init(repo, name, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.chdir(repo)
    return CliRunner().invoke(main, ["init", name])


def _scaffolded(tmp_path, monkeypatch, name="wiki-market-making"):
    repo = tmp_path / name
    repo.mkdir()
    result = _run_init(repo, name, tmp_path, monkeypatch)
    assert result.exit_code == 0, result.output
    return repo


def test_init_scaffolds_files_and_directories(tmp_path, monkeypatch):
    repo = _scaffolded(tmp_path, monkeypatch)
    files = ("WIKI.toml", "AGENTS.md", "README.md", "notation.md", ".gitattributes")
    directories = ("concepts", "papers/notes", "papers/raw", "decisions", "index")

    assert all((repo / name).is_file() for name in files) and all((repo / d).is_dir() for d in directories)


def test_manifest_carries_required_fields(tmp_path, monkeypatch):
    repo = _scaffolded(tmp_path, monkeypatch)
    manifest = tomllib.loads((repo / "WIKI.toml").read_text())

    assert set(manifest) == {"name", "title", "domain", "version", "topics", "notation_file", "ignore"}
    assert manifest["name"] == "wiki-market-making"
    assert manifest["title"] == ""
    assert manifest["notation_file"] == "notation.md"
    assert isinstance(manifest["topics"], list)
    assert isinstance(manifest["ignore"], list)


def test_init_manifest_carries_title_and_readme_h1_is_not_the_slug(tmp_path, monkeypatch):
    repo = _scaffolded(tmp_path, monkeypatch)
    manifest = tomllib.loads((repo / "WIKI.toml").read_text(encoding="utf-8"))
    heading = next(line for line in (repo / "README.md").read_text(encoding="utf-8").splitlines() if line.strip())

    assert "title" in manifest and heading.startswith("# ") and "wiki-market-making" not in heading


def test_catalogue_records_name_to_path(tmp_path, monkeypatch):
    repo = _scaffolded(tmp_path, monkeypatch)
    catalogue_file = tmp_path / "home" / ".config" / "wiki" / "repos.toml"

    assert catalogue_file.is_file()
    repos = tomllib.loads(catalogue_file.read_text())["repos"]
    assert repos["wiki-market-making"] == str(repo.resolve())


def test_catalogue_registration_keeps_other_entries(tmp_path, monkeypatch):
    config = tmp_path / "home" / ".config" / "wiki"
    config.mkdir(parents=True)
    (config / "repos.toml").write_text('# keep me\n[repos]\nother-wiki = "/somewhere/else"\n')
    repo = _scaffolded(tmp_path, monkeypatch, name="wiki-it-security")

    text = (config / "repos.toml").read_text()
    repos = tomllib.loads(text)["repos"]
    assert repos["other-wiki"] == "/somewhere/else"
    assert repos["wiki-it-security"] == str(repo.resolve())
    assert "# keep me" in text


def test_init_refuses_existing_manifest_and_writes_nothing(tmp_path, monkeypatch):
    repo = tmp_path / "wiki-x"
    repo.mkdir()
    (repo / "WIKI.toml").write_text('name = "wiki-x"\n')
    before = sorted(str(p.relative_to(repo)) for p in repo.rglob("*"))

    result = _run_init(repo, "wiki-x", tmp_path, monkeypatch)

    unchanged = sorted(str(p.relative_to(repo)) for p in repo.rglob("*")) == before
    assert result.exit_code == 2 and unchanged
    assert (repo / "WIKI.toml").read_text() == 'name = "wiki-x"\n'
    assert not (tmp_path / "home" / ".config" / "wiki" / "repos.toml").exists()


def test_scaffold_has_no_david_workspace_or_managed_block(tmp_path, monkeypatch):
    repo = _scaffolded(tmp_path, monkeypatch)
    agents = (repo / "AGENTS.md").read_text()

    carries_david_workspace = (repo / ".david").exists() or (repo / "docs").exists() or "david:begin" in agents
    assert not carries_david_workspace
    assert "david:end" not in agents


def test_scaffold_root_has_readme_and_lfs_attributes(tmp_path, monkeypatch):
    repo = _scaffolded(tmp_path, monkeypatch)

    assert (repo / "README.md").is_file() and "papers/raw/*.pdf filter=lfs" in (repo / ".gitattributes").read_text()
