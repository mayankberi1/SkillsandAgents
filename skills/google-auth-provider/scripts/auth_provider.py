#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "google-auth==2.62.0",
#     "google-auth-oauthlib==1.5.0",
#     "keyring==25.7.0",
# ]
# ///
"""Manage one shared Google OAuth credential in the OS keyring."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

import keyring
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

KEYRING_SERVICE = "google-workspace-gmail"
KEYRING_ACCOUNT = "default"
TASKS_READ_WRITE = "https://www.googleapis.com/auth/tasks"
SCOPES = {
    "gmail": {
        "read": frozenset({"https://www.googleapis.com/auth/gmail.readonly"}),
        "label_change": frozenset({"https://www.googleapis.com/auth/gmail.modify"}),
    },
    "tasks": {"read_write": frozenset({TASKS_READ_WRITE})},
}
GMAIL_READ = "https://www.googleapis.com/auth/gmail.readonly"
GMAIL_MODIFY = "https://www.googleapis.com/auth/gmail.modify"
NATIVE_BACKEND_MODULES = (
    "keyring.backends.SecretService",
    "keyring.backends.kwallet",
    "keyring.backends.macOS",
    "keyring.backends.Windows",
)


class AuthError(Exception):
    """An authentication error with safe text and a stable code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _backend():
    try:
        backend = keyring.get_keyring()
        backends = getattr(backend, "backends", (backend,))
        if not backends or any(
            not any(
                type(item).__module__ == prefix or type(item).__module__.startswith(prefix + ".")
                for prefix in NATIVE_BACKEND_MODULES
            )
            for item in backends
        ):
            raise ValueError
        return backend
    except Exception as error:
        raise AuthError("storage_unavailable", "Use a supported native OS keyring. No credential was read or saved.") from error


def _read_serialized() -> str | None:
    try:
        return _backend().get_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
    except AuthError:
        raise
    except Exception as error:
        raise AuthError("storage_unavailable", "Could not read credentials from the system keyring.") from error


def _credentials(serialized: str | None) -> Credentials | None:
    if serialized is None:
        return None
    try:
        data = json.loads(serialized)
        if not isinstance(data, dict):
            raise ValueError
        return Credentials.from_authorized_user_info(data)
    except Exception as error:
        raise AuthError("reauthorization_required", "Saved credentials are invalid. Authorize again.") from error


def _scope_set(credentials: Credentials) -> set[str]:
    return set(credentials.scopes or ())


def _covers(granted: set[str], required: set[str]) -> bool:
    if GMAIL_MODIFY in granted:
        granted = granted | {GMAIL_READ}
    return required.issubset(granted)


def _requested(service: str | None, profiles: Sequence[str] | None) -> set[str]:
    if service is None and not profiles:
        return set()
    if service not in SCOPES or not profiles:
        raise AuthError("invalid_input", "Choose an approved service and one or more profiles.")
    requested: set[str] = set()
    for profile in profiles:
        try:
            requested.update(SCOPES[service][profile])
        except KeyError as error:
            raise AuthError("invalid_input", "The service or permission profile is not approved.") from error
    return requested


def _safe_scopes(scopes: set[str]) -> list[str]:
    names = []
    for scope in sorted(scopes):
        if scope == GMAIL_READ:
            names.append("gmail.readonly")
        elif scope == GMAIL_MODIFY:
            names.append("gmail.modify")
        elif scope == TASKS_READ_WRITE:
            names.append("tasks")
        else:
            names.append("other_approved_scope")
    return names


def _replace(serialized: str, old_serialized: str | None) -> None:
    backend = _backend()
    try:
        backend.set_password(KEYRING_SERVICE, KEYRING_ACCOUNT, serialized)
        if backend.get_password(KEYRING_SERVICE, KEYRING_ACCOUNT) != serialized:
            raise RuntimeError
    except Exception as error:
        try:
            if old_serialized is None:
                try:
                    backend.delete_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
                except Exception:
                    pass
            else:
                backend.set_password(KEYRING_SERVICE, KEYRING_ACCOUNT, old_serialized)
        except Exception:
            pass
        raise AuthError("storage_unavailable", "Credentials could not be safely saved in the system keyring.") from error


def check_status(service: str | None = None, profiles: Sequence[str] | None = None) -> dict[str, object]:
    """Report saved credential state without returning credential values."""
    required = _requested(service, profiles)
    credentials = _credentials(_read_serialized())
    if credentials is None:
        return {"status": "not_configured"}
    granted = _scope_set(credentials)
    if required and not _covers(granted, required):
        return {"status": "insufficient_scope", "granted_scopes": _safe_scopes(granted)}
    if not credentials.valid:
        return {"status": "reauthorization_required", "reason": "credentials_expired_or_invalid"}
    result: dict[str, object] = {"status": "authenticated", "granted_scopes": _safe_scopes(granted)}
    if required:
        result["service"] = service
        result["profiles"] = list(profiles or ())
    return result


