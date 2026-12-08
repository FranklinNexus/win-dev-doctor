"""Tests for the kustomize check."""

from __future__ import annotations

import subprocess

from win_dev_doctor.checks import kustomize
from win_dev_doctor.models import Status

VERSION = "v5.4.3"


def test_missing_kustomize_is_information(monkeypatch) -> None:
    monkeypatch.setattr(kustomize.shutil, "which", lambda binary: None)

    def fail_if_called(*args, **kwargs):
        raise AssertionError("subprocess.run should not be called when kustomize is missing")

    monkeypatch.setattr(kustomize.subprocess, "run", fail_if_called)

    result = kustomize.KustomizeCheck().run()

    assert result.status is Status.INFO
    assert "not installed" in result.summary


def test_installed_kustomize_reports_version(monkeypatch) -> None:
    monkeypatch.setattr(kustomize.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(kustomize, "_kustomize_version", lambda: VERSION)

    result = kustomize.KustomizeCheck().run()

    assert result.status is Status.OK
    assert VERSION in result.summary


def test_unreadable_version_warns(monkeypatch) -> None:
    monkeypatch.setattr(kustomize.shutil, "which", lambda binary: f"/usr/bin/{binary}")
    monkeypatch.setattr(kustomize, "_kustomize_version", lambda: None)

    result = kustomize.KustomizeCheck().run()

    assert result.status is Status.WARN
    assert "could not be read" in result.summary


def test_version_reads_first_output_line(monkeypatch) -> None:
    class Proc:
        returncode = 0
        stdout = f"{VERSION}\nextra line\n"
        stderr = ""

    def run(args, **kwargs):
        assert args == ["kustomize", "version"]
        return Proc()

    monkeypatch.setattr(kustomize.subprocess, "run", run)

    assert kustomize._kustomize_version() == VERSION


def test_version_is_none_on_nonzero_exit(monkeypatch) -> None:
    class Proc:
        returncode = 1
        stdout = ""
        stderr = "error"

    monkeypatch.setattr(kustomize.subprocess, "run", lambda *args, **kwargs: Proc())

    assert kustomize._kustomize_version() is None


def test_version_is_none_when_kustomize_cannot_start(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise OSError("not found")

    monkeypatch.setattr(kustomize.subprocess, "run", fail)

    assert kustomize._kustomize_version() is None


def test_version_is_none_on_timeout(monkeypatch) -> None:
    def fail(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd=["kustomize", "version"], timeout=3)

    monkeypatch.setattr(kustomize.subprocess, "run", fail)

    assert kustomize._kustomize_version() is None


def test_check_is_discovered() -> None:
    from win_dev_doctor.registry import discover_checks

    assert "kustomize" in {check.id for check in discover_checks()}
