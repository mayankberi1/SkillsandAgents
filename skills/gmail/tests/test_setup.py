# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
#     "pytest==9.0.2",
# ]
# ///
"""Check Gmail's script metadata and auth command boundary."""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import gmail  # noqa: E402


def script_metadata(path: Path) -> dict[str, object]:
    blocks = re.findall(r"(?m)^# /// script\n((?:#(?: .*|)\n)+)# ///$", path.read_text())
    assert len(blocks) == 1, path
    return tomllib.loads("\n".join(line[2:] for line in blocks[0].splitlines()))


def test_gmail_scripts_use_inline_package_metadata() -> None:
    entrypoint = script_metadata(SKILL / "scripts/gmail.py")
    assert entrypoint["requires-python"] == ">=3.12.6"
    assert "google-api-python-client==2.201.0" in entrypoint["dependencies"]
    assert "google-auth==2.62.0" in entrypoint["dependencies"]
    assert "keyring==25.7.0" in entrypoint["dependencies"]
    auth_metadata = script_metadata(Path(gmail.auth.__file__))
    assert auth_metadata["requires-python"] == ">=3.12"
    assert set(auth_metadata["dependencies"]) <= set(entrypoint["dependencies"])
    assert not (SKILL / "scripts/gmail_api.py").exists()
    assert not (SKILL / "requirements.txt").exists()


def test_gmail_cli_no_longer_owns_auth_commands(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as error:
        gmail.main(["auth", "status"])

    assert error.value.code == 2
    assert "invalid choice: 'auth'" in capsys.readouterr().err
