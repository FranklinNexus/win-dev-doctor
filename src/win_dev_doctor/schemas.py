"""JSON Schema for the reports emitted by `wdd check --json` and `wdd path --json`."""

from win_dev_doctor.models import Status

_STRINGS = {"type": "array", "items": {"type": "string"}}

REPORT_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "win-dev-doctor diagnostic report",
    "oneOf": [
        {
            "title": "wdd check --json",
            "type": "array",
            "items": {
                "type": "object",
                "required": ["id", "name", "category", "status", "summary", "details", "fix_hint"],
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "category": {"type": "string"},
                    "status": {"enum": [status.value for status in Status]},
                    "summary": {"type": "string"},
                    "details": _STRINGS,
                    "fix_hint": {"type": ["string", "null"]},
                    "duration_ms": {"type": "number", "minimum": 0},
                },
            },
        },
        {
            "title": "wdd path --json",
            "type": "object",
            "required": ["total_entries", "entries", "missing", "duplicates", "shadows"],
            "properties": {
                "total_entries": {"type": "integer", "minimum": 0},
                "entries": _STRINGS,
                "missing": _STRINGS,
                "duplicates": _STRINGS,
                "shadows": {"type": "object", "additionalProperties": _STRINGS},
            },
        },
    ],
}
