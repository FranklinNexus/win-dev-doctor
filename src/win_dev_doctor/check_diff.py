"""Compare check statuses from two saved `wdd check --json` reports."""

import json
from pathlib import Path

from win_dev_doctor.models import Status


def read_statuses(path: Path) -> dict[str, Status]:
    try:
        rows = json.loads(path.read_bytes())
    except (OSError, ValueError) as exc:
        raise ValueError(f"Cannot read {path}: {exc}") from exc
    if not isinstance(rows, list):
        raise ValueError(f"{path}: expected a JSON array from wdd check --json")

    statuses = {}
    for i, row in enumerate(rows, start=1):
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
            raise ValueError(f"{path}: missing or invalid check ID in row {i}")
        check_id = row["id"]
        if check_id in statuses:
            raise ValueError(f"{path}: duplicate check ID {check_id!r}")
        try:
            statuses[check_id] = Status(row.get("status"))
        except ValueError as exc:
            raise ValueError(f"{path}: invalid status for check {check_id!r}") from exc
    return statuses


def status_change(before: Status | None, after: Status | None) -> str:
    issues = (Status.WARN, Status.FAIL)
    if after is None:
        return "Not in after"
    if after in issues and before not in issues:
        return "New issue"
    if before in issues and after not in issues:
        return "Resolved"
    return "Added" if before is None else "Changed"
