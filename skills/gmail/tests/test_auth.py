# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
#     "pytest==9.0.2",
# ]
# ///
"""Check Gmail's read-only access to the shared Google credential."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from google.oauth2.credentials import Credentials

SCRIPT_DIRECTORY = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIRECTORY))

from gmail import auth  # noqa: E402


class Keyring:
    def __init__(self, serialized: str | None = None) -> None:
        self.value = serialized
        self.reads: list[tuple[str, str]] = []
        self.writes = 0

    def get_password(self, service: str, account: str) -> str | None:
        self.reads.append((service, account))
        return self.value

    def set_password(self, service: str, account: str, value: str) -> None:
        self.writes += 1
        self.value = value

    def delete_password(self, service: str, account: str) -> None:
        self.value = None


def saved_credential(
    scopes: tuple[str, ...] = (auth.GMAIL_READ,),
    *,
    valid: bool = True,
) -> Credentials:
    expiry = datetime.now(timezone.utc) + timedelta(hours=1)
    if not valid:
        expiry = datetime.now(timezone.utc) - timedelta(hours=1)
    return Credentials(
        token="access-token",
        refresh_token="refresh-token",
        token_uri="https://oauth2.googleapis.com/token",
        client_id="client-id",
        client_secret="client-secret",
        scopes=scopes,
        expiry=expiry,
    )


@pytest.fixture
def memory_keyring(monkeypatch: pytest.MonkeyPatch) -> Keyring:
    backend = Keyring()
    monkeypatch.setattr(auth, "NATIVE_BACKEND_MODULES", (__name__,))
    monkeypatch.setattr(auth.keyring, "get_keyring", lambda: backend)
    return backend


def test_reader_uses_shared_entry_and_returns_token_only_credential(memory_keyring: Keyring) -> None:
    memory_keyring.value = saved_credential().to_json()

    result = auth.credentials_for_use({auth.GMAIL_READ})

    assert result.token == "access-token"
    assert result.valid
    assert result.refresh_token is None
    assert result.client_secret is None
    assert memory_keyring.reads == [("google-workspace-gmail", "default")]
    assert memory_keyring.writes == 0


def test_broader_modify_grant_covers_read_only_action(memory_keyring: Keyring) -> None:
    memory_keyring.value = saved_credential((auth.GMAIL_MODIFY,)).to_json()

    assert auth.credentials_for_use({auth.GMAIL_READ}).valid


def test_read_only_grant_does_not_cover_label_change(memory_keyring: Keyring) -> None:
    memory_keyring.value = saved_credential().to_json()

    with pytest.raises(auth.AuthError) as error:
        auth.credentials_for_use({auth.GMAIL_MODIFY})

    assert error.value.code == "insufficient_scope"
    assert "google-auth-provider" in str(error.value)


def test_missing_entry_asks_for_provider(memory_keyring: Keyring) -> None:
    with pytest.raises(auth.AuthError) as error:
        auth.credentials_for_use({auth.GMAIL_READ})

    assert error.value.code == "not_configured"
    assert "google-auth-provider" in str(error.value)


def test_expired_entry_must_be_refreshed_by_provider(memory_keyring: Keyring) -> None:
    memory_keyring.value = saved_credential(valid=False).to_json()

    with pytest.raises(auth.AuthError) as error:
        auth.credentials_for_use({auth.GMAIL_READ})

    assert error.value.code == "reauthorization_required"
    assert "google-auth-provider" in str(error.value)
    assert memory_keyring.writes == 0


@pytest.mark.parametrize("serialized", ["not-json", json.dumps({"token": "bad"})])
def test_invalid_entry_fails_without_secret_output(memory_keyring: Keyring, serialized: str) -> None:
    memory_keyring.value = serialized

    with pytest.raises(auth.AuthError) as error:
        auth.credentials_for_use({auth.GMAIL_READ})

    assert error.value.code == "reauthorization_required"
    assert "access-token" not in str(error.value)


def test_backend_failure_is_safe(monkeypatch: pytest.MonkeyPatch) -> None:
    class BrokenKeyring:
        def get_password(self, service: str, account: str) -> str | None:
            raise RuntimeError("private backend detail")

    monkeypatch.setattr(auth, "NATIVE_BACKEND_MODULES", (__name__,))
    monkeypatch.setattr(auth.keyring, "get_keyring", BrokenKeyring)

    with pytest.raises(auth.AuthError) as error:
        auth.credentials_for_use({auth.GMAIL_READ})

    assert error.value.code == "storage_unavailable"
    assert "private" not in str(error.value)


def test_unsupported_backend_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    class PlaintextKeyring:
        def get_password(self, service: str, account: str) -> str | None:
            return None

    monkeypatch.setattr(auth.keyring, "get_keyring", PlaintextKeyring)

    with pytest.raises(auth.AuthError) as error:
        auth.credentials_for_use({auth.GMAIL_READ})

    assert error.value.code == "storage_unavailable"
