
"""Check that Biome (JS/TS linter and formatter) is on PATH."""

from __future__ import annotations

import shutil
import subprocess

from win_dev_doctor.models import BaseCheck, CheckResult, Status


def _biome_version() -> str | None:
    try:
        proc = subprocess.run(
            ["biome", "--version"],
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


class BiomeCheck(BaseCheck):
    id = "biome"
    name = "Biome"
    category = "toolchain"
    description = "Check whether Biome is on PATH and report its version."
    order = 64

    def run(self) -> CheckResult:
        if not shutil.which("biome"):
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.INFO,
                summary="Biome is not installed or not on PATH (skipped)",
                fix_hint=(
                    "Install the standalone Biome binary from "
                    "https://biomejs.dev/guides/getting-started/ "
                    "if you lint JS/TS from the terminal."
                ),
            )

        version = _biome_version()
        if version is None:
            return CheckResult(
                check_id=self.id,
                name=self.name,
                category=self.category,
                status=Status.WARN,
                summary="Biome is on PATH but `biome --version` could not be read",
                fix_hint="Run `biome --version` in a terminal to see the error, or reinstall Biome.",
            )

        return CheckResult(
            check_id=self.id,
            name=self.name,
            category=self.category,
            status=Status.OK,
            summary=f"Biome is installed ({version})",
        )
