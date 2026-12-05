#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["filelock==4.2.12"]
# ///
"""Save and retrieve non-secret skill settings in one JSON file."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from filelock import FileLock, Timeout

KEY_PATTERN = re.compile(r"^[a-z0-9_-]+(?:\.[a-z0-9_-]+)+$")
LOCK_TIMEOUT_SECONDS = 10
FILE_NAME = "settings.json"


class SettingsError(Exception):
    """An error that can be reported without exposing setting values."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _settings_path() -> Path:
    config_dir = os.environ.get("SKILLSANDAGENTS_CONFIG_DIR")
    if config_dir:
        directory = Path(config_dir).expanduser()
        if not directory.is_absolute():
            raise SettingsError(
                "storage_unavailable",
                "SKILLSANDAGENTS_CONFIG_DIR must be an absolute path.",
            )
    else:
        directory = Path.home() / ".skillsandagents"
    return directory / FILE_NAME


def _validate_key(key: str) -> None:
    if not KEY_PATTERN.fullmatch(key):
        raise SettingsError(
            "invalid_key",
            "Use at least two dot-separated key parts with lowercase letters, digits, _ or -.",
        )


def _validate_settings(data: Any) -> dict[str, str]:
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
        raise SettingsError("settings_invalid", "The settings file has an unsupported format.")

    settings = data.get("settings")
    if not isinstance(settings, dict):
        raise SettingsError("settings_invalid", "The settings file has an invalid settings map.")

    for key, value in settings.items():
        if not isinstance(key, str) or not KEY_PATTERN.fullmatch(key) or not isinstance(value, str):
            raise SettingsError("settings_invalid", "The settings file has an invalid setting.")
    return settings


def _create_empty_file(path: Path) -> None:
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not path.exists():
            _write_settings(path, {})
    except OSError as error:
        raise SettingsError("storage_unavailable", f"Cannot create settings file at {path}.") from error


def _load_settings(path: Path) -> dict[str, str]:
    _create_empty_file(path)
    try:
        with path.open(encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, UnicodeError) as error:
        raise SettingsError("storage_unavailable", f"Cannot read settings file at {path}.") from error
    except json.JSONDecodeError as error:
        raise SettingsError("settings_invalid", f"Settings file at {path} is not valid JSON.") from error

    return _validate_settings(data)


def _write_settings(path: Path, settings: dict[str, str]) -> None:
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=".settings-", suffix=".tmp", delete=False
        ) as file:
            temp_path = Path(file.name)
            os.chmod(temp_path, 0o600)
            json.dump({"version": 1, "settings": settings}, file, ensure_ascii=False, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())

        with temp_path.open(encoding="utf-8") as file:
            _validate_settings(json.load(file))
        os.replace(temp_path, path)
    except SettingsError:
        raise
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise SettingsError("storage_unavailable", f"Cannot write settings file at {path}.") from error
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass


def _with_lock(path: Path, action: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    try:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        lock = FileLock(str(path) + ".lock", timeout=LOCK_TIMEOUT_SECONDS)
        with lock:
            return action()
    except Timeout as error:
        raise SettingsError("lock_timeout", "The settings file is busy. Try again later.") from error
    except OSError as error:
        raise SettingsError("storage_unavailable", f"Cannot access settings folder at {path.parent}.") from error


def get_setting(key: str) -> dict[str, Any]:
    _validate_key(key)
    path = _settings_path()

    def read() -> dict[str, Any]:
        settings = _load_settings(path)
        if key not in settings:
            return {"status": "not_set", "key": key}
        return {"status": "ok", "key": key, "value": settings[key]}

    return _with_lock(path, read)


def set_setting(key: str, value: str) -> dict[str, str]:
    _validate_key(key)
    if not isinstance(value, str):
        raise SettingsError("invalid_value", "The setting value must be text.")
    path = _settings_path()

    def write() -> dict[str, str]:
        settings = _load_settings(path)
        settings[key] = value
        _write_settings(path, settings)
        return {"status": "saved", "key": key}

    return _with_lock(path, write)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    get_parser = commands.add_parser("get_setting", help="Read one setting")
    get_parser.add_argument("--key", required=True)
    set_parser = commands.add_parser("set_setting", help="Save one text setting")
    set_parser.add_argument("--key", required=True)
    set_parser.add_argument("--value", required=True)
    return parser


def main() -> int:
    args = _build_parser().parse_args()
    try:
        result = get_setting(args.key) if args.command == "get_setting" else set_setting(args.key, args.value)
    except SettingsError as error:
        print(json.dumps({"status": "error", "code": error.code, "message": error.message}), file=sys.stderr)
        return 1
    except Exception:
        print(
            json.dumps(
                {"status": "error", "code": "internal_error", "message": "An unexpected error occurred."}
            ),
            file=sys.stderr,
        )
        return 1

    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
