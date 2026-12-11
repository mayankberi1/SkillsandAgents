# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "fastmcp-slim[client]==4.2.7",
#     "mcp==2.3.0",
#     "httpx2==2.18.0",
#     "py-key-value-aio[keyring,memory]==0.5.0",
#     "keyring==25.7.0",
#     "filelock==4.2.12",
#     "pytest==9.0.2",
# ]
# ///
"""Check private sign-in, saved grants, and renewal with sample services."""

import asyncio
import json
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import httpx2
import pytest
from key_value.aio.stores.memory import MemoryStore

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import mcp_oauth
from mcp_client import ClientError, MCPClient

URL = "https://tools.example/mcp"
ISSUER = "https://identity.example"


class SampleService:
    def __init__(self):
        self.registration_count = 0
        self.consent_count = 0
        self.refresh_count = 0
        self.calls = 0
        self.access_token = "sample-access-1"
        self.issuer = ISSUER
        self.requests = []

    def callback(self, authorization_url):
        self.consent_count += 1
        query = parse_qs(urlsplit(authorization_url).query)
        redirect = query["redirect_uri"][0]
        return (
            f"{redirect}?code=sample-code&state={quote(query['state'][0])}"
            f"&iss={quote(self.issuer)}"
        )

    def __call__(self, request):
        self.requests.append((str(request.url), request.headers.get("authorization")))
        url = request.url
        if url.host == "tools.example" and url.path.startswith("/.well-known/"):
            return httpx2.Response(
                200,
                json={"resource": URL, "authorization_servers": [self.issuer]},
            )
        if url.host == "identity.example" and url.path.startswith("/.well-known/"):
            return httpx2.Response(
                200,
                json={
                    "issuer": self.issuer,
                    "authorization_endpoint": f"{self.issuer}/authorize",
                    "token_endpoint": f"{self.issuer}/token",
                    "registration_endpoint": f"{self.issuer}/register",
                    "response_types_supported": ["code"],
                    "grant_types_supported": ["authorization_code", "refresh_token"],
                    "token_endpoint_auth_methods_supported": ["none"],
                    "code_challenge_methods_supported": ["S256"],
                },
            )
        if url == httpx2.URL(f"{self.issuer}/register"):
            self.registration_count += 1
            body = json.loads(request.content)
            return httpx2.Response(
                201,
                json={
                    **body,
                    "client_id": "sample-client",
                    "client_id_issued_at": 1,
                },
            )
        if url == httpx2.URL(f"{self.issuer}/token"):
            body = request.content.decode()
            if "grant_type=refresh_token" in body:
                self.refresh_count += 1
                self.access_token = "sample-access-2"
            return httpx2.Response(
                200,
                json={
                    "access_token": self.access_token,
                    "refresh_token": "sample-refresh",
                    "token_type": "Bearer",
                    "expires_in": 1,
                },
            )
        if url != httpx2.URL(URL):
            raise AssertionError(url)
        if request.headers.get("authorization") != f"Bearer {self.access_token}":
            return httpx2.Response(
                401,
                headers={
                    "WWW-Authenticate": (
                        'Bearer resource_metadata="https://tools.example/'
                        '.well-known/oauth-protected-resource"'
                    )
                },
            )
        message = json.loads(request.content)
        method = message["method"]
        if method == "server/discover":
            return httpx2.Response(
                200,
                json={
                    "jsonrpc": "2.0",
                    "id": message["id"],
                    "error": {"code": -32601, "message": "Method not found"},
                },
            )
        if method == "initialize":
            result = {
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "Sample", "version": "1"},
            }
        elif method == "notifications/initialized":
            return httpx2.Response(202)
        elif method == "tools/list":
            result = {
                "tools": [
                    {
                        "name": "echo",
                        "description": "Echo",
                        "inputSchema": {"type": "object"},
                    }
                ]
            }
        elif method == "tools/call":
            self.calls += 1
            result = {
                "content": [
                    {
                        "type": "text",
                        "text": message["params"]["arguments"].get("value", "ok"),
                    }
                ]
            }
        else:
            raise AssertionError(method)
        return httpx2.Response(
            200, json={"jsonrpc": "2.0", "id": message["id"], "result": result}
        )


