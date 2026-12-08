"""Unit tests for Windows App Execution Aliases check."""

from __future__ import annotations

from win_dev_doctor.checks.app_aliases import AppAliasesCheck
from win_dev_doctor.models import Status


def test_app_aliases_non_windows(monkeypatch) -> None:
    monkeypatch.setattr("win_dev_doctor.checks.app_aliases.sys.platform", "darwin")
    res = AppAliasesCheck().run()
    assert res[0].status == Status.INFO


def test_app_aliases_warns_when_windowsapps_wins(monkeypatch) -> None:
    monkeypatch.setattr("win_dev_doctor.checks.app_aliases.sys.platform", "win32")
    monkeypatch.setattr(
        "win_dev_doctor.checks.app_aliases.shutil.which",
        lambda name: r"C:\Users\dev\AppData\Local\Microsoft\WindowsApps\python.exe",
    )
    res = AppAliasesCheck().run()
    assert res[0].status == Status.WARN


def test_app_aliases_ok_for_real_python(monkeypatch) -> None:
    monkeypatch.setattr("win_dev_doctor.checks.app_aliases.sys.platform", "win32")
    monkeypatch.setattr(
        "win_dev_doctor.checks.app_aliases.shutil.which",
        lambda name: r"C:\Python312\python.exe",
    )
    res = AppAliasesCheck().run()
    assert res[0].status == Status.OK
