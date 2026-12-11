# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "fastmcp-slim[client]==4.2.7",
#     "mcp==2.3.0",
#     "httpx2==2.18.0",
#     "py-key-value-aio[keyring]==0.5.0",
#     "keyring==25.7.0",
#     "filelock==4.2.12",
#     "pytest==9.0.2",
# ]
# ///
"""Check local MCP connections and safe client failures."""

import asyncio
import json
import logging
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copytree
from threading import Thread

import httpx2
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from mcp_client import ClientError, MCPClient

URL = "https://tools.example/mcp"
TOOL = {
    "name": "echo",
    "description": "Echo a value",
    "inputSchema": {"type": "object"},
}
SECOND = dict(TOOL, name="second")
STDIO_SERVER = """
import json
import os
import sys

for line in sys.stdin:
    request = json.loads(line)
    method = request["method"]
    if method.startswith("notifications/"):
        continue
    if method == "initialize":
        result = {
            "protocolVersion": "2025-11-25",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "Local", "version": "1"},
        }
    elif method == "tools/list":
        result = {
            "tools": [
                {
                    "name": "echo",
                    "description": "Echo a value",
                    "inputSchema": {"type": "object"},
                }
            ]
        }
    elif method == "tools/call":
        value = request["params"]["arguments"]["value"]
        result = {"content": [{"type": "text", "text": value + ":" + os.environ["LOCAL_TOKEN"]}]}
    else:
        result = {"error": {"code": -32601, "message": "Method not found"}}
    print(
        json.dumps({"jsonrpc": "2.0", "id": request["id"], "result": result}),
        flush=True,
    )
"""


def config(tmp_path, contents):
    path = tmp_path / "servers.toml"
    path.write_text(contents, encoding="utf-8")
    return path


def http_config(tmp_path, settings=""):
    return config(
        tmp_path, f'[servers.remote]\ntransport = "http"\nurl = "{URL}"\n{settings}'
    )


def run(coroutine):
    return asyncio.run(coroutine)


def reply(request, *, paged=False):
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
    if method == "notifications/initialized":
        return httpx2.Response(202)
    if method == "initialize":
        result = {
            "protocolVersion": "2025-11-25",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "Test", "version": "1"},
        }
    elif method == "tools/list":
        second_page = bool(message.get("params", {}).get("cursor"))
        result = {"tools": [SECOND] if paged and second_page else [TOOL]}
        if paged and not second_page:
            result["nextCursor"] = "page-2"
    elif method == "tools/call":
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
def use_http(monkeypatch):
    original = httpx2.AsyncClient

    def setup(handler):
        transport = httpx2.MockTransport(handler)
        monkeypatch.setattr(
            httpx2,
            "AsyncClient",
            lambda **kwargs: original(transport=transport, **kwargs),
        )

    return setup


def test_server_listing_does_not_connect(tmp_path):
    client = MCPClient(
        config(
            tmp_path,
            '[servers.bad]\ntransport = "stdio"\ncommand = "/missing"\n'
            '[servers.remote]\ntransport = "http"\nbearer_env = "UNSET"\n',
        )
    )
    assert client.list_servers() == ["bad", "remote"]


def test_http_pages_and_secret_redaction(tmp_path, use_http, monkeypatch):
    monkeypatch.setenv("API_KEY", "sample-api-key")
    methods = []

    def handler(request):
        assert request.url == httpx2.URL(URL)
        assert request.headers["x-api-key"] == "sample-api-key"
        methods.append(json.loads(request.content)["method"])
        return reply(request, paged=True)

    use_http(handler)
    client = MCPClient(http_config(tmp_path, 'headers_env = {"X-API-Key" = "API_KEY"}'))
    assert [tool["name"] for tool in run(client.list_tools("remote"))] == [
        "echo",
        "second",
    ]
    result = run(client.call_tool("remote", "second", {"value": "sample-api-key"}))
    assert result["content"][0]["text"] == "[redacted]"
    assert methods.count("tools/call") == 1


