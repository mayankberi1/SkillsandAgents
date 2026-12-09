#!/usr/bin/env -S uv run --script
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
"""List configured MCP servers, find their tools, and call one tool."""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import os
import sys
import tomllib
from collections.abc import Callable, Iterator
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import fastmcp
import httpx2
import mcp
from fastmcp.client import Client
from fastmcp.client.transports import StdioTransport, StreamableHttpTransport
from filelock import Timeout as LockTimeout
from mcp_oauth import AuthFailure, build_auth, lock_for

AuthProvider = Callable[[str, str], httpx2.Auth | None]
SDK_ROOTS = (Path(fastmcp.__file__).parent, Path(mcp.__file__).parent)
RESERVED_HEADERS = {
    "accept",
    "connection",
    "content-length",
    "content-type",
    "host",
    "origin",
    "proxy-authorization",
    "transfer-encoding",
}


class ClientError(Exception):
    """An error code that is safe to show to the user."""


@contextmanager
def _suppress_sdk_logs() -> Iterator[None]:
    """Hide SDK diagnostics during one operation while keeping application logs."""
    active = ContextVar("mcp_client_operation", default=False)
    loggers = {
        value
        for name, module in tuple(sys.modules.items())
        if module is not None
        and name.partition(".")[0] in {"fastmcp", "mcp", "httpx2", "httpcore2"}
        for value in vars(module).values()
        if isinstance(value, logging.Logger)
    }
    loggers.update(
        logging.getLogger(name) for name in ("fastmcp", "mcp", "httpx2", "httpcore2")
    )

    def allow(record: logging.LogRecord) -> bool:
        if not active.get():
            return True
        path = Path(record.pathname)
        return not any(path.is_relative_to(root) for root in SDK_ROOTS)

    token = active.set(True)
    try:
        for logger in loggers:
            logger.addFilter(allow)
        yield
    finally:
        active.reset(token)
        for logger in loggers:
            logger.removeFilter(allow)


def _environment(bindings: object) -> dict[str, str]:
    if not isinstance(bindings, dict):
        raise ClientError("invalid_credential_bindings")
    values = {}
    for name, variable in bindings.items():
        if (
            not isinstance(name, str)
            or not isinstance(variable, str)
            or not variable
            or "=" in variable
            or "\0" in variable
        ):
            raise ClientError("invalid_credential_binding")
        value = os.environ.get(variable)
        if not value:
            raise ClientError("credential_unavailable")
        values[name] = value
    return values


def _headers(config: dict[str, Any]) -> tuple[dict[str, str], set[str]]:
    headers = _environment(config.get("headers_env", {}))
    names = {name.lower() for name in headers}
    if len(names) != len(headers) or any(
        name in RESERVED_HEADERS or name.startswith("mcp-") for name in names
    ):
        raise ClientError("invalid_header_name")
    secrets = set(headers.values())
    if "bearer_env" in config:
        if "authorization" in names:
            raise ClientError("duplicate_authorization")
        token = _environment({"token": config["bearer_env"]})["token"]
        headers["Authorization"] = f"Bearer {token}"
        secrets.add(token)
    return headers, secrets


def _redact(value: Any, secrets: set[str]) -> Any:
    if isinstance(value, str):
        for secret in sorted(secrets, key=len, reverse=True):
            value = value.replace(secret, "[redacted]")
        return value
    if isinstance(value, dict):
        return {
            _redact(key, secrets): _redact(item, secrets) for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact(item, secrets) for item in value]
    return value


