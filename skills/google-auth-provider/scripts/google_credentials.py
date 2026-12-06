# /// script
# requires-python = ">=3.12"
# dependencies = ["google-auth==2.62.0", "keyring==25.7.0"]
# ///
"""Shared keyring and access-token reader for Google service skills."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import keyring
from google.oauth2.credentials import Credentials

KEYRING_SERVICE = "google-workspace-gmail"
KEYRING_ACCOUNT = "default"
GMAIL_READ = "https://www.googleapis.com/auth/gmail.readonly"
GMAIL_MODIFY = "https://www.googleapis.com/auth/gmail.modify"
TASKS_READ_WRITE = "https://www.googleapis.com/auth/tasks"
CALENDAR_PERMISSIONS = frozenset({
    "https://www.googleapis.com/auth/calendar.calendarlist.readonly",
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/calendar.events.freebusy",
})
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


def native_keyring():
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


def read_saved_credential() -> str | None:
    try:
        return native_keyring().get_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
    except AuthError:
        raise
    except Exception as error:
        raise AuthError("storage_unavailable", "Could not read credentials from the system keyring.") from error


def covers(granted: set[str], required: set[str]) -> bool:
    if GMAIL_MODIFY in granted:
        granted = granted | {GMAIL_READ}
    return required.issubset(granted)


def credentials_for_use(required: set[str]) -> Credentials:
    """Read a valid access token for a client without granting it refresh access."""
    saved = read_saved_credential()
    if saved is None:
        raise AuthError("not_configured", "Use google-auth-provider to authorize this action.")
    try:
        data = json.loads(saved)
        token = data["token"]
        expiry_text = data["expiry"]
        scopes = data["scopes"]
        if not isinstance(token, str) or not token or not isinstance(expiry_text, str):
            raise ValueError
        if not isinstance(scopes, list) or any(not isinstance(scope, str) for scope in scopes):
            raise ValueError
        expiry = datetime.fromisoformat(expiry_text.removesuffix("Z"))
        granted = set(scopes)
        if expiry.tzinfo is not None:
            expiry = expiry.astimezone(timezone.utc).replace(tzinfo=None)
    except (KeyError, TypeError, ValueError) as error:
        raise AuthError("reauthorization_required", "Use google-auth-provider to prepare the saved sign-in.") from error

    if not covers(granted, required):
        raise AuthError("insufficient_scope", "Use google-auth-provider to authorize the required Google permission.")
    credentials = Credentials(token=token, expiry=expiry, scopes=sorted(granted))
    if not credentials.valid:
        raise AuthError("reauthorization_required", "Use google-auth-provider to refresh the saved sign-in.")
    return credentials
