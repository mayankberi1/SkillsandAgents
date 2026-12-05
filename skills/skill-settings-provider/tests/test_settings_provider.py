# /// script
# requires-python = ">=3.12"
# dependencies = ["filelock==4.2.12", "pytest==9.0.2"]
# ///
"""Check shared settings behavior without using the user's settings file."""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

SCRIPT_DIRECTORY = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIRECTORY))

import settings_provider as provider  # noqa: E402


@pytest.fixture
def config_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    directory = tmp_path / "settings"
    monkeypatch.setenv("SKILLSANDAGENTS_CONFIG_DIR", str(directory))
    return directory


def test_first_read_creates_file_and_reports_missing_key(config_dir: Path) -> None:
    assert provider.get_setting("global.output_directory") == {
        "status": "not_set",
        "key": "global.output_directory",
    }

    settings_path = config_dir / "settings.json"
    assert json.loads(settings_path.read_text(encoding="utf-8")) == {"version": 1, "settings": {}}


@pytest.mark.skipif(os.name == "nt", reason="Windows uses inherited folder permissions")
def test_created_folder_and_file_are_private(config_dir: Path) -> None:
    provider.get_setting("global.output_directory")

    assert config_dir.stat().st_mode & 0o777 == 0o700
    assert (config_dir / "settings.json").stat().st_mode & 0o777 == 0o600


def test_set_and_get_preserve_exact_value(config_dir: Path) -> None:
    value = "A folder with spaces/and symbols!"

    assert provider.set_setting("global.output_directory", value) == {
        "status": "saved",
        "key": "global.output_directory",
    }
    assert provider.get_setting("global.output_directory") == {
        "status": "ok",
        "key": "global.output_directory",
        "value": value,
    }


def test_write_keeps_other_keys(config_dir: Path) -> None:
    provider.set_setting("gmail.signature", "Thanks")
    provider.set_setting("global.output_directory", "/tmp/output")

    saved = json.loads((config_dir / "settings.json").read_text(encoding="utf-8"))["settings"]
    assert saved == {"gmail.signature": "Thanks", "global.output_directory": "/tmp/output"}


def test_empty_value_is_saved(config_dir: Path) -> None:
    provider.set_setting("gmail.signature", "")

    assert provider.get_setting("gmail.signature") == {
        "status": "ok",
        "key": "gmail.signature",
        "value": "",
    }


@pytest.mark.parametrize("key", ["", "global", "Global.path", "bad key.name", "one..two"])
def test_invalid_key_is_rejected(key: str) -> None:
    with pytest.raises(provider.SettingsError, match="Use at least two") as error:
        provider.get_setting(key)

    assert error.value.code == "invalid_key"


@pytest.mark.parametrize(
    ("contents", "expected_code"),
    [
        ("{not json", "settings_invalid"),
        ('{"version": 2, "settings": {}}', "settings_invalid"),
        ('{"version": 1, "settings": {"global.path": 12}}', "settings_invalid"),
    ],
)
def test_invalid_file_is_not_replaced(
    config_dir: Path,
    contents: str,
    expected_code: str,
) -> None:
    settings_path = config_dir / "settings.json"
    config_dir.mkdir(parents=True)
    settings_path.write_text(contents, encoding="utf-8")

    with pytest.raises(provider.SettingsError) as error:
        provider.set_setting("global.output_directory", "/tmp/output")

    assert error.value.code == expected_code
    assert settings_path.read_text(encoding="utf-8") == contents


def test_storage_error_is_reported_when_config_path_is_a_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config_file = tmp_path / "not-a-folder"
    config_file.write_text("content", encoding="utf-8")
    monkeypatch.setenv("SKILLSANDAGENTS_CONFIG_DIR", str(config_file))

    with pytest.raises(provider.SettingsError) as error:
        provider.get_setting("global.output_directory")

    assert error.value.code == "storage_unavailable"


def test_relative_config_path_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SKILLSANDAGENTS_CONFIG_DIR", "relative-folder")

    with pytest.raises(provider.SettingsError) as error:
        provider.get_setting("global.output_directory")

    assert error.value.code == "storage_unavailable"


def test_concurrent_writes_keep_both_keys(config_dir: Path) -> None:
    values = [("first.value", "one"), ("second.value", "two")]

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda item: provider.set_setting(*item), values))

    saved = json.loads((config_dir / "settings.json").read_text(encoding="utf-8"))["settings"]
    assert saved == {"first.value": "one", "second.value": "two"}


def test_cli_set_result_does_not_print_value(
    config_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "settings_provider.py",
            "set_setting",
            "--key=global.output_directory",
            "--value=private-value",
        ],
    )

    assert provider.main() == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == {"status": "saved", "key": "global.output_directory"}
    assert "private-value" not in output.out
