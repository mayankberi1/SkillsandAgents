#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
# ]
# ///
"""Read a token-only Gmail credential from the shared OS keyring entry."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import keyring
from google.oauth2.credentials import Credentials

KEYRING_SERVICE = "google-workspace-gmail"
KEYRING_ACCOUNT = "default"
GMAIL_READ = "https://www.googleapis.com/auth/gmail.readonly"
GMAIL_MODIFY = "https://www.googleapis.com/auth/gmail.modify"
NATIVE_BACKEND_MODULES = (
    "keyring.backends.SecretService",
    "keyring.backends.kwallet",
    "keyring.backends.macOS",
    "keyring.backends.Windows",
)


class AuthError(Exception):
    """A safe credential-read failure with a stable code."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _covers(granted: set[str], required: set[str]) -> bool:
    if GMAIL_MODIFY in granted:
        granted = granted | {GMAIL_READ}
    return required.issubset(granted)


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
        raise AuthError("storage_unavailable", "Use a supported native OS keyring.") from error


def credentials_for_use(required_scopes: set[str]) -> Credentials:
    """Read the shared keyring entry and make a credential that cannot refresh."""
    try:
        serialized = _backend().get_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
    except Exception as error:
        raise AuthError("storage_unavailable", "Could not read credentials from the system keyring.") from error
    if serialized is None:
        raise AuthError("not_configured", "Use google-auth-provider to authorize this Gmail action.")
    try:
        data = json.loads(serialized)
        token = data["token"]
        expiry_value = data["expiry"]
        scopes = set(data["scopes"])
        expiry_text = expiry_value.removesuffix("Z")
        expiry = datetime.fromisoformat(expiry_text)
        if expiry.tzinfo is not None:
            expiry = expiry.astimezone(timezone.utc).replace(tzinfo=None)
    except Exception as error:
        raise AuthError("reauthorization_required", "Saved credentials are invalid. Use google-auth-provider.") from error
    if not isinstance(token, str) or not token:
        raise AuthError("reauthorization_required", "No usable access token is saved. Use google-auth-provider.")
    if not _covers(scopes, required_scopes):
        raise AuthError("insufficient_scope", "Use google-auth-provider to authorize the required Gmail permission.")
    credentials = Credentials(token=token, expiry=expiry, scopes=sorted(scopes))
    if not credentials.valid:
        raise AuthError("reauthorization_required", "Use google-auth-provider to refresh the saved sign-in.")
    return credentials
