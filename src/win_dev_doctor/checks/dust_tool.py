"""Check that dust (disk usage viewer) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _dust_version() -> str | None:
    try:
        proc = subprocess.run(
            ["dust", "--version"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    output = (proc.stdout or proc.stderr).strip()
    return output.splitlines()[0] if output else None


class DustCheck(BaseCheck):
    id = "dust"
    name = "dust"
    category = "toolchain"
    description = "Check whether dust is on PATH and report its version."
    order = 66

    def run(self) -> CheckResult:
        if not shutil.which("dust"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="dust is not installed or not on PATH (skipped)",
                fix_hint=(
                    "Install dust with `cargo install du-dust` or see "
                    "https://github.com/bootandy/dust "
                    "if you want a quick disk usage view in the terminal."
                ),
            )

        version = _dust_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="dust is on PATH but `dust --version` could not be read",
                fix_hint="Run `dust --version` in a terminal to see the error, or reinstall dust.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"dust is installed ({version})",
        )