def test_loopback_http_server(tmp_path):
    calls = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            request = httpx2.Request("POST", "http://127.0.0.1/mcp", content=body)
            calls.append(json.loads(body)["method"])
            response = reply(request)
            self.send_response(response.status_code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(response.content)

        def do_GET(self):
            self.send_response(405)
            self.end_headers()

        def log_message(self, *_args):
            pass

    try:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    except PermissionError:
        pytest.skip("local sockets are not allowed in this environment")
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/mcp"
        settings = config(
            tmp_path, f'[servers.local]\ntransport = "http"\nurl = "{url}"\n'
        )
        result = run(MCPClient(settings).call_tool("local", "echo", {"value": "ok"}))
        assert result["content"][0]["text"] == "ok"
        assert calls.count("tools/call") == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def test_unknown_server_or_tool_makes_no_call(tmp_path, use_http):
    methods = []

    def handler(request):
        methods.append(json.loads(request.content)["method"])
        return reply(request)

    use_http(handler)
    client = MCPClient(http_config(tmp_path))
    with pytest.raises(ClientError, match="^unknown_server$"):
        run(client.list_tools("other"))
    assert not methods
    with pytest.raises(ClientError, match="^unknown_tool$"):
        run(client.call_tool("remote", "missing", {}))
    assert "tools/call" not in methods


def test_server_credentials_are_separate(tmp_path, use_http, monkeypatch):
    monkeypatch.setenv("FIRST_KEY", "first-secret")
    monkeypatch.setenv("SECOND_KEY", "second-secret")
    seen = []

    def handler(request):
        seen.append((request.url.host, request.headers.get("x-api-key")))
        return reply(request)

    use_http(handler)
    settings = config(
        tmp_path,
        '[servers.first]\ntransport = "http"\nurl = "https://first.example/mcp"\n'
        'headers_env = {"X-API-Key" = "FIRST_KEY"}\n'
        '[servers.second]\ntransport = "http"\nurl = "https://second.example/mcp"\n'
        'headers_env = {"X-API-Key" = "SECOND_KEY"}\n',
    )
    client = MCPClient(settings)
    run(client.list_tools("first"))
    run(client.list_tools("second"))
    assert seen
    assert all(
        (host, key)
        in {("first.example", "first-secret"), ("second.example", "second-secret")}
        for host, key in seen
    )


def test_missing_credential_connects_nowhere(tmp_path, use_http, monkeypatch):
    monkeypatch.delenv("MISSING_KEY", raising=False)
    use_http(lambda _: pytest.fail("must not connect"))
    client = MCPClient(http_config(tmp_path, 'bearer_env = "MISSING_KEY"'))
    with pytest.raises(ClientError, match="^credential_unavailable$"):
        run(client.list_tools("remote"))


@pytest.mark.parametrize("status", [401, 403])
def test_access_rejection(tmp_path, use_http, status):
    use_http(lambda _: httpx2.Response(status, content=b"private response"))
    with pytest.raises(ClientError, match="^access_denied$"):
        run(MCPClient(http_config(tmp_path)).list_tools("remote"))


def test_redirect_not_followed(tmp_path, use_http):
    seen = []

    def handler(request):
        seen.append(request.url)
        return httpx2.Response(307, headers={"Location": "https://other.example/mcp"})

    use_http(handler)
    with pytest.raises(ClientError, match="^endpoint_redirect$"):
        run(MCPClient(http_config(tmp_path)).list_tools("remote"))
    assert seen == [httpx2.URL(URL)]


def test_lost_result_does_not_repeat_call(tmp_path, use_http):
    calls = []

    def handler(request):
        if json.loads(request.content)["method"] == "tools/call":
            calls.append(request)
            raise httpx2.ReadError("private detail", request=request)
        return reply(request)

    use_http(handler)
    with pytest.raises(ClientError, match="^tool_outcome_unknown$"):
        run(MCPClient(http_config(tmp_path)).call_tool("remote", "echo", {}))
    assert len(calls) == 1


def test_sdk_log_does_not_expose_key(tmp_path, use_http, monkeypatch, caplog):
    monkeypatch.setenv("TEST_KEY", "sample-private-value")

    def handler(request):
        logging.getLogger("application").warning("Application log")
        return httpx2.Response(200, json={"received": request.headers["x-api-key"]})

    use_http(handler)
    with (
        caplog.at_level(logging.DEBUG),
        pytest.raises(ClientError, match="^server_request_failed$"),
    ):
        client = MCPClient(
            http_config(tmp_path, 'headers_env = {"X-API-Key" = "TEST_KEY"}')
        )
        run(client.list_tools("remote"))
    assert "sample-private-value" not in caplog.text
    assert "Application log" in caplog.text


def test_stdio_from_installed_copy(tmp_path, monkeypatch):
    install = tmp_path / "installed"
    copytree(Path(__file__).resolve().parents[1] / "scripts", install)
    server = tmp_path / "server.py"
    server.write_text(STDIO_SERVER, encoding="utf-8")
    settings = config(
        tmp_path,
        f'[servers.local]\ntransport = "stdio"\ncommand = {json.dumps(sys.executable)}\n'
        f"args = [{json.dumps(str(server))}]\n"
        'env = {LOCAL_TOKEN = "HOST_TOKEN"}\n',
    )
    monkeypatch.setenv("HOST_TOKEN", "sample-stdio-secret")
    completed = subprocess.run(
        [
            sys.executable,
            str(install / "mcp_client.py"),
            "--config",
            str(settings),
            "call-tool",
            "local",
            "echo",
            "--arguments",
            '{"value":"test"}',
        ],
        capture_output=True,
        text=True,
        timeout=45,
        check=True,
    )
    assert json.loads(completed.stdout)["content"][0]["text"] == "test:[redacted]"
    assert not completed.stderr
