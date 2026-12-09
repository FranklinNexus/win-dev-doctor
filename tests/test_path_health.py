"""Tests for PATH health diagnostics."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from win_dev_doctor.checks.path_health import inspect_path


def test_inspect_path_detects_missing_duplicates_and_shadows(tmp_path: Path) -> None:
    dir_a = tmp_path / "a"
    dir_b = tmp_path / "b"
    missing_dir = tmp_path / "does_not_exist"
    dir_a.mkdir()
    dir_b.mkdir()

    # Create shadowed python.exe in both dirs
    (dir_a / "python.exe").write_text("", encoding="utf-8")
    (dir_b / "python.exe").write_text("", encoding="utf-8")

    fake_path = os.pathsep.join([str(dir_a), str(dir_b), str(dir_a), str(missing_dir)])
    report = inspect_path(fake_path)

    assert len(report.entries) == 4
    assert report.missing == [str(missing_dir)]
    assert report.duplicates == [str(dir_a)]
    assert "python.exe" in report.shadows
    assert len(report.shadows["python.exe"]) == 2


def test_inspect_path_clean(tmp_path: Path) -> None:
    dir_a = tmp_path / "clean"
    dir_a.mkdir()
    report = inspect_path(str(dir_a))
    assert report.missing == []
    assert report.duplicates == []
    assert report.shadows == {}


def test_relative_path_alias_does_not_shadow_itself(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    tools = tmp_path / "tools"
    other = tmp_path / "other"
    for directory in (tools, other):
        directory.mkdir()
        (directory / "python.exe").touch()

    report = inspect_path(os.pathsep.join(["tools", str(tools), str(other)]))

    assert report.duplicates == [str(tools)]
    assert report.shadows == {"python.exe": [str(Path("tools/python.exe")), str(other / "python.exe")]}


def test_directory_link_is_a_duplicate(tmp_path: Path) -> None:
    target = tmp_path / "tools"
    target.mkdir()
    (target / "python.exe").touch()
    link = tmp_path / "alias"
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError as exc:
        pytest.skip(f"Directory symlinks unavailable: {exc}")

    report = inspect_path(os.pathsep.join(map(str, [link, target])))

    assert report.entries == [str(link), str(target)]
    assert report.duplicates == [str(target)]
    assert report.shadows == {}

    (target / "python.exe").unlink()
    target.rmdir()
    report = inspect_path(os.pathsep.join(map(str, [link, target])))
    assert report.missing == [str(link), str(target)]
    assert report.duplicates == []


def test_case_variants_follow_the_filesystem(tmp_path: Path) -> None:
    upper, lower = tmp_path / "Tools", tmp_path / "tools"
    upper.mkdir()
    lower.mkdir(exist_ok=True)
    (upper / "git.exe").touch()
    (lower / "git.exe").touch()

    report = inspect_path(os.pathsep.join(map(str, [upper, lower])))

    if upper.samefile(lower):
        assert report.duplicates == [str(lower)]
        assert not report.shadows
    else:
        assert not report.duplicates
        assert report.shadows == {"git.exe": [str(upper / "git.exe"), str(lower / "git.exe")]}