def authorise(service: str, profiles: Sequence[str], client_secrets: str) -> dict[str, object]:
    """Authorize approved scopes and replace the shared entry after validation."""
    requested = _requested(service, profiles)
    client_path = Path(client_secrets).expanduser()
    if not client_path.is_file():
        raise AuthError("invalid_input", "The Desktop OAuth client file was not found.")
    old_serialized = _read_serialized()
    old_credentials = _credentials(old_serialized)
    if old_credentials is not None and _covers(_scope_set(old_credentials), requested) and old_credentials.valid:
        return {"status": "authenticated", "granted_scopes": _safe_scopes(_scope_set(old_credentials))}

    try:
        client_data = json.loads(client_path.read_text(encoding="utf-8"))
        client = client_data.get("installed")
        if not isinstance(client, dict) or not client.get("client_id"):
            raise ValueError
        if old_credentials is not None and client["client_id"] != old_credentials.client_id:
            raise AuthError("client_mismatch", "Use the same Google OAuth client as the saved sign-in.")
        full_scope_set = _scope_set(old_credentials) | requested if old_credentials else requested
        flow = InstalledAppFlow.from_client_secrets_file(str(client_path), scopes=sorted(full_scope_set))
        credentials = flow.run_local_server(port=0, open_browser=True, prompt="consent")
    except AuthError:
        raise
    except Exception as error:
        raise AuthError("oauth_cancelled", "Authorization did not complete. Retry from a local browser session.") from error

    granted_scopes = set(credentials.granted_scopes or credentials.scopes or ())
    if not full_scope_set.issubset(granted_scopes):
        raise AuthError("insufficient_scope", "Google did not grant the full permission set.")
    if not credentials.refresh_token:
        raise AuthError("reauthorization_required", "Google did not return a refresh token. The old sign-in is unchanged.")
    if credentials.client_id != client["client_id"]:
        raise AuthError("client_mismatch", "Google returned credentials for a different OAuth client.")
    _replace(credentials.to_json(), old_serialized)
    return {"status": "authenticated", "service": service, "profiles": list(profiles),
            "granted_scopes": _safe_scopes(granted_scopes)}


def refresh_auth(service: str | None = None, profiles: Sequence[str] | None = None) -> dict[str, object]:
    """Refresh the shared access token when needed and save it to the keyring."""
    required = _requested(service, profiles)
    old_serialized = _read_serialized()
    credentials = _credentials(old_serialized)
    if credentials is None:
        raise AuthError("not_configured", "Authorize a Google service first.")
    if required and not _covers(_scope_set(credentials), required):
        raise AuthError("insufficient_scope", "Authorize the requested permission profile first.")
    if credentials.valid:
        return {"status": "already_valid", "granted_scopes": _safe_scopes(_scope_set(credentials))}
    if not credentials.refresh_token:
        raise AuthError("reauthorization_required", "The saved sign-in cannot refresh. Authorize again.")
    try:
        credentials.refresh(Request())
    except GoogleAuthError as error:
        raise AuthError("reauthorization_required", "Google rejected the saved sign-in. Authorize again.") from error
    if not credentials.valid or (required and not _covers(_scope_set(credentials), required)):
        raise AuthError("reauthorization_required", "The refreshed sign-in is invalid or lacks required permissions.")
    _replace(credentials.to_json(), old_serialized)
    return {"status": "refreshed", "granted_scopes": _safe_scopes(_scope_set(credentials))}


def get_token(service: str, profiles: Sequence[str]) -> dict[str, object]:
    """Prepare a usable shared credential; never return a token."""
    status = check_status(service, profiles)
    if status["status"] == "insufficient_scope":
        raise AuthError("insufficient_scope", "Authorize the requested permission profile first.")
    refreshed = refresh_auth(service, profiles)
    return {"status": "ready", "service": service, "profiles": list(profiles),
            "credential_status": refreshed["status"]}


def revoke_auth() -> dict[str, str]:
    """Remove the shared local credential without revoking Google's grant."""
    backend = _backend()
    try:
        if backend.get_password(KEYRING_SERVICE, KEYRING_ACCOUNT) is not None:
            backend.delete_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
    except Exception as error:
        raise AuthError("storage_unavailable", "Could not remove credentials from the system keyring.") from error
    return {"status": "removed_locally", "google_grant": "not_revoked"}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage shared Google sign-in.")
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("check_status", "get_token", "refresh_auth"):
        item = commands.add_parser(command)
        item.add_argument("--service")
        item.add_argument("--profile", action="append")
    authorise_parser = commands.add_parser("authorise")
    authorise_parser.add_argument("--service", required=True)
    authorise_parser.add_argument("--profile", action="append", required=True)
    authorise_parser.add_argument("--client-secrets", required=True)
    commands.add_parser("revoke_auth")
    return parser


def main(arguments: Sequence[str] | None = None) -> int:
    parsed = _parser().parse_args(arguments)
    try:
        if parsed.command == "authorise":
            result = authorise(parsed.service, parsed.profile, parsed.client_secrets)
        elif parsed.command == "check_status":
            result = check_status(parsed.service, parsed.profile)
        elif parsed.command == "refresh_auth":
            result = refresh_auth(parsed.service, parsed.profile)
        elif parsed.command == "get_token":
            result = get_token(parsed.service, parsed.profile)
        else:
            result = revoke_auth()
        print(json.dumps(result, sort_keys=True))
        return 0
    except AuthError as error:
        print(json.dumps({"error": error.code, "message": str(error)}, sort_keys=True))
        return 1
    except Exception:
        print(json.dumps({"error": "internal_error", "message": "The operation failed unexpectedly."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
