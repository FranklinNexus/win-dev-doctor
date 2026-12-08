"""Tests for check auto-discovery registry."""

from win_dev_doctor.registry import discover_checks


def test_discover_all_checks() -> None:
    checks = discover_checks()
    ids = {c.id for c in checks}
    expected = {
        "path",
        "env",
        "long-paths",
        "symlinks",
        "tools",
        "git",
        "wsl",
        "ports",
        "caches",
        "defender",
    }
    assert expected.issubset(ids)


def test_discover_filtered_checks() -> None:
    checks = discover_checks(["path", "ports"])
    assert [c.id for c in checks] == ["path", "ports"]


def test_discover_unknown_check_returns_empty() -> None:
    assert discover_checks(["does-not-exist"]) == []


def test_discover_checks_loads_entry_point_plugins(monkeypatch) -> None:
    from win_dev_doctor.models import BaseCheck, CheckResult, Status
    from win_dev_doctor.registry import discover_checks

    class CustomPluginCheck(BaseCheck):
        id = "custom-ep-plugin"
        name = "Custom EP Plugin"
        category = "toolchain"
        order = 999

        def run(self) -> list[CheckResult]:
            return [CheckResult(self.id, self.name, Status.OK, "ok")]

    class _FakeEP:
        def load(self):
            return CustomPluginCheck

    monkeypatch.setattr(
        "win_dev_doctor.registry.importlib.metadata.entry_points",
        lambda group=None: [_FakeEP()] if group == "win_dev_doctor.checks" else [],
    )
    checks = discover_checks(selected_ids=["custom-ep-plugin"])
    assert len(checks) == 1
    assert checks[0].id == "custom-ep-plugin"
