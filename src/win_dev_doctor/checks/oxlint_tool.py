"""Check that oxlint (JS/TS linter) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _oxlint_version() -> str | None:
    try:
        proc = subprocess.run(
            ["oxlint", "--version"],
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


class OxlintCheck(BaseCheck):
    id = "oxlint"
    name = "oxlint"
    category = "toolchain"
    description = "Check whether oxlint is on PATH and report its version."
    order = 67

    def run(self) -> CheckResult:
        if not shutil.which("oxlint"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="oxlint is not installed or not on PATH (skipped)",
                fix_hint=(
                    "Install oxlint with `npm install -g oxlint`, or grab the standalone "
                    "binary from https://oxc.rs/docs/guide/usage/linter.html, if you lint "
                    "JS/TS from the terminal."
                ),
            )

        version = _oxlint_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="oxlint is on PATH but `oxlint --version` could not be read",
                fix_hint="Run `oxlint --version` in a terminal to see the error, or reinstall oxlint.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"oxlint is installed ({version})",
        )
