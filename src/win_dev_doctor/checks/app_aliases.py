"""Check if WindowsApps execution alias stub shadows real python.exe on PATH."""

from __future__ import annotations

import os
import shutil
import sys

from win_dev_doctor.models import BaseCheck, CheckResult, Status


class AppAliasesCheck(BaseCheck):
    id = "app-aliases"
    name = "Windows App Execution Aliases"
    category = "path"
    order = 16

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

        resolved = shutil.which("python")
        if not resolved:
            return [CheckResult(self.id, self.name, self.category, Status.INFO, "python not found on PATH.")]

        norm = os.path.normcase(os.path.abspath(resolved))
        if f"{os.sep}microsoft{os.sep}windowsapps{os.sep}" in norm:
            return [
                CheckResult(
                    self.id,
                    self.name,
                    self.category,
                    Status.WARN,
                    f"WindowsApps stub shadows python ({resolved}).",
                    fix_hint="Move real Python above %LOCALAPPDATA%\\Microsoft\\WindowsApps in User PATH.",
                )
            ]

        return [
            CheckResult(
                self.id,
                self.name,
                self.category,
                Status.OK,
                f"python resolves to {resolved} (not WindowsApps stub).",
            )
        ]
