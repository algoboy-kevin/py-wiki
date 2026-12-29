"""The owner's flow end to end: init, notes, index, find, fetch, check, then served HTML."""

import os
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from click.testing import CliRunner

from wiki.cli import main

MANIFEST = """name = "wiki-market-making"
domain = "market making"
version = "0.1.0"
topics = ["market-making"]
notation_file = "notation.md"
ignore = ["papers/raw/"]
"""

CONCEPT = """---
id: markout
type: concept
topics: [market-making]
status: active
summary: How markout moves after fills.
---

# Markout

Markout is the mid after a fill minus the mid at the fill. See [[avellaneda-stoikov-2008]].

## Quoting

Quote skew widens with inventory.
"""

PAPER = """---
id: avellaneda-stoikov-2008
type: paper
topics: [market-making]
status: active
summary: Avellaneda-Stoikov quoting model.
raw: avellaneda-stoikov-2008.pdf
---

# Avellaneda-Stoikov 2008

Quote around mid.
"""

PORT = 4200
BASE_URL = f"http://127.0.0.1:{PORT}"


class ServedSite:
    def __init__(self, process: subprocess.Popen, log_path: Path, cwd: Path):
        self.process = process
        self.log_path = log_path
        self.cwd = cwd

    @classmethod
    def start(cls, cwd: Path, home: Path) -> "ServedSite":
        log_path = cwd / "serve.log"
        with log_path.open("wb") as log:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    "from wiki.cli import main; main()",
                    "serve",
                    "wiki-market-making",
                    "--port",
                    str(PORT),
                ],
                cwd=cwd,
                env={**os.environ, "HOME": str(home)},
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        site = cls(process, log_path, cwd)
        try:
            site._await_answer()
        except BaseException:
            site.stop()
            raise
        return site

    def _await_answer(self, timeout: float = 60.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise AssertionError(f"wiki serve exited {self.process.returncode}:\n{self.log()}")
            try:
                with urllib.request.urlopen(f"{BASE_URL}/", timeout=2) as response:
                    if response.status == 200:
                        return
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                time.sleep(0.2)
        raise AssertionError(f"wiki serve did not answer on {BASE_URL}:\n{self.log()}")

    def get(self, path: str) -> str:
        with urllib.request.urlopen(f"{BASE_URL}{path}", timeout=5) as response:
            assert response.status == 200
            return response.read().decode("utf-8")

    def log(self) -> str:
        return self.log_path.read_text(encoding="utf-8", errors="replace")

    def stop(self) -> None:
        if self.process.poll() is None:
            os.killpg(os.getpgid(self.process.pid), signal.SIGTERM)
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
                self.process.wait(timeout=10)


def test_owner_flow_from_init_through_served_html(tmp_path, monkeypatch):
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("XDG_CACHE_HOME", raising=False)
    repo = tmp_path / "wiki-market-making"
    repo.mkdir()
    monkeypatch.chdir(repo)
    runner = CliRunner()

    assert runner.invoke(main, ["init", "wiki-market-making"]).exit_code == 0
    (repo / "WIKI.toml").write_text(MANIFEST, encoding="utf-8")
    (repo / "concepts" / "markout.md").write_text(CONCEPT, encoding="utf-8")
    (repo / "papers" / "notes" / "avellaneda-stoikov-2008.md").write_text(PAPER, encoding="utf-8")
    (repo / "papers" / "raw" / "avellaneda-stoikov-2008.pdf").write_bytes(b"%PDF-1.4\n")

    assert runner.invoke(main, ["index"]).exit_code == 0
    found = runner.invoke(main, ["find", "markout"])
    fetched = runner.invoke(main, ["fetch", "markout", "--section", "Quoting"])
    checked = runner.invoke(main, ["check"])
    assert found.exit_code == 0 and "markout" in found.output
    assert fetched.exit_code == 0 and "Quote skew widens with inventory." in fetched.output
    assert checked.exit_code == 0 and "wiki check: clean" in checked.output

    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    site = ServedSite.start(elsewhere, home)
    try:
        page = site.get("/concepts/markout/")
        assert "<!doctype html>" in page and "Markout is the mid after a fill" in page
        assert 'href="../../papers/notes/avellaneda-stoikov-2008/"' in page
        assert "Avellaneda-Stoikov 2008" in site.get("/papers/notes/avellaneda-stoikov-2008/") and site.cwd == elsewhere
        assert f"Serving on {BASE_URL}/" in site.log()
    finally:
        site.stop()
