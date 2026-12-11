# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "fastmcp-slim[client]==4.2.7",
#     "mcp==2.3.0",
#     "httpx2==2.18.0",
#     "py-key-value-aio[keyring]==0.5.0",
#     "keyring==25.7.0",
#     "filelock==4.2.12",
# ]
# ///
"""Set up private OAuth sign-in for one selected MCP server."""

from __future__ import annotations

import getpass
import hashlib
import os
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import keyring
from fastmcp.client.auth import OAuth
from filelock import AsyncFileLock
from key_value.aio.stores.keyring import KeyringStore
from mcp.client.auth.oauth2 import AuthorizationCodeResult

NATIVE_BACKENDS = (
    "keyring.backends.SecretService",
    "keyring.backends.kwallet",
    "keyring.backends.macOS",
    "keyring.backends.Windows",
)


class AuthFailure(Exception):
    """A sign-in error code that contains no credential data."""


def _native_keyring() -> None:
    try:
        backend = keyring.get_keyring()
        backends = getattr(backend, "backends", (backend,))
        if not backends or any(
            not any(
                type(item).__module__ == prefix
                or type(item).__module__.startswith(prefix + ".")
                for prefix in NATIVE_BACKENDS
            )
            for item in backends
        ):
            raise ValueError
        keyring.get_password("mcp-client-access-check", "read")
    except Exception:  # noqa: BLE001 - Native keyring backends can raise custom errors.
        raise AuthFailure("storage_unavailable") from None


def _record_name(server: str, url: str) -> str:
    return hashlib.sha256(f"{server}\0{url}".encode()).hexdigest()


def lock_for(server: str, url: str) -> AsyncFileLock:
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    directory = cache / "mcp-client" / "locks"
    try:
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    except OSError:
        raise AuthFailure("storage_unavailable") from None
    return AsyncFileLock(directory / f"{_record_name(server, url)}.lock", timeout=10)


def _manual_return_url(authorization_url: str) -> str:
    terminal = "CON" if os.name == "nt" else "/dev/tty"
    try:
        with open(terminal, "r+", encoding="utf-8") as stream:
            print("Open this sign-in address in a browser:", file=stream)
            print(authorization_url, file=stream)
            return getpass.getpass("Paste the full return address: ", stream=stream)
    except (OSError, EOFError, KeyboardInterrupt):
        raise AuthFailure("manual_sign_in_unavailable") from None


def _callback_result(return_url: str, port: int) -> AuthorizationCodeResult:
    try:
        parsed = urlsplit(return_url)
        if (
            parsed.scheme != "http"
            or parsed.hostname != "localhost"
            or parsed.port != port
            or parsed.path != "/callback"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.fragment
        ):
            raise ValueError
        values = parse_qs(parsed.query, keep_blank_values=True)
        if any(len(value) != 1 for value in values.values()):
            raise ValueError
        if values.get("error"):
            raise AuthFailure("consent_denied")
        code = values.get("code", [""])[0]
        state = values.get("state", [""])[0]
        if not code or not state:
            raise ValueError
        return AuthorizationCodeResult(
            code=code, state=state, iss=values.get("iss", [None])[0]
        )
    except AuthFailure:
        raise
    except (ValueError, TypeError):
        raise AuthFailure("invalid_return_address") from None


class SavedOAuth(OAuth):
    """Use saved access and renewal without starting new consent."""

    async def redirect_handler(self, authorization_url: str) -> None:
        raise AuthFailure("sign_in_required")


class ManualOAuth(OAuth):
    """Receive one private browser return through the terminal."""

    async def redirect_handler(self, authorization_url: str) -> None:
        return_url = _manual_return_url(authorization_url)
        self._manual_result = _callback_result(return_url, self.redirect_port)

    async def callback_handler(self) -> AuthorizationCodeResult:
        try:
            return self._manual_result
        except AttributeError:
            raise AuthFailure("invalid_return_address") from None


def build_auth(
    server: str, url: str, config: dict[str, object], mode: str = "saved"
) -> OAuth:
    """Build the approved OAuth provider for one server and one endpoint."""
    if mode not in {"saved", "browser", "manual"}:
        raise AuthFailure("invalid_sign_in_mode")
    scopes = config.get("scopes", [])
    if not isinstance(scopes, list) or any(
        not isinstance(scope, str) or not scope for scope in scopes
    ):
        raise AuthFailure("invalid_oauth_settings")
    callback_port = config.get("callback_port")
    callback_timeout = config.get("callback_timeout", 300)
    if callback_port is not None and (
        type(callback_port) is not int or not 1 <= callback_port <= 65535
    ):
        raise AuthFailure("invalid_oauth_settings")
    if type(callback_timeout) not in {int, float} or callback_timeout <= 0:
        raise AuthFailure("invalid_oauth_settings")
    client_id_env = config.get("client_id_env")
    client_secret_env = config.get("client_secret_env")
    issuer = config.get("issuer")
    if client_id_env is not None and not isinstance(client_id_env, str):
        raise AuthFailure("invalid_oauth_settings")
    if client_secret_env is not None and not isinstance(client_secret_env, str):
        raise AuthFailure("invalid_oauth_settings")
    if issuer is not None and (
        not isinstance(issuer, str) or urlsplit(issuer).scheme != "https"
    ):
        raise AuthFailure("invalid_oauth_settings")
    if client_secret_env and (not client_id_env or not issuer):
        raise AuthFailure("invalid_oauth_settings")
    client_id = os.environ.get(client_id_env) if client_id_env else None
    client_secret = os.environ.get(client_secret_env) if client_secret_env else None
    if (client_id_env and not client_id) or (client_secret_env and not client_secret):
        raise AuthFailure("credential_unavailable")
    _native_keyring()
    provider = {"saved": SavedOAuth, "browser": OAuth, "manual": ManualOAuth}[mode]
    return provider(
        mcp_url=url,
        scopes=scopes,
        token_storage=KeyringStore(
            service_name=f"mcp-client-{_record_name(server, url)}"
        ),
        callback_port=callback_port,
        callback_timeout=float(callback_timeout),
        client_id=client_id,
        client_secret=client_secret,
        issuer=issuer,
    )
