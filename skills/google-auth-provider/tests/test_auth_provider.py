# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "google-auth==2.62.0",
#     "google-auth-oauthlib==1.5.0",
#     "keyring==25.7.0",
#     "pytest==9.0.2",
# ]
# ///
"""Check shared Google auth behavior without network or a real keyring."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock

import pytest
from google.oauth2.credentials import Credentials

SCRIPT_DIRECTORY = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIRECTORY))

import auth_provider as provider  # noqa: E402
import google_credentials  # noqa: E402


class Keyring:
    def __init__(self) -> None:
        self.values: dict[tuple[str, str], str] = {}

    def get_password(self, service: str, account: str) -> str | None:
        return self.values.get((service, account))

    def set_password(self, service: str, account: str, value: str) -> None:
        self.values[(service, account)] = value

    def delete_password(self, service: str, account: str) -> None:
        del self.values[(service, account)]


def credential(
    scopes: tuple[str, ...] = (provider.GMAIL_READ,),
    *,
    token: str = "access-token",
    valid: bool = True,
    refresh_token: str | None = "refresh-token",
    client_id: str = "client-id",
    client_secret: str | None = "client-secret",
    granted_scopes: tuple[str, ...] | None = None,
) -> Credentials:
    expiry = datetime.now(timezone.utc) + timedelta(hours=1)
    if not valid:
        expiry = datetime.now(timezone.utc) - timedelta(hours=1)
    result = Credentials(
        token=token,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=scopes,
        expiry=expiry,
    )
    if granted_scopes is not None:
        result._granted_scopes = list(granted_scopes)
    return result


@pytest.fixture
def memory_keyring(monkeypatch: pytest.MonkeyPatch) -> Keyring:
    backend = Keyring()
    monkeypatch.setattr(google_credentials, "NATIVE_BACKEND_MODULES", (__name__,))
    monkeypatch.setattr(google_credentials.keyring, "get_keyring", lambda: backend)
    return backend


def save(backend: Keyring, value: Credentials) -> str:
    serialized = value.to_json()
    backend.set_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT, serialized)
    return serialized


def client_file(tmp_path: Path, client_id: str = "client-id") -> Path:
    path = tmp_path / "desktop-client.json"
    path.write_text(json.dumps({"installed": {"client_id": client_id, "client_secret": "client-secret"}}))
    return path


def test_check_status_returns_safe_scope_names(memory_keyring: Keyring) -> None:
    save(memory_keyring, credential())

    result = provider.check_status("gmail", ["read"])

    assert result == {
        "status": "authenticated",
        "granted_scopes": ["gmail.readonly"],
        "service": "gmail",
        "profiles": ["read"],
    }
    assert "access-token" not in json.dumps(result)
    assert "client-secret" not in json.dumps(result)


def test_status_reports_missing_and_insufficient_access(memory_keyring: Keyring) -> None:
    assert provider.check_status()["status"] == "not_configured"
    save(memory_keyring, credential())
    assert provider.check_status("gmail", ["label_change"])["status"] == "insufficient_scope"


def test_unknown_service_or_profile_is_rejected() -> None:
    with pytest.raises(provider.AuthError) as error:
        provider.check_status("calendar", ["read"])
    assert error.value.code == "invalid_input"


@pytest.mark.parametrize(
    "service,profile,added_scope",
    [("gmail", "label_change", provider.GMAIL_MODIFY), ("tasks", "read_write", provider.TASKS_READ_WRITE)],
)
def test_authorise_requests_scope_union_and_replaces_saved_entry(
    memory_keyring: Keyring,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    service: str,
    profile: str,
    added_scope: str,
) -> None:
    old_value = credential()
    previous = save(memory_keyring, old_value)
    client = client_file(tmp_path)
    scopes = (provider.GMAIL_READ, added_scope)
    returned = credential(scopes=scopes, granted_scopes=scopes)
    captured: dict[str, object] = {}

    class Flow:
        def run_local_server(self, **kwargs: object) -> Credentials:
            captured["options"] = kwargs
            return returned

    def make_flow(path: str, *, scopes: list[str]) -> Flow:
        captured["client_path"] = path
        captured["scopes"] = tuple(scopes)
        return Flow()

    monkeypatch.setattr(provider.InstalledAppFlow, "from_client_secrets_file", make_flow)

    result = provider.authorise(service, [profile], str(client))

    assert result["status"] == "authenticated"
    assert captured["client_path"] == str(client)
    assert set(captured["scopes"]) == set(scopes)
    assert captured["options"] == {"port": 0, "open_browser": True, "prompt": "consent"}
    saved = memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT)
    assert saved is not None and saved != previous
    assert json.loads(saved)["refresh_token"] == "refresh-token"
    if service == "tasks":
        assert result["granted_scopes"] == ["gmail.readonly", "tasks"]
        assert provider.get_token("tasks", ["read_write"])["status"] == "ready"
        assert provider.get_token("gmail", ["read"])["status"] == "ready"


@pytest.mark.parametrize("result_kind", ["cancel", "partial_scope", "no_refresh_token"])
def test_failed_consent_keeps_old_entry(
    memory_keyring: Keyring,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    result_kind: str,
) -> None:
    previous = save(memory_keyring, credential())
    client = client_file(tmp_path)

    class Flow:
        def run_local_server(self, **kwargs: object) -> Credentials:
            if result_kind == "cancel":
                raise RuntimeError("private OAuth details")
            if result_kind == "partial_scope":
                return credential(
                    scopes=(provider.GMAIL_MODIFY,),
                    granted_scopes=(provider.GMAIL_MODIFY,),
                )
            return credential(
                scopes=(provider.GMAIL_READ, provider.GMAIL_MODIFY),
                granted_scopes=(provider.GMAIL_READ, provider.GMAIL_MODIFY),
                refresh_token=None,
            )

    monkeypatch.setattr(provider.InstalledAppFlow, "from_client_secrets_file", lambda *a, **k: Flow())

    with pytest.raises(provider.AuthError) as error:
        provider.authorise("gmail", ["label_change"], str(client))

    assert error.value.code in {"oauth_cancelled", "insufficient_scope", "reauthorization_required"}
    assert "private OAuth details" not in str(error.value)
    assert memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT) == previous


def test_authorise_rejects_a_different_oauth_client(
    memory_keyring: Keyring,
    tmp_path: Path,
) -> None:
    previous = save(memory_keyring, credential())

    with pytest.raises(provider.AuthError) as error:
        provider.authorise("gmail", ["label_change"], str(client_file(tmp_path, "other-client")))

    assert error.value.code == "client_mismatch"
    assert memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT) == previous


def test_authorise_skips_consent_when_access_already_exists(
    memory_keyring: Keyring,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    save(memory_keyring, credential((provider.GMAIL_MODIFY,)))
    monkeypatch.setattr(
        provider.InstalledAppFlow,
        "from_client_secrets_file",
        lambda *a, **k: pytest.fail("consent was not needed"),
    )

    result = provider.authorise("gmail", ["read"], str(client_file(tmp_path)))

    assert result["status"] == "authenticated"


def test_refresh_auth_saves_refreshed_credential(
    memory_keyring: Keyring,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    save(memory_keyring, credential(valid=False))

    def refresh(value: Credentials, request: object) -> None:
        value.token = "fresh-token"
        value.expiry = (datetime.now(timezone.utc) + timedelta(hours=1)).replace(tzinfo=None)

    monkeypatch.setattr(Credentials, "refresh", refresh)

    result = provider.refresh_auth("gmail", ["read"])

    saved = memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT)
    assert result["status"] == "refreshed"
    assert saved is not None and json.loads(saved)["token"] == "fresh-token"


def test_refresh_failure_hides_google_error(
    memory_keyring: Keyring,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    previous = save(memory_keyring, credential(valid=False))

    def fail_refresh(value: Credentials, request: object) -> None:
        raise provider.GoogleAuthError("private refresh details")

    monkeypatch.setattr(Credentials, "refresh", fail_refresh)

    with pytest.raises(provider.AuthError) as error:
        provider.refresh_auth("gmail", ["read"])

    assert error.value.code == "reauthorization_required"
    assert "private refresh details" not in str(error.value)
    assert memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT) == previous


def test_get_token_never_returns_a_token(memory_keyring: Keyring) -> None:
    save(memory_keyring, credential())

    result = provider.get_token("gmail", ["read"])

    assert result["status"] == "ready"
    assert result["credential_status"] == "already_valid"
    assert "access-token" not in json.dumps(result)


def test_provider_cli_reports_status_as_safe_json(
    memory_keyring: Keyring,
    capsys: pytest.CaptureFixture[str],
) -> None:
    save(memory_keyring, credential())

    assert provider.main(["check_status", "--service", "gmail", "--profile", "read"]) == 0

    captured = capsys.readouterr()
    result = json.loads(captured.out)
    assert result["status"] == "authenticated"
    assert captured.err == ""
    assert "access-token" not in captured.out


def test_revoke_removes_only_local_credential(memory_keyring: Keyring) -> None:
    save(memory_keyring, credential())

    assert provider.revoke_auth() == {"status": "removed_locally", "google_grant": "not_revoked"}
    assert memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT) is None


def test_unsupported_backend_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    class PlaintextKeyring(Keyring):
        pass

    monkeypatch.setattr(google_credentials, "NATIVE_BACKEND_MODULES", ())
    monkeypatch.setattr(google_credentials.keyring, "get_keyring", PlaintextKeyring)

    with pytest.raises(provider.AuthError) as error:
        provider.check_status()

    assert error.value.code == "storage_unavailable"


@pytest.mark.parametrize("complete_grant", [True, False])
def test_calendar_consent_keeps_existing_gmail_and_tasks_permissions(
    memory_keyring: Keyring, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, complete_grant: bool,
) -> None:
    existing = {provider.GMAIL_READ, provider.TASKS_READ_WRITE}
    previous = save(memory_keyring, credential(tuple(existing)))
    calendar_scopes = {
        "https://www.googleapis.com/auth/calendar.calendarlist.readonly",
        "https://www.googleapis.com/auth/calendar.events",
        "https://www.googleapis.com/auth/calendar.events.freebusy",
    }
    requested = calendar_scopes | existing

    class Flow:
        def run_local_server(self, **kwargs: object) -> Credentials:
            granted = requested if complete_grant else requested - {provider.TASKS_READ_WRITE}
            return credential(scopes=tuple(requested), granted_scopes=tuple(granted))

    install_flow = Mock(return_value=Flow())
    monkeypatch.setattr(provider.InstalledAppFlow, "from_client_secrets_file", install_flow)
    client = client_file(tmp_path)

    if complete_grant:
        result = provider.authorise("calendar", ["read_write"], str(client))
        assert set(result["granted_scopes"]) == {
            "gmail.readonly", "tasks", "calendar.calendarlist.readonly", "calendar.events", "calendar.events.freebusy",
        }
        assert provider.get_token("calendar", ["read_write"])["status"] == "ready"
        assert provider.get_token("gmail", ["read"])["status"] == "ready"
        assert provider.get_token("tasks", ["read_write"])["status"] == "ready"
    else:
        with pytest.raises(provider.AuthError) as error:
            provider.authorise("calendar", ["read_write"], str(client))
        assert error.value.code == "insufficient_scope"
        assert memory_keyring.get_password(provider.KEYRING_SERVICE, provider.KEYRING_ACCOUNT) == previous

    assert set(install_flow.call_args.kwargs["scopes"]) == requested
