"""Check active Windows Power Plan via `powercfg /getactivescheme`."""

from __future__ import annotations

import subprocess
import sys

from win_dev_doctor.models import BaseCheck, CheckResult, Status


class PowerPlanCheck(BaseCheck):
    id = "power-plan"
    name = "Windows Power Plan"
    category = "windows"
    order = 46

    def run(self) -> list[CheckResult]:
        if sys.platform != "win32":
            return [
                CheckResult(
                    self.id,
                    self.name,
                    self.category,
                    Status.INFO,
                    "Windows-only check (skipped on this OS).",
                )
            ]

        try:
            proc = subprocess.run(
                ["powercfg", "/getactivescheme"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
        except OSError as exc:
            return [
                CheckResult(
                    self.id,
                    self.name,
                    self.category,
                    Status.INFO,
                    f"Could not query powercfg: {exc}",
                )
            ]

        out = (proc.stdout or "").strip()
        if proc.returncode != 0 or not out:
            return [
                CheckResult(
                    self.id,
                    self.name,
                    self.category,
                    Status.INFO,
                    "Could not determine active Windows Power Plan.",
                )
            ]

        low = out.lower()
        if "power saver" in low:
            return [
                CheckResult(
                    self.id,
                    self.name,
                    self.category,
                    Status.WARN,
                    "Active power plan is Power Saver (may throttle builds).",
                    details=out,
                    fix_hint="Switch to Balanced or High Performance in Power Options.",
                )
            ]
        if "high performance" in low or "ultimate performance" in low:
            return [
                CheckResult(
                    self.id,
                    self.name,
                    self.category,
                    Status.OK,
                    "High/Ultimate Performance power plan active.",
                    details=out,
                )
            ]
        return [CheckResult(self.id, self.name, self.category, Status.INFO, f"Active power plan: {out}")]
