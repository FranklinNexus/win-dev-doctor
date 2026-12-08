"""Report the .NET SDK selected by dotnet on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


class DotnetCheck(BaseCheck):
    id = "dotnet"
    name = ".NET SDK"
    category = "toolchain"
    description = "Detect the .NET SDK on PATH and report its selected version."
    order = 39

    def _result(self, status: Status, summary: str) -> CheckResult:
        return CheckResult(
            check_id=self.id, name=self.name, category=self.category, status=status, summary=summary
        )

    def run(self) -> CheckResult:
        executable = shutil.which("dotnet")
        if not executable:
            return self._result(Status.INFO, "dotnet was not found on PATH")

        try:
            version = subprocess.run(
                [executable, "--version"], capture_output=True, text=True, timeout=3, check=False
            )
            if version.returncode == 0 and version.stdout.strip():
                return self._result(Status.OK, f".NET SDK {version.stdout.strip()}")

            # The host also exists in runtime-only installs, where --version fails.
            installed = subprocess.run(
                [executable, "--list-sdks"], capture_output=True, text=True, timeout=3, check=True
            )
            if not installed.stdout.strip():
                return self._result(Status.INFO, "dotnet was found, but no .NET SDKs are installed")
        except (OSError, subprocess.SubprocessError):
            pass

        return self._result(Status.WARN, "dotnet was found, but the .NET SDK version could not be read")
