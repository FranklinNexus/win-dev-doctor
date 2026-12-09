"""Tests for the oxlint check."""

from __future__ import annotations

from win_dev_doctor.checks import oxlint_tool
from win_dev_doctor.models import Status

VERSION = "Version: 1.97.0"


def test_missing_oxlint_is_information(monkeypatch) -> None:
    monkeypatch.setattr(oxlint_tool.shutil, "which", lambda binary: None)

    result = oxlint_tool.OxlintCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_oxlint_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        oxlint_tool.shutil,
        "which",
        lambda binary: f"/usr/bin/{binary}",
    )
    monkeypatch.setattr(oxlint_tool, "_oxlint_version", lambda: VERSION)

    result = oxlint_tool.OxlintCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(
        oxlint_tool.shutil,
        "which",
        lambda binary: f"/usr/bin/{binary}",
    )
    monkeypatch.setattr(oxlint_tool, "_oxlint_version", lambda: None)

    result = oxlint_tool.OxlintCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\n"
        stderr = ""

    monkeypatch.setattr(
        oxlint_tool.subprocess,
        "run",
        lambda *args, **kwargs: Proc(),
    )

    assert oxlint_tool._oxlint_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(
        oxlint_tool.subprocess,
        "run",
        lambda *args, **kwargs: Proc(),
    )

    assert oxlint_tool._oxlint_version() is None


def test_version_is_none_when_oxlint_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(oxlint_tool.subprocess, "run", fail)

    assert oxlint_tool._oxlint_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "oxlint" in {check.id for check in discover_checks()}
