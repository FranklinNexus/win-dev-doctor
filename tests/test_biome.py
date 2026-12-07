
"""Tests for the Biome check."""

from __future__ import annotations

from win_dev_doctor.checks import biome_tool
from win_dev_doctor.models import Status

VERSION = "Version: 2.3.8"


def test_missing_biome_is_information(monkeypatch) -> None:
    monkeypatch.setattr(biome_tool.shutil, "which", lambda binary: None)

    result = biome_tool.BiomeCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_biome_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(
        biome_tool.shutil,
        "which",
        lambda binary: f"/usr/bin/{binary}",
    )
    monkeypatch.setattr(biome_tool, "_biome_version", lambda: VERSION)

    result = biome_tool.BiomeCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(
        biome_tool.shutil,
        "which",
        lambda binary: f"/usr/bin/{binary}",
    )
    monkeypatch.setattr(biome_tool, "_biome_version", lambda: None)

    result = biome_tool.BiomeCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\n"
        stderr = ""

    monkeypatch.setattr(
        biome_tool.subprocess,
        "run",
        lambda *args, **kwargs: Proc(),
    )

    assert biome_tool._biome_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(
        biome_tool.subprocess,
        "run",
        lambda *args, **kwargs: Proc(),
    )

    assert biome_tool._biome_version() is None


def test_version_is_none_when_biome_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(biome_tool.subprocess, "run", fail)

    assert biome_tool._biome_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "biome" in {check.id for check in discover_checks()}

