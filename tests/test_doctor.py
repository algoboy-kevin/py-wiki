"""wiki doctor: broken catalogue entries and unbuilt derived indexes are notices with exit 0."""

from click.testing import CliRunner

from wiki.cli import main


def test_doctor_reports_catalogue_entry_with_missing_path(tmp_path, monkeypatch):
    config = tmp_path / "home" / ".config" / "wiki"
    config.mkdir(parents=True)
    (config / "repos.toml").write_text('[repos]\nghost = "/no/such/wiki-path"\n')
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)

    result = CliRunner().invoke(main, ["doctor"])

    assert result.exit_code == 0 and "points at a missing path" in result.output
    assert "notice: catalogue entry 'ghost' points at a missing path: /no/such/wiki-path" in result.output


def test_doctor_reports_missing_derived_index(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    repo = tmp_path / "wiki-market-making"
    repo.mkdir()
    monkeypatch.chdir(repo)
    runner = CliRunner()
    assert runner.invoke(main, ["init", "wiki-market-making"]).exit_code == 0
    assert not (repo / "index" / "index.json").exists()

    result = runner.invoke(main, ["doctor"])

    assert result.exit_code == 0 and "missing derived index" in result.output
    assert "index/index.json" in result.output


def test_doctor_quiet_when_index_is_built(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    repo = tmp_path / "wiki-market-making"
    repo.mkdir()
    monkeypatch.chdir(repo)
    runner = CliRunner()
    assert runner.invoke(main, ["init", "wiki-market-making"]).exit_code == 0
    (repo / "index" / "index.json").write_text("{}\n")

    result = runner.invoke(main, ["doctor"])

    assert result.exit_code == 0
    assert "notice:" not in result.output