@pytest.fixture
def service(tmp_path, monkeypatch):
    sample = SampleService()
    store = MemoryStore()
    original = httpx2.AsyncClient
    transport = httpx2.MockTransport(sample)
    monkeypatch.setattr(
        httpx2,
        "AsyncClient",
        lambda **kwargs: original(transport=transport, **kwargs),
    )
    monkeypatch.setattr(mcp_oauth, "_native_keyring", lambda: None)
    monkeypatch.setattr(mcp_oauth, "KeyringStore", lambda **_kwargs: store)
    monkeypatch.setattr(mcp_oauth, "_manual_return_url", sample.callback)
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path))
    settings = tmp_path / "servers.toml"
    settings.write_text(
        f'[servers.remote]\ntransport = "http"\nurl = "{URL}"\nauth = "oauth"\n',
        encoding="utf-8",
    )
    return sample, settings


def run(coroutine):
    return asyncio.run(coroutine)


def test_manual_login_saved_use_and_expired_token_sign_in(service):
    sample, settings = service
    client = MCPClient(settings)
    with pytest.raises(ClientError, match="^sign_in_required$"):
        run(client.list_tools("remote"))
    assert sample.consent_count == 0
    login_result = run(client.login("remote", no_browser=True))
    assert login_result == {
        "server": "remote",
        "status": "signed_in",
    }
    assert sample.consent_count == 1
    assert (
        run(MCPClient(settings).call_tool("remote", "echo", {"value": "ok"}))[
            "content"
        ][0]["text"]
        == "ok"
    )
    assert sample.calls == 1
    assert sample.consent_count == 1
    # After a restart with an expired saved token, the client must ask for a
    # new sign-in and must not send a refresh request to any server (APR-MCP-REQ-006).
    time.sleep(1.2)
    with pytest.raises(ClientError, match="^sign_in_required$"):
        run(MCPClient(settings).list_tools("remote"))
    assert sample.refresh_count == 0
    assert not any(
        urlsplit(url).hostname == "tools.example" and urlsplit(url).path == "/token"
        for url, _ in sample.requests
    )
    assert not any(token == "Bearer sample-access-2" for _, token in sample.requests)


def test_manual_return_rejects_foreign_address_and_denial():
    with pytest.raises(mcp_oauth.AuthFailure, match="invalid_return_address"):
        mcp_oauth._callback_result(
            "http://other.example:1234/callback?code=x&state=y", 1234
        )
    with pytest.raises(mcp_oauth.AuthFailure, match="consent_denied"):
        mcp_oauth._callback_result(
            "http://localhost:1234/callback?error=access_denied", 1234
        )


def test_storage_failure_is_safe(service, monkeypatch):
    _, settings = service
    monkeypatch.setattr(
        mcp_oauth,
        "_native_keyring",
        lambda: (_ for _ in ()).throw(mcp_oauth.AuthFailure("storage_unavailable")),
    )
    with pytest.raises(ClientError, match="^storage_unavailable$"):
        run(MCPClient(settings).list_tools("remote"))


def test_keyring_read_failure_is_storage_unavailable(monkeypatch):
    monkeypatch.setattr(mcp_oauth, "NATIVE_BACKENDS", (__name__,))
    monkeypatch.setattr(
        mcp_oauth.keyring, "get_keyring", lambda: type("NativeBackend", (), {})()
    )

    def fail_read(*_args, **_kwargs):
        raise RuntimeError("keyring locked")

    monkeypatch.setattr(mcp_oauth.keyring, "get_password", fail_read)
    with pytest.raises(mcp_oauth.AuthFailure, match="^storage_unavailable$"):
        mcp_oauth._native_keyring()
