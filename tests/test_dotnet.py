"""Tests for the .NET SDK check."""

from __future__ import annotations

import subprocess
from unittest.mock import Mock

import pytest

from win_dev_doctor.checks import dotnet
from win_dev_doctor.models import Status


@pytest.fixture
def run_dotnet(monkeypatch):
    monkeypatch.setattr(dotnet.shutil, "which", lambda _: "dotnet.exe")
    run = Mock()
    monkeypatch.setattr(dotnet.subprocess, "run", run)
    return run


def test_dotnet_not_on_path_is_info(monkeypatch):
    monkeypatch.setattr(dotnet.shutil, "which", lambda _: None)

    result = dotnet.DotnetCheck().run()

    assert result.status is Status.INFO
    assert "PATH" in result.summary


def test_dotnet_reports_selected_sdk_version(run_dotnet):
    run_dotnet.return_value = subprocess.CompletedProcess([], 0, stdout="10.0.100\n")

    result = dotnet.DotnetCheck().run()

    assert result.status is Status.OK
    assert result.summary == ".NET SDK 10.0.100"
    assert run_dotnet.call_args.args[0] == ["dotnet.exe", "--version"]


@pytest.mark.parametrize(
    ("installed", "status", "summary"),
    [
        ("", Status.INFO, "no .NET SDKs are installed"),
        ("10.0.100 [C:\\dotnet\\sdk]\n", Status.WARN, "version could not be read"),
    ],
)
def test_dotnet_distinguishes_missing_sdk_from_selection_failure(run_dotnet, installed, status, summary):
    run_dotnet.side_effect = [
        subprocess.CompletedProcess([], 1, stdout=""),
        subprocess.CompletedProcess([], 0, stdout=installed),
    ]

    result = dotnet.DotnetCheck().run()

    assert result.status is status
    assert summary in result.summary
    assert run_dotnet.call_args.args[0] == ["dotnet.exe", "--list-sdks"]


def test_dotnet_warns_if_command_times_out(run_dotnet):
    run_dotnet.side_effect = subprocess.TimeoutExpired("dotnet.exe", 3)

    result = dotnet.DotnetCheck().run()

    assert result.status is Status.WARN
