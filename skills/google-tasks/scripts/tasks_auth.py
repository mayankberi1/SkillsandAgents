# /// script
# requires-python = ">=3.12"
# dependencies = ["google-auth==2.62.0", "keyring==25.7.0"]
# ///
"""Read a token-only credential prepared by the shared Google sign-in provider."""

from __future__ import annotations

import json
from datetime import datetime, timezone

import keyring
from google.oauth2.credentials import Credentials

TASKS_READ_WRITE = "https://www.googleapis.com/auth/tasks"
KEYRING_SERVICE = "google-workspace-gmail"
KEYRING_ACCOUNT = "default"
NATIVE_BACKEND_MODULES = (
    "keyring.backends.SecretService",
    "keyring.backends.kwallet",
    "keyring.backends.macOS",
    "keyring.backends.Windows",
)


class AuthError(Exception):
    """A credential error with a code and a message safe for the command output."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def credentials_for_use() -> Credentials:
    """Read a valid access token without loading a refresh token into the API client."""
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
        saved = backend.get_password(KEYRING_SERVICE, KEYRING_ACCOUNT)
    except Exception as error:
        raise AuthError("storage_unavailable", "Could not read sign-in from a supported native keyring.") from error
    if saved is None:
        raise AuthError("not_configured", "Use google-auth-provider to authorize Google Tasks access.")

    try:
        data = json.loads(saved)
        token = data["token"]
        scopes = data["scopes"]
        expiry = datetime.fromisoformat(data["expiry"])
        if not isinstance(token, str) or not token or not isinstance(scopes, list):
            raise ValueError
        if expiry.tzinfo is not None:
            expiry = expiry.astimezone(timezone.utc).replace(tzinfo=None)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise AuthError("reauthorization_required", "Use google-auth-provider to prepare the saved sign-in.") from error

    if TASKS_READ_WRITE not in scopes:
        raise AuthError("insufficient_scope", "Use google-auth-provider to authorize Google Tasks access.")
    credentials = Credentials(token=token, expiry=expiry, scopes=[TASKS_READ_WRITE])
    if not credentials.valid:
        raise AuthError("reauthorization_required", "Use google-auth-provider to refresh the saved sign-in.")
    return credentials
