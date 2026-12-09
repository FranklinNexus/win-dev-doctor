"""Report the version of the Clang compiler selected by PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


class ClangCheck(BaseCheck):
    id = "clang"
    name = "Clang"
    category = "toolchain"
    description = "Detect Clang on PATH and report its version."
    order = 39

    def run(self) -> CheckResult:
        executable = shutil.which("clang")
        if executable is None:
            status, summary = Status.INFO, "clang was not found on PATH"
        else:
            try:
                proc = subprocess.run(
                    [executable, "--version"],
                    capture_output=True,
                    text=True,
                    errors="replace",
                    timeout=3,
                    check=True,
                )
                banner = (proc.stdout.strip() or proc.stderr.strip()).splitlines()
            except (OSError, subprocess.SubprocessError):
                banner = []
            if banner:
                status, summary = Status.OK, banner[0]
            else:
                status, summary = Status.WARN, "clang was found, but its version could not be read"

        return CheckResult(
            check_id=self.id, name=self.name, category=self.category, status=status, summary=summary
        )
