"""Check that kustomize is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _kustomize_version() -> str | None:
    try:
        proc = subprocess.run(
            ["kustomize", "version"],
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


class KustomizeCheck(BaseCheck):
    id = "kustomize"
    name = "kustomize"
    category = "toolchain"
    description = "Check whether kustomize is on PATH and report its version."
    order = 60

    def run(self) -> CheckResult:
        if not shutil.which("kustomize"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="kustomize is not installed or not on PATH (skipped)",
                fix_hint="Install kustomize and ensure its executable directory is on PATH.",
            )

        version = _kustomize_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="kustomize is on PATH but `kustomize version` could not be read",
                fix_hint="Run `kustomize version` in a terminal to see the error, or reinstall kustomize.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"kustomize is installed ({version})",
        )
