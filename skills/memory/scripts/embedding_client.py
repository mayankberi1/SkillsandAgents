# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Embedding requests with checked addresses and no redirects or proxy use."""

from __future__ import annotations

import http.client
import ipaddress
import json
import math
import socket
import ssl
import unicodedata
import urllib.parse

TEMPLATE_VERSION = 2
DETAIL_FIELDS = ("what", "why", "who", "when", "how")
MAX_RESPONSE = 32 * 1024 * 1024


class EmbeddingError(Exception):
    """A safe embedding failure."""


def _addresses(host: str, port: int) -> list[str]:
    try:
        addresses = list(
            dict.fromkeys(
                row[4][0]
                for row in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            )
        )
    except OSError as exc:
        raise EmbeddingError("embedding_unavailable: address lookup failed.") from exc
    if not addresses:
        raise EmbeddingError("embedding_unavailable: no address found.")
    return addresses


def _private(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    networks = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "fc00::/7")
    return ip.is_loopback or any(ip in ipaddress.ip_network(n) for n in networks)


def _endpoint(base_url: str) -> tuple[urllib.parse.SplitResult, list[str]]:
    try:
        if not isinstance(base_url, str) or any(ord(c) < 33 for c in base_url):
            raise ValueError
        parsed = urllib.parse.urlsplit(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError
        if (
            parsed.username is not None
            or parsed.password is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        addresses = _addresses(parsed.hostname, port)
        private_host = parsed.hostname.endswith((".local", ".lan", ".internal"))
        if (parsed.scheme == "http" or private_host) and not all(
            map(_private, addresses)
        ):
            raise ValueError
    except (ValueError, TypeError) as exc:
        raise EmbeddingError(
            "invalid_endpoint: use private HTTP or public HTTPS without credentials."
        ) from exc
    return parsed, addresses


def check_base_url(base_url: str) -> str:
    _endpoint(base_url)
    return base_url.rstrip("/") + "/embeddings"


def fact_text(fact: dict) -> str:
    text = fact.get("fact") or fact.get("what", "")
    parts = [text] if text else []
    for name in DETAIL_FIELDS:
        value = fact.get(name, "")
        if value and " ".join(unicodedata.normalize("NFC", value).split()) != " ".join(
            unicodedata.normalize("NFC", text).split()
        ):
            parts.append(f"{name}: {value}")
    return "\n".join(parts)


def _check_vector(vector: object) -> list[float]:
    if not isinstance(vector, list) or not vector:
        raise EmbeddingError("invalid_vector: expected a nonempty list.")
    if any(
        type(value) not in (int, float) or not math.isfinite(value) for value in vector
    ):
        raise EmbeddingError("invalid_vector: values must be finite numbers.")
    return [float(value) for value in vector]


def embed(
    texts: list[str],
    base_url: str,
    model: str,
    api_key: str | None = None,
    expected_size: int | None = None,
) -> list[list[float]]:
    if not texts or any(not isinstance(text, str) or not text for text in texts):
        raise EmbeddingError("invalid_input: embedding text is required.")
    if not isinstance(model, str) or not model.strip():
        raise EmbeddingError("invalid_input: a model is required.")
    parsed, addresses = _endpoint(base_url)
    port = parsed.port or (443 if parsed.scheme == "https" else 80)
    connection = http.client.HTTPConnection(parsed.hostname, port, timeout=30)
    raw = None
    try:
        # Connect to the checked numeric address. TLS still checks the original name.
        raw = socket.create_connection((addresses[0], port), timeout=30)
        if parsed.scheme == "https":
            raw = ssl.create_default_context().wrap_socket(
                raw, server_hostname=parsed.hostname
            )
        connection.sock = raw
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = "Bearer " + api_key
        body = json.dumps({"model": model, "input": texts, "encoding_format": "float"})
        connection.request(
            "POST", parsed.path.rstrip("/") + "/embeddings", body, headers
        )
        response = connection.getresponse()
        if response.status != 200:
            status = response.status
            if status in {401, 403}:
                reason = (
                    "embedding_access_denied: check the saved API key and model access."
                )
            elif status == 404:
                reason = (
                    "embedding_not_found: check the endpoint path and installed model."
                )
            elif status == 429:
                reason = "embedding_rate_limited: wait before retrying; check service limits."
            elif 300 <= status < 400:
                reason = "embedding_redirect_refused: configure the final allowed endpoint directly."
            else:
                reason = (
                    "embedding_http_error: the service rejected the request or failed."
                )
            raise EmbeddingError(f"{reason} HTTP {status}.")
        data = response.read(MAX_RESPONSE + 1)
        if len(data) > MAX_RESPONSE:
            raise EmbeddingError("invalid_response: response is too large.")
        payload = json.loads(data)
    except TimeoutError as exc:
        raise EmbeddingError(
            "embedding_timeout: the embedding service did not respond in time."
        ) from exc
    except OSError as exc:
        raise EmbeddingError(
            "embedding_unavailable: cannot connect securely to the embedding service."
        ) from exc
    except (ValueError, http.client.HTTPException) as exc:
        raise EmbeddingError(
            "invalid_response: the embedding service did not return valid JSON."
        ) from exc
    finally:
        connection.close()
        if raw is not None:
            raw.close()
    if not isinstance(payload, dict) or payload.get("model") != model:
        raise EmbeddingError("invalid_response: model does not match.")
    rows = payload.get("data")
    if not isinstance(rows, list) or len(rows) != len(texts):
        raise EmbeddingError("invalid_response: wrong vector count.")
    if any(
        not isinstance(row, dict) or type(row.get("index")) is not int for row in rows
    ):
        raise EmbeddingError("invalid_response: vector indexes are required.")
    if sorted(row["index"] for row in rows) != list(range(len(texts))):
        raise EmbeddingError("invalid_response: duplicate or missing vector index.")
    vectors = [
        _check_vector(row.get("embedding"))
        for row in sorted(rows, key=lambda row: row["index"])
    ]
    if len({len(v) for v in vectors}) != 1 or (
        expected_size and len(vectors[0]) != expected_size
    ):
        raise EmbeddingError("invalid_vector: vector size does not match.")
    return vectors
