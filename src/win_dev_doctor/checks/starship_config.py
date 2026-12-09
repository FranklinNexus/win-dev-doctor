"""Check the syntax of the active Starship configuration file."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from win_dev_doctor.models import BaseCheck, CheckResult, Status

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


class StarshipConfigCheck(BaseCheck):
    id = "starship-config"
    name = "Starship configuration"
    category = "toolchain"
    description = "Validate the TOML syntax of the Starship prompt configuration."

    def run(self) -> CheckResult:
        override = os.environ.get("STARSHIP_CONFIG")
        path = Path(override) if override is not None else Path.home() / ".config" / "starship.toml"
        try:
            with path.open("rb") as config:
                tomllib.load(config)
        except FileNotFoundError:
            if override is None:
                status, summary = Status.INFO, f"No Starship configuration at {path} (optional)"
            else:
                status, summary = Status.WARN, f"STARSHIP_CONFIG points to a missing file: {path}"
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
            status, summary = Status.WARN, f"Invalid TOML in {path}: {exc}"
        except OSError as exc:
            status, summary = Status.WARN, f"Could not read Starship configuration at {path}: {exc}"
        else:
            status, summary = Status.OK, f"Valid TOML in {path}"

        return CheckResult(
            check_id=self.id, name=self.name, category=self.category, status=status, summary=summary
        )
