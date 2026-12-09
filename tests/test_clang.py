"""Tests for the Clang toolchain diagnostic."""

import subprocess
from unittest.mock import Mock

import pytest

from win_dev_doctor.checks import clang
from win_dev_doctor.models import Status


def test_missing_compiler_is_informational(monkeypatch):
    monkeypatch.setattr(clang.shutil, "which", lambda name: None)
    run = Mock()
    monkeypatch.setattr(clang.subprocess, "run", run)

    assert clang.ClangCheck().run().status is Status.INFO
    run.assert_not_called()


def test_reports_first_version_line_from_selected_compiler(monkeypatch):
    path = "C:/Program Files/LLVM/bin/clang.exe"
    monkeypatch.setattr(clang.shutil, "which", lambda name: path if name == "clang" else None)
    run = Mock(
        return_value=subprocess.CompletedProcess(
            [],
            0,
            stdout="clang version 20.1.0\nTarget: x86_64-pc-windows-msvc\n",
            stderr="",
        )
    )
    monkeypatch.setattr(clang.subprocess, "run", run)

    result = clang.ClangCheck().run()

    assert run.call_args.args[0] == [path, "--version"]
    assert result.status is Status.OK
    assert result.summary == "clang version 20.1.0"


@pytest.mark.parametrize("failure", [None, subprocess.TimeoutExpired("clang", 3), OSError()])
def test_unreadable_version_warns(monkeypatch, failure):
    monkeypatch.setattr(clang.shutil, "which", lambda name: "clang.exe")
    run = Mock(side_effect=failure, return_value=subprocess.CompletedProcess([], 0, stdout="", stderr=""))
    monkeypatch.setattr(clang.subprocess, "run", run)

    assert clang.ClangCheck().run().status is Status.WARN
