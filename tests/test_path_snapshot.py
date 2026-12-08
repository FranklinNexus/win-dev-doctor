"""Exercise PATH snapshot export and comparison through the CLI."""

from __future__ import annotations

import json

import pytest
from typer.testing import CliRunner

from win_dev_doctor.cli import app

runner = CliRunner()


@pytest.mark.parametrize("extension", ["json", "txt"])
def test_export_and_compare_path(extension, tmp_path, monkeypatch):
    old = {"system": [r"%SystemRoot%\System32"], "user": [r"C:\工具", r"C:\sdk", r"C:\sdk"]}
    monkeypatch.setattr("win_dev_doctor.cli.collect_path_snapshot", lambda: old)
    path = tmp_path / f"before.{extension}"
    assert runner.invoke(app, ["path", "--export", str(path)]).exit_code == 0
    if extension == "json":
        assert json.loads(path.read_text(encoding="utf-8")) == old
    else:
        assert path.read_text(encoding="utf-8").splitlines() == [
            "Scope\tPATH entry",
            "system\t%SystemRoot%\\System32",
            "user\tC:\\工具",
            "user\tC:\\sdk",
            "user\tC:\\sdk",
        ]
    assert "No PATH changes." in runner.invoke(app, ["path", "--diff", str(path)]).stdout

    # An SDK install can reorder entries, move a directory between scopes, or add a duplicate.
    new = {"system": [r"%SystemRoot%\System32", r"C:\sdk"], "user": [r"C:\sdk", r"C:\工具"]}
    monkeypatch.setattr("win_dev_doctor.cli.collect_path_snapshot", lambda: new)
    result = runner.invoke(app, ["path", "--diff", str(path)])
    assert result.exit_code == 0
    assert "+system\tC:\\sdk" in result.stdout
    assert "+user\tC:\\sdk" in result.stdout
    assert result.stdout.count("-user\tC:\\sdk") == 2


def test_diff_rejects_invalid_snapshot(tmp_path, monkeypatch):
    monkeypatch.setattr("win_dev_doctor.cli.collect_path_snapshot", lambda: {"system": [], "user": []})
    path = tmp_path / "before.json"
    path.write_text('{"user": "invalid", "system": []}')
    result = runner.invoke(app, ["path", "--diff", str(path)])
    assert result.exit_code == 2
    assert "list of PATH entries" in result.output


def test_export_and_diff_together_preserve_baseline(tmp_path):
    path = tmp_path / "before.json"
    path.write_text("saved baseline")
    result = runner.invoke(app, ["path", "--diff", str(path), "--export", str(path)])
    assert result.exit_code == 2
    assert path.read_text() == "saved baseline"
