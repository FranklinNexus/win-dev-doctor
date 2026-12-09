from pathlib import Path

import pytest

from win_dev_doctor.checks.starship_config import StarshipConfigCheck
from win_dev_doctor.models import Status


@pytest.fixture
def default_config(tmp_path, monkeypatch):
    monkeypatch.delenv("STARSHIP_CONFIG", raising=False)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    config = tmp_path / ".config" / "starship.toml"
    config.parent.mkdir()
    return config


def test_missing_default_is_optional(default_config):
    result = StarshipConfigCheck().run()
    assert result.status is Status.INFO
    assert str(default_config) in result.summary


def test_valid_default_config(default_config):
    default_config.write_text('[character]\nsuccess_symbol = "✓"\n', encoding="utf-8")
    assert StarshipConfigCheck().run().status is Status.OK


@pytest.mark.parametrize("contents", [b"[broken", b'format = "\xff"'])
def test_invalid_config_warns(default_config, contents):
    default_config.write_bytes(contents)
    result = StarshipConfigCheck().run()
    assert result.status is Status.WARN
    assert "Invalid TOML" in result.summary


def test_override_takes_precedence(default_config, tmp_path, monkeypatch):
    default_config.write_text("[broken", encoding="utf-8")
    custom = tmp_path / "custom.toml"
    monkeypatch.setenv("STARSHIP_CONFIG", str(custom))
    result = StarshipConfigCheck().run()
    assert result.status is Status.WARN
    assert str(custom) in result.summary
    custom.write_text("add_newline = false", encoding="utf-8")
    assert StarshipConfigCheck().run().status is Status.OK


def test_config_path_is_a_directory(default_config):
    default_config.mkdir()
    result = StarshipConfigCheck().run()
    assert result.status is Status.WARN
    assert "Could not read" in result.summary