class MCPClient:
    """Use trusted settings to connect to one selected server."""

    def __init__(self, config_path: Path, *, auth_provider: AuthProvider | None = None):
        try:
            with config_path.open("rb") as source:
                servers = tomllib.load(source)["servers"]
        except (OSError, ValueError, KeyError):
            raise ClientError("invalid_configuration") from None
        if not isinstance(servers, dict) or any(
            not isinstance(name, str) for name in servers
        ):
            raise ClientError("invalid_configuration")
        self.servers = servers
        self.auth_provider = auth_provider

    def list_servers(self) -> list[str]:
        return sorted(self.servers)

    def _transport(
        self,
        server: str,
        config: dict[str, Any],
        timeout: int,
        denied: set[int | str],
        mode: str,
    ) -> tuple[StdioTransport | StreamableHttpTransport, set[str]]:
        if config.get("transport") == "stdio":
            command, args = config.get("command"), config.get("args", [])
            if not isinstance(command, str) or not Path(command).is_absolute():
                raise ClientError("invalid_stdio_command")
            if not isinstance(args, list) or not all(
                isinstance(arg, str) for arg in args
            ):
                raise ClientError("invalid_stdio_arguments")
            env = _environment(config.get("env", {}))
            return StdioTransport(
                command, args, env=env, log_file=Path(os.devnull)
            ), set(env.values())

        if config.get("transport") != "http":
            raise ClientError("invalid_transport")
        url = config.get("url")
        if not isinstance(url, str):
            raise ClientError("invalid_url")
        parsed = urlsplit(url)
        if (
            not parsed.hostname
            or parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
            or parsed.scheme not in {"http", "https"}
        ):
            raise ClientError("invalid_url")
        selected = httpx2.URL(url)
        headers, secrets = _headers(config)
        auth_setting = config.get("auth")
        if auth_setting not in {None, "oauth"}:
            raise ClientError("invalid_auth")
        if auth_setting == "oauth" and (headers or self.auth_provider):
            raise ClientError("duplicate_authorization")
        if parsed.scheme == "http" and (
            parsed.hostname not in {"127.0.0.1", "::1", "localhost"}
            or headers
            or self.auth_provider
            or auth_setting == "oauth"
        ):
            raise ClientError("https_required")
        if auth_setting == "oauth":
            auth = build_auth(server, url, config, mode)
        else:
            auth = self.auth_provider(server, url) if self.auth_provider else None
        if auth and any(name.lower() == "authorization" for name in headers):
            raise ClientError("duplicate_authorization")
        sent = False

        async def check_request(request: httpx2.Request) -> None:
            nonlocal sent
            if request.url != selected:
                for name in headers:
                    request.headers.pop(name, None)
                if (
                    request.url.host == selected.host
                    and b"grant_type=refresh_token" in request.content
                ):
                    raise AuthFailure("sign_in_required")
                if request.url.scheme != "https":
                    raise ClientError("https_required")
                return
            authorization = request.headers.get("authorization", "")
            if authorization:
                secrets.add(authorization)
                if authorization.lower().startswith("bearer "):
                    secrets.add(authorization[7:])
            if (
                request.method != "POST"
                or "application/json" not in request.headers.get("content-type", "")
            ):
                return
            message = json.loads(request.content)
            request.extensions["mcp_client_request_id"] = message.get("id")
            if message.get("method") == "tools/call":
                if sent:
                    raise ClientError("tool_call_already_sent")
                sent = True

        async def check_response(response: httpx2.Response) -> None:
            if response.has_redirect_location:
                denied.add("redirect")
                raise ClientError("endpoint_redirect")
            request_id = response.request.extensions.get("mcp_client_request_id")
            if request_id is not None:
                if response.status_code in {401, 403}:
                    denied.add(request_id)
                else:
                    denied.discard(request_id)

        def factory(**kwargs: Any) -> httpx2.AsyncClient:
            kwargs["follow_redirects"] = False
            kwargs["trust_env"] = False
            kwargs.setdefault("timeout", timeout)
            kwargs["event_hooks"] = {
                "request": [check_request],
                "response": [check_response],
            }
            return httpx2.AsyncClient(**kwargs)

        return StreamableHttpTransport(
            url, headers=headers, auth=auth, httpx_client_factory=factory
        ), secrets

    async def _run(
        self,
        server: str,
        tool_name: str | None,
        arguments: dict[str, Any] | None,
        mode: str = "saved",
    ) -> Any:
        config = self.servers.get(server)
        if not isinstance(config, dict):
            raise ClientError("unknown_server")
        timeout = config.get("timeout", 30)
        if type(timeout) is not int or timeout < 1:
            raise ClientError("invalid_timeout")
        if mode != "saved" and config.get("auth") != "oauth":
            raise ClientError("invalid_login_target")
        operation_timeout = timeout
        if mode != "saved":
            callback_timeout = config.get("callback_timeout", 300)
            if type(callback_timeout) not in {int, float} or callback_timeout <= 0:
                raise ClientError("invalid_oauth_settings")
            operation_timeout += callback_timeout
        denied: set[int | str] = set()
        invoked = False
        try:
            transport, secrets = self._transport(server, config, timeout, denied, mode)
            lock = (
                lock_for(server, config["url"])
                if config.get("auth") == "oauth"
                else nullcontext()
            )
            with _suppress_sdk_logs():
                async with (
                    lock,
                    asyncio.timeout(operation_timeout),
                    Client(transport, timeout=timeout) as client,
                ):
                    tools = await client.list_tools(max_pages=100, cache_mode="bypass")
                    if tool_name is None:
                        return _redact(
                            [
                                {
                                    "name": tool.name,
                                    "description": tool.description,
                                    "inputSchema": tool.input_schema,
                                }
                                for tool in tools
                            ],
                            secrets,
                        )
                    if not any(tool.name == tool_name for tool in tools):
                        raise ClientError("unknown_tool")
                    invoked = True
                    result = await client.call_tool(
                        tool_name, arguments, raise_on_error=False
                    )
                    return _redact(
                        {
                            "isError": result.is_error,
                            "content": [
                                item.model_dump(
                                    mode="json",
                                    by_alias=True,
                                    exclude_none=True,
                                    exclude={"meta"},
                                )
                                for item in result.content
                            ],
                            "structuredContent": result.structured_content,
                        },
                        secrets,
                    )
        except Exception as error:  # noqa: BLE001 - SDK exceptions can contain credentials.
            pending = [error]
            seen: set[int] = set()
            while pending:
                item = pending.pop()
                if id(item) in seen:
                    continue
                seen.add(id(item))
                if isinstance(item, AuthFailure):
                    raise ClientError(str(item)) from None
                if isinstance(item, LockTimeout):
                    raise ClientError("sign_in_busy") from None
                if isinstance(item, ExceptionGroup):
                    pending.extend(item.exceptions)
                if item.__cause__ is not None:
                    pending.append(item.__cause__)
                if item.__context__ is not None:
                    pending.append(item.__context__)
            while isinstance(error, ExceptionGroup) and len(error.exceptions) == 1:
                error = error.exceptions[0]
            if isinstance(error, ClientError) and not invoked:
                raise ClientError(str(error)) from None
            if not invoked and "redirect" in denied:
                raise ClientError("endpoint_redirect") from None
            if not invoked and denied:
                raise ClientError("access_denied") from None
            raise ClientError(
                "tool_outcome_unknown" if invoked else "server_request_failed"
            ) from None

    async def list_tools(self, server: str) -> list[dict[str, Any]]:
        return await self._run(server, None, None)

    async def login(self, server: str, *, no_browser: bool = False) -> dict[str, str]:
        await self._run(server, None, None, "manual" if no_browser else "browser")
        return {"server": server, "status": "signed_in"}

    async def call_tool(
        self, server: str, name: str, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        if not name or not isinstance(arguments, dict):
            raise ClientError("invalid_tool_arguments")
        return await self._run(server, name, arguments)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    commands = parser.add_subparsers(dest="operation", required=True)
    commands.add_parser("list-servers")
    commands.add_parser("list-tools").add_argument("server")
    login = commands.add_parser("login")
    login.add_argument("server")
    login.add_argument("--no-browser", action="store_true")
    call = commands.add_parser("call-tool")
    call.add_argument("server")
    call.add_argument("tool")
    call.add_argument(
        "--arguments", default="{}", help="JSON object or - for standard input"
    )
    args = parser.parse_args()
    try:
        client = MCPClient(args.config)
        if args.operation == "list-servers":
            result = {"servers": client.list_servers()}
        elif args.operation == "list-tools":
            result = {"tools": asyncio.run(client.list_tools(args.server))}
        elif args.operation == "login":
            result = asyncio.run(client.login(args.server, no_browser=args.no_browser))
        else:
            try:
                arguments = (
                    json.load(sys.stdin)
                    if args.arguments == "-"
                    else json.loads(args.arguments)
                )
            except (ValueError, OSError):
                raise ClientError("invalid_tool_arguments") from None
            result = asyncio.run(client.call_tool(args.server, args.tool, arguments))
    except ClientError as error:
        print(json.dumps({"error": str(error)}))
        return 1
    print(json.dumps(result))
    return int(bool(result.get("isError")))


if __name__ == "__main__":
    raise SystemExit(main())
