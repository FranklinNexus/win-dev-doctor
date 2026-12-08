"""Unit tests for Windows Power Plan check."""

from __future__ import annotations

from types import SimpleNamespace

from win_dev_doctor.checks.power_plan import PowerPlanCheck
from win_dev_doctor.models import Status


def test_power_plan_non_windows(monkeypatch) -> None:
    monkeypatch.setattr("win_dev_doctor.checks.power_plan.sys.platform", "linux")
    res = PowerPlanCheck().run()
    assert res[0].status == Status.INFO


def test_power_plan_power_saver_warns(monkeypatch) -> None:
    monkeypatch.setattr("win_dev_doctor.checks.power_plan.sys.platform", "win32")
    monkeypatch.setattr(
        "win_dev_doctor.checks.power_plan.subprocess.run",
        lambda *a, **kw: SimpleNamespace(
            returncode=0,
            stdout="Power Scheme GUID: a1841308-3541-4fab-bc81-f71556f20b4a  (Power saver)",
        ),
    )
    res = PowerPlanCheck().run()
    assert res[0].status == Status.WARN


def test_power_plan_high_performance_ok(monkeypatch) -> None:
    monkeypatch.setattr("win_dev_doctor.checks.power_plan.sys.platform", "win32")
    monkeypatch.setattr(
        "win_dev_doctor.checks.power_plan.subprocess.run",
        lambda *a, **kw: SimpleNamespace(
            returncode=0,
            stdout="Power Scheme GUID: 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c  (High performance)",
        ),
    )
    res = PowerPlanCheck().run()
    assert res[0].status == Status.OK
