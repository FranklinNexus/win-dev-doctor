"""Tests for Markdown and HTML diagnostic report rendering."""

from __future__ import annotations

import getpass
from html.parser import HTMLParser

from win_dev_doctor.models import CheckResult, Status
from win_dev_doctor.reporter import render_html_report, render_markdown_report


def test_render_html_and_markdown_escape_and_redact() -> None:
    user = getpass.getuser()
    sample_path = f"C:\\Users\\{user}\\projects\\<unsafe>"
    results = [
        CheckResult(
            check_id="path",
            name="PATH Health",
            category="environment",
            status=Status.WARN,
            summary=f"Issue in {sample_path}",
            details=[f"Missing: {sample_path}"],
            fix_hint="wdd fix --dry-run",
        ),
        CheckResult(
            check_id="symlinks",
            name="Developer Mode",
            category="windows",
            status=Status.OK,
            summary="Ready",
        ),
    ]

    md = render_markdown_report(results, redact=True)
    assert "# win-dev-doctor Report" in md
    assert "\\<USER>\\" in md

    doc = render_html_report(results, redact=True)
    assert "<!DOCTYPE html>" in doc
    assert "win-dev-<span>doctor</span> report" in doc
    assert "&lt;unsafe&gt;" in doc
    assert "&lt;USER&gt;" in doc
    assert "wdd fix --dry-run" in doc


def test_html_report_embeds_an_accessible_theme_control() -> None:
    buttons = []
    scripts = []

    class Controls(HTMLParser):
        def handle_starttag(self, tag, attrs):
            if tag == "button":
                buttons.append(dict(attrs))
            elif tag == "script":
                scripts.append(dict(attrs))

    doc = render_html_report([])
    Controls().feed(doc)
    assert any(b.get("type") == "button" and b.get("aria-pressed") == "false" for b in buttons)
    assert "Light mode</button>" in doc
    assert scripts and all("src" not in script for script in scripts)
