#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12.6"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
# ]
# ///
"""Search, read, manage, and compose Gmail messages and attachments."""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections.abc import Callable, Sequence
from email.headerregistry import Address
from email.message import EmailMessage, Message
from email.utils import getaddresses, make_msgid, parseaddr
from pathlib import Path
from typing import Any

from google.auth.exceptions import GoogleAuthError
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "google-auth-provider" / "scripts"))

import google_credentials as auth  # noqa: E402

GMAIL_READ = auth.GMAIL_READ
GMAIL_MODIFY = auth.GMAIL_MODIFY
INVALID_FILENAME_CHARS = set('<>:"|?*')
WINDOWS_RESERVED_NAMES = {"CON", "PRN", "AUX", "NUL"} | {
    f"{prefix}{number}" for prefix in ("COM", "LPT") for number in range(1, 10)
}
_LABEL_COLORS = {
    "red": {"textColor": "#000000", "backgroundColor": "#f6c5be"},
    "orange": {"textColor": "#000000", "backgroundColor": "#ffe6c7"},
    "yellow": {"textColor": "#000000", "backgroundColor": "#fef1d1"},
    "green": {"textColor": "#000000", "backgroundColor": "#b9e4d0"},
    "teal": {"textColor": "#000000", "backgroundColor": "#c6f3de"},
    "blue": {"textColor": "#000000", "backgroundColor": "#c9daf8"},
    "purple": {"textColor": "#000000", "backgroundColor": "#e4d7f5"},
    "pink": {"textColor": "#000000", "backgroundColor": "#fcdee8"},
    "gray": {"textColor": "#000000", "backgroundColor": "#e7e7e7"},
    "grey": {"textColor": "#000000", "backgroundColor": "#e7e7e7"},
}
_MESSAGE_LIST_VISIBILITY = {"show", "hide"}
_LABEL_LIST_VISIBILITY = {"labelShow", "labelShowIfUnread", "labelHide"}


class GmailError(Exception):
    """A safe Gmail failure with a stable category."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _call(operation: Callable[[], Any]) -> Any:
    try:
        return operation()
    except HttpError as error:
        status = error.resp.status
        try:
            details = json.loads(error.content)
            error_details = details.get("error", {})
            reasons = {
                item.get("reason")
                for item in error_details.get("errors", []) + error_details.get("details", [])
            }
        except (ValueError, TypeError, AttributeError):
            reasons = set()
        if status == 403 and reasons & {"insufficientPermissions", "ACCESS_TOKEN_SCOPE_INSUFFICIENT"}:
            raise GmailError(
                "insufficient_scope",
                "Use google-auth-provider to authorize the required Gmail permission.",
            ) from error
        if status == 403 and reasons & {"rateLimitExceeded", "userRateLimitExceeded"}:
            status = 429
        code, message = {
            400: ("invalid_input", "Gmail rejected the request. Check the query or ID."),
            401: ("reauthorization_required", "Use google-auth-provider to refresh the saved sign-in."),
            403: ("permission_denied", "Gmail denied access. Check account permissions and API access."),
            404: ("not_found", "The requested Gmail message or attachment was not found."),
            429: ("rate_limited", "Gmail rate limit reached. Retry later."),
        }.get(status, ("api_unavailable", "Gmail is unavailable. Retry later."))
        raise GmailError(code, message) from error
    except GoogleAuthError as error:
        raise GmailError(
            "reauthorization_required", "Use google-auth-provider to refresh the saved sign-in."
        ) from error
    except OSError as error:
        raise GmailError("api_unavailable", "Could not connect to Gmail. Retry later.") from error


def _service(*, modify: bool = False) -> Any:
    required_scopes = {GMAIL_MODIFY} if modify else {GMAIL_READ}
    try:
        credentials = auth.credentials_for_use(required_scopes)
    except auth.AuthError as error:
        raise GmailError(error.code, str(error)) from error
    return _call(lambda: build("gmail", "v1", credentials=credentials, cache_discovery=False))


def _summary(message: dict[str, Any]) -> dict[str, Any]:
    headers = {
        header["name"].lower(): header.get("value", "")
        for header in message.get("payload", {}).get("headers", [])
    }
    return {
        "id": message["id"],
        "thread_id": message.get("threadId"),
        "subject": headers.get("subject", ""),
        "from": headers.get("from", ""),
        "to": headers.get("to", ""),
        "date": headers.get("date", ""),
        "snippet": message.get("snippet", ""),
        "label_ids": message.get("labelIds", []),
    }


def search(query: str) -> list[str]:
    """Return all matching message IDs, up to 500, with no partial result."""
    if not isinstance(query, str) or not query.strip():
        raise GmailError("invalid_input", "Supply a nonempty Gmail query.")
    messages = _service().users().messages()
    results: list[str] = []
    page_token = None
    seen_tokens: set[str] = set()
    pages = 0
    while len(results) < 500:
        if pages >= 500:
            raise GmailError("api_unavailable", "Gmail pagination exceeded the request budget. Retry later.")
        pages += 1
        page = _call(
            lambda: messages.list(userId="me", q=query, maxResults=min(500, 500 - len(results)), pageToken=page_token).execute()
        )
        for item in page.get("messages", [])[: 500 - len(results)]:
            results.append(item["id"])
        next_token = page.get("nextPageToken")
        if not next_token:
            break
        if len(results) >= 500:
            raise GmailError("too_many_matches", "More than 500 messages match. Narrow the Gmail query.")
        if next_token in seen_tokens:
            raise GmailError("api_unavailable", "Gmail returned a repeated page token. Retry later.")
        seen_tokens.add(next_token)
        page_token = next_token
    return results


def _body_parts(part: dict[str, Any]) -> list[dict[str, str]]:
    headers = Message()
    for header in part.get("headers", []):
        if header["name"].lower() in ("content-type", "content-disposition"):
            headers[header["name"]] = header.get("value", "")
    # Exclude whole attachment subtrees even when Gmail supplies no filename.
    if (
        part.get("filename")
        or part.get("body", {}).get("attachmentId")
        or headers.get_content_disposition() == "attachment"
    ):
        return []
    result = []
    mime_type = part.get("mimeType", "")
    data = part.get("body", {}).get("data")
    if mime_type in ("text/plain", "text/html") and data:
        try:
            decoded = base64.b64decode(data + "=" * (-len(data) % 4), altchars=b"-_", validate=True)
        except (ValueError, binascii.Error) as error:
            raise GmailError("api_unavailable", "Gmail returned invalid message content.") from error
        charset = headers.get_content_charset() or "utf-8"
        try:
            text = decoded.decode(charset, errors="replace")
        except LookupError:
            text = decoded.decode("utf-8", errors="replace")
        result.append({"mime_type": mime_type, "text": text})
    for child in part.get("parts", []):
        result.extend(_body_parts(child))
    return result


def _validate_message_ids(message_ids: Sequence[str]) -> list[str]:
    if isinstance(message_ids, (str, bytes)) or not isinstance(message_ids, Sequence) or not message_ids:
        raise GmailError("invalid_input", "Supply one or more nonempty message IDs.")
    if any(not isinstance(identifier, str) or not identifier.strip() or any(ch.isspace() for ch in identifier) for identifier in message_ids):
        raise GmailError("invalid_input", "Message IDs must be nonempty and contain no whitespace.")
    return list(dict.fromkeys(message_ids))


def _error_code(error: Exception) -> str:
    def raise_error() -> None:
        raise error

    try:
        _call(raise_error)
    except GmailError as safe_error:
        return safe_error.code
    return "api_unavailable"


def _batch_get(
    message_ids: Sequence[str], format: str
) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    """Fetch IDs through Gmail HTTP batches; return safe per-ID errors."""
    ids = _validate_message_ids(message_ids)
    found: dict[str, dict[str, Any]] = {}
    errors: dict[str, str] = {}
    service = _service()
    messages = service.users().messages()
    for start in range(0, len(ids), 50):
        group = ids[start : start + 50]
        responses: dict[str, dict[str, Any]] = {}
        failures: dict[str, Exception] = {}
        def callback(request_id: str, response: Any, exception: Exception | None) -> None:
            if exception is not None:
                failures[request_id] = exception
            elif isinstance(response, dict):
                responses[request_id] = response
            else:
                failures[request_id] = RuntimeError("Invalid Gmail batch response")
        batch = service.new_batch_http_request(callback=callback)
        for message_id in group:
            request = messages.get(userId="me", id=message_id, format=format)
            batch.add(request, request_id=message_id)
        try:
            _call(batch.execute)
        except GmailError as error:
            for message_id in group:
                errors[message_id] = error.code
            continue
        for message_id, error in failures.items():
            errors[message_id] = _error_code(error)
        found.update(responses)
    return found, errors


def get_messages(message_ids: Sequence[str]) -> dict[str, Any]:
    """Fetch message details for an ID array without marking them read."""
    ids = _validate_message_ids(message_ids)
    found, errors = _batch_get(ids, "full")
    results = []
    for message_id in ids:
        message = found.get(message_id)
        if message is None:
            continue
        result = _summary(message)
        result["body_parts"] = _body_parts(message.get("payload", {}))
        results.append(result)
    return {"count": len(results), "messages": results, "errors": [
        {"id": message_id, "error": errors[message_id]} for message_id in ids if message_id in errors
    ]}


def list_labels() -> list[dict[str, Any]]:
    """List API-provided label identity and optional counts/visibility."""
    labels = _service().users().labels()
    response = _call(lambda: labels.list(userId="me").execute())
    fields = (
        "id",
        "name",
        "type",
        "messageListVisibility",
        "labelListVisibility",
        "messagesTotal",
        "messagesUnread",
        "threadsTotal",
        "threadsUnread",
    )
    return [{field: label[field] for field in fields if field in label} for label in response.get("labels", [])]


def _validate_label_ids(label_ids: Sequence[str]) -> list[str]:
    if isinstance(label_ids, (str, bytes)) or not isinstance(label_ids, Sequence) or not label_ids:
        raise GmailError("invalid_input", "Supply one or more label IDs.")
    if any(
        not isinstance(identifier, str)
        or not identifier.strip()
        or any(character.isspace() for character in identifier)
        for identifier in label_ids
    ):
        raise GmailError("invalid_input", "Label IDs must be nonempty and contain no whitespace.")
    identifiers = list(label_ids)
    if len(set(identifiers)) != len(identifiers):
        raise GmailError("invalid_input", "Do not repeat a label ID.")
    return identifiers


def _prepare_label_items(action: str, items: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(action, str) or action not in {"create", "update", "delete"}:
        raise GmailError("invalid_input", "Choose create, update, or delete.")
    if isinstance(items, (str, bytes)) or not isinstance(items, Sequence) or not items:
        raise GmailError("invalid_input", "Supply a nonempty array of label objects.")

    prepared = []
    seen_ids = set()
    for item in items:
        if not isinstance(item, dict):
            raise GmailError("invalid_input", "Each label item must be an object.")
        allowed = (
            {"name", "color", "messageListVisibility", "labelListVisibility"}
            if action == "create"
            else {"id", "name", "color", "messageListVisibility", "labelListVisibility"}
        )
        if set(item) - allowed:
            raise GmailError("invalid_input", "A label item has an unsupported field.")

        if action == "create":
            name = item.get("name")
            if not isinstance(name, str) or not name.strip():
                raise GmailError("invalid_input", "Each new label needs a nonempty name.")
            body: dict[str, Any] = {"name": name}
        else:
            identifier = item.get("id")
            if (
                not isinstance(identifier, str)
                or not identifier.strip()
                or any(character.isspace() for character in identifier)
            ):
                raise GmailError("invalid_input", "Each label item needs a valid label ID.")
            if identifier in seen_ids:
                raise GmailError("invalid_input", "Do not repeat a label ID.")
            seen_ids.add(identifier)
            if action == "delete":
                if set(item) != {"id"}:
                    raise GmailError("invalid_input", "Delete items can contain only a label ID.")
                prepared.append({"id": identifier})
                continue
            if not set(item) - {"id"}:
                raise GmailError("invalid_input", "An update needs at least one field to change.")
            body = {}

        for field, allowed_values in (
            ("messageListVisibility", _MESSAGE_LIST_VISIBILITY),
            ("labelListVisibility", _LABEL_LIST_VISIBILITY),
        ):
            if field in item:
                value = item[field]
                if not isinstance(value, str) or value not in allowed_values:
                    raise GmailError("invalid_input", f"Unsupported value for {field}.")
                body[field] = value
        if "color" in item:
            color = item["color"]
            if not isinstance(color, str) or color.strip().lower() not in _LABEL_COLORS:
                raise GmailError("invalid_input", "Choose a supported Gmail label color name.")
            body["color"] = dict(_LABEL_COLORS[color.strip().lower()])
        if "name" in item and action == "update":
            name = item["name"]
            if not isinstance(name, str) or not name.strip():
                raise GmailError("invalid_input", "A label name must not be empty.")
            body["name"] = name
        prepared.append({"id": identifier, "body": body} if action == "update" else {"body": body})
    return prepared


def _run_label_batch(
    service: Any, requests: Sequence[tuple[str, Any]]
) -> tuple[dict[str, Any], dict[str, dict[str, str]]]:
    """Run independent label calls and keep each call's result."""
    responses: dict[str, Any] = {}
    errors: dict[str, dict[str, str]] = {}
    for start in range(0, len(requests), 50):
        group = requests[start : start + 50]
        if len(group) == 1:
            request_id, request = group[0]
            try:
                responses[request_id] = _call(request.execute)
            except Exception as error:
                code = _error_code(error)
                errors[request_id] = {
                    "status": "unknown" if code == "api_unavailable" else "failed",
                    "error": code,
                }
            continue

        failures: dict[str, Exception] = {}

        def callback(request_id: str, response: Any, exception: Exception | None) -> None:
            if exception is not None:
                failures[request_id] = exception
            else:
                responses[request_id] = response

        batch = service.new_batch_http_request(callback=callback)
        for request_id, request in group:
            batch.add(request, request_id=request_id)
        try:
            _call(batch.execute)
        except Exception as error:
            code = _error_code(error)
            for request_id, _ in group:
                errors[request_id] = {"status": "unknown", "error": code}
            continue
        for request_id, error in failures.items():
            code = _error_code(error)
            errors[request_id] = {
                "status": "unknown" if code == "api_unavailable" else "failed",
                "error": code,
            }
        for request_id, _ in group:
            if request_id not in responses and request_id not in errors:
                errors[request_id] = {"status": "unknown", "error": "api_unavailable"}
    return responses, errors


def get_labels(label_ids: Sequence[str]) -> dict[str, Any]:
    """Get full label details for an array of unique label IDs."""
    identifiers = _validate_label_ids(label_ids)
    service = _service()
    labels = service.users().labels()
    requests = [
        (str(index), labels.get(userId="me", id=identifier))
        for index, identifier in enumerate(identifiers)
    ]
    responses, errors = _run_label_batch(service, requests)
    results = []
    for index, identifier in enumerate(identifiers):
        request_id = str(index)
        response = responses.get(request_id)
        if request_id in responses and isinstance(response, dict) and response.get("id") == identifier:
            results.append({"id": identifier, "status": "success", "label": response})
        elif request_id in errors:
            results.append({"id": identifier, **errors[request_id]})
        else:
            results.append({"id": identifier, "status": "unknown", "error": "api_unavailable"})
    succeeded = sum(result["status"] == "success" for result in results)
    failed = sum(result["status"] == "failed" for result in results)
    unknown = sum(result["status"] == "unknown" for result in results)
    return {
        "requested_count": len(results),
        "succeeded_count": succeeded,
        "failed_count": failed,
        "unknown_count": unknown,
        "results": results,
    }


def manage_label_definitions(
    action: str, items: Sequence[dict[str, Any]], *, confirm_delete: bool = False
) -> dict[str, Any]:
    """Create, update, or delete custom labels from an array of label objects."""
    prepared = _prepare_label_items(action, items)
    if action == "delete" and confirm_delete is not True:
        raise GmailError("invalid_input", "Label deletion requires --confirm-delete.")

    service = _service(modify=True)
    labels = service.users().labels()
    if action in {"update", "delete"}:
        response = _call(lambda: labels.list(userId="me").execute())
        available = response.get("labels") if isinstance(response, dict) else None
        if not isinstance(available, list):
            raise GmailError("api_unavailable", "Gmail returned an invalid label list.")
        current = {
            label["id"]: label
            for label in available
            if isinstance(label, dict) and isinstance(label.get("id"), str)
        }
        for item in prepared:
            label = current.get(item["id"])
            if label is None:
                raise GmailError("not_found", "A selected Gmail label was not found.")
            if label.get("type") != "user":
                raise GmailError("invalid_input", "System labels cannot be changed or deleted.")

    requests = []
    for index, item in enumerate(prepared):
        request_id = str(index)
        if action == "create":
            request = labels.create(userId="me", body=item["body"])
        elif action == "update":
            request = labels.patch(userId="me", id=item["id"], body=item["body"])
        else:
            request = labels.delete(userId="me", id=item["id"])
        requests.append((request_id, request))

    responses, errors = _run_label_batch(service, requests)
    results = []
    for index, item in enumerate(prepared):
        request_id = str(index)
        identity = {"name": item["body"]["name"]} if action == "create" else {"id": item["id"]}
        response = responses.get(request_id)
        has_confirmed_response = action == "delete" or (
            isinstance(response, dict)
            and isinstance(response.get("id"), str)
            and (action == "create" or response["id"] == item["id"])
        )
        if request_id in responses and has_confirmed_response:
            result = {**identity, "status": "success"}
            if action == "create":
                result["id"] = response["id"]
            elif action == "update" and "name" in item["body"]:
                result["name"] = item["body"]["name"]
        else:
            result = {
                **identity,
                **errors.get(request_id, {"status": "unknown", "error": "api_unavailable"}),
            }
        results.append(result)

    succeeded = sum(result["status"] == "success" for result in results)
    failed = sum(result["status"] == "failed" for result in results)
    unknown = sum(result["status"] == "unknown" for result in results)
    return {
        "action": action,
        "requested_count": len(results),
        "succeeded_count": succeeded,
        "failed_count": failed,
        "unknown_count": unknown,
        "results": results,
    }


def _batch_modify(
    message_ids: Sequence[str], add_label_ids: Sequence[str] = (), remove_label_ids: Sequence[str] = ()
) -> dict[str, Any]:
    ids = _validate_message_ids(message_ids)
    messages = _service(modify=True).users().messages()
    results: dict[str, str] = {}
    result_errors: dict[str, str] = {}
    for start in range(0, len(ids), 1000):
        group = ids[start : start + 1000]
        body = {}
        if add_label_ids:
            body["addLabelIds"] = list(add_label_ids)
        if remove_label_ids:
            body["removeLabelIds"] = list(remove_label_ids)
        try:
            _call(lambda: messages.batchModify(userId="me", body={**body, "ids": group}).execute())
            results.update(dict.fromkeys(group, "success"))
        except GmailError as write_error:
            try:
                found, errors = _batch_get(group, "metadata")
            except GmailError:
                found, errors = {}, dict.fromkeys(group, "api_unavailable")
            for message_id in group:
                if message_id in errors or message_id not in found:
                    results[message_id] = "unknown"
                    result_errors[message_id] = errors.get(message_id, write_error.code)
                    continue
                labels = set(found[message_id].get("labelIds", []))
                applied = set(add_label_ids).issubset(labels) and not (set(remove_label_ids) & labels)
                results[message_id] = "success" if applied else "not_applied"
                if not applied:
                    result_errors[message_id] = write_error.code
    return {
        "requested_count": len(ids),
        "succeeded_count": sum(status == "success" for status in results.values()),
        "failed_count": sum(status != "success" for status in results.values()),
        "results": [
            {"id": message_id, "status": results[message_id], **(
                {"error": result_errors[message_id]} if message_id in result_errors else {}
            )}
            for message_id in ids
        ],
    }


def change_labels(message_ids: Sequence[str], label_id: str, action: str) -> dict[str, Any]:
    """Apply or remove one label for a message ID array."""
    ids = _validate_message_ids(message_ids)
    if action not in ("apply", "remove") or not isinstance(label_id, str) or not label_id.strip() or any(ch.isspace() for ch in label_id):
        raise GmailError("invalid_input", "Supply a label ID and choose apply or remove.")
    if label_id in {"TRASH", "SPAM", "SENT", "DRAFT"} or (label_id == "INBOX" and action == "remove"):
        raise GmailError("invalid_input", "That system-label change is outside this skill's label-management scope.")
    result = _batch_modify(ids, [label_id] if action == "apply" else (), [label_id] if action == "remove" else ())
    return {"action": action, "label_id": label_id, **result}


def archive_messages(message_ids: Sequence[str]) -> dict[str, Any]:
    """Archive a message ID array by removing INBOX."""
    return {"action": "archive", **_batch_modify(message_ids, remove_label_ids=["INBOX"])}


def set_star(message_ids: Sequence[str], starred: bool) -> dict[str, Any]:
    """Star or unstar a message ID array."""
    if not isinstance(starred, bool):
        raise GmailError("invalid_input", "Choose whether messages are starred.")
    return {"action": "star" if starred else "unstar", **_batch_modify(
        message_ids, add_label_ids=["STARRED"] if starred else (), remove_label_ids=[] if starred else ["STARRED"]
    )}


def prepare_message(request: Any) -> dict[str, Any]:
    """Validate one email request and return the exact message for preview."""
    if not isinstance(request, dict):
        raise GmailError("invalid_input", "Supply one JSON object for the email.")
    kind = request.get("kind")
    if kind not in {"new", "reply", "reply_all", "forward"}:
        raise GmailError("invalid_input", "Choose new, reply, reply_all, or forward.")

    recipient_fields = {}
    for field_key, field in (("to", "To"), ("cc", "Cc"), ("bcc", "Bcc")):
        value = request.get(field_key, [])
        if value is None:
            recipient_fields[field_key] = []
            continue
        if not isinstance(value, list):
            raise GmailError("invalid_input", f"The {field} field must be an array of email addresses.")
        result = []
        seen = set()
        for item in value:
            if not isinstance(item, str) or not item or item != item.strip():
                raise GmailError("invalid_input", f"The {field} field contains an invalid email address.")
            try:
                name, parsed = parseaddr(item, strict=True)
                Address(addr_spec=parsed)
            except (TypeError, ValueError):
                name, parsed = "", ""
            if name or parsed != item or parsed.count("@") != 1 or any(ch.isspace() for ch in parsed):
                raise GmailError("invalid_input", f"The {field} field contains an invalid email address.")
            recipient_key = parsed.casefold()
            if recipient_key not in seen:
                result.append(parsed)
                seen.add(recipient_key)
        recipient_fields[field_key] = result
    to, cc, bcc = recipient_fields["to"], recipient_fields["cc"], recipient_fields["bcc"]
    body = request.get("body")
    subject = request.get("subject", "")
    if not isinstance(body, str) or not isinstance(subject, str):
        raise GmailError("invalid_input", "Supply plain-text body and subject fields.")
    if "\r" in subject or "\n" in subject:
        raise GmailError("invalid_input", "The subject must not contain line breaks.")
    if kind == "new" and not to and not cc and not bcc:
        raise GmailError("invalid_input", "Supply at least one email recipient.")

    service = _service(modify=True)
    profile = _call(lambda: service.users().getProfile(userId="me").execute())
    if not isinstance(profile, dict):
        raise GmailError("api_unavailable", "Gmail did not return a usable account profile.")
    own_address = profile.get("emailAddress", "")
    try:
        Address(addr_spec=own_address)
    except (TypeError, ValueError) as error:
        raise GmailError("api_unavailable", "Gmail did not return a usable account address.") from error
    if not isinstance(own_address, str) or not own_address or "@" not in own_address:
        raise GmailError("api_unavailable", "Gmail did not return a usable account address.")

    source_summary = None
    thread_id = None
    in_reply_to = None
    references = None
    source_text = ""
    if kind != "new":
        source_id = request.get("source_message_id")
        source_ids = _validate_message_ids([source_id] if isinstance(source_id, str) else [])
        source = _call(
            lambda: service.users().messages().get(
                userId="me", id=source_ids[0], format="full"
            ).execute()
        )
        headers = {
            item.get("name", "").lower(): item.get("value", "")
            for item in source.get("payload", {}).get("headers", [])
            if isinstance(item, dict)
        }
        thread_id = source.get("threadId")
        if not isinstance(thread_id, str) or not thread_id:
            raise GmailError("not_found", "The selected message has no usable thread information.")
        try:
            source_from = [
                email
                for _, email in getaddresses([headers.get("from", "")], strict=True)
                if email
            ]
        except ValueError as error:
            raise GmailError("not_found", "The selected message has no usable sender address.") from error
        if not source_from:
            raise GmailError("not_found", "The selected message has no usable sender address.")
        try:
            sender_name, sender_address = parseaddr(source_from[0], strict=True)
            Address(addr_spec=sender_address)
        except (TypeError, ValueError) as error:
            raise GmailError("not_found", "The selected message has no usable sender address.") from error
        if sender_name or sender_address != source_from[0] or sender_address.count("@") != 1:
            raise GmailError("not_found", "The selected message has no usable sender address.")
        source_from = [sender_address]
        source_text = "\n\n".join(
            part["text"]
            for part in _body_parts(source.get("payload", {}))
            if part["mime_type"] == "text/plain"
        )
        source_subject = headers.get("subject", "")
        if "\r" in source_subject or "\n" in source_subject:
            raise GmailError("not_found", "The selected message has an invalid subject.")
        source_summary = {
            "message_id": source_id,
            "from": headers.get("from", ""),
            "to": headers.get("to", ""),
            "cc": headers.get("cc", ""),
            "date": headers.get("date", ""),
            "subject": source_subject,
            "thread_id": thread_id,
        }
        if kind in {"reply", "reply_all"}:
            if not to:
                to = [source_from[0]]
            if kind == "reply_all" and not cc:
                own_key = own_address.casefold()
                to_keys = {address.casefold() for address in to}
                cc = []
                try:
                    visible_recipients = getaddresses(
                        [headers.get("to", ""), headers.get("cc", "")], strict=True
                    )
                except ValueError as error:
                    raise GmailError("not_found", "The selected message has invalid recipient headers.") from error
                for _, address in visible_recipients:
                    key = address.casefold()
                    try:
                        parsed_name, parsed_address = parseaddr(address, strict=True)
                        Address(addr_spec=parsed_address)
                    except (TypeError, ValueError):
                        continue
                    if (
                        not parsed_name
                        and parsed_address == address
                        and parsed_address.count("@") == 1
                        and key != own_key
                        and key not in to_keys
                        and key not in {item.casefold() for item in cc}
                    ):
                        cc.append(parsed_address)
            reply_subject = source_subject if source_subject.lower().startswith("re:") else f"Re: {source_subject}"
            if subject and subject != reply_subject:
                raise GmailError("invalid_input", "A reply subject must match the source message thread.")
            subject = reply_subject
            in_reply_to = headers.get("message-id")
            if not re.fullmatch(r"<[^<>\s@]+@[^<>\s@]+>", in_reply_to or ""):
                raise GmailError("not_found", "The selected message has no usable reply header.")
            prior_references = re.findall(r"<[^<>\s@]+@[^<>\s@]+>", headers.get("references", ""))
            references = " ".join([*prior_references, in_reply_to])
            if source_text:
                quote = "\n".join(f"> {line}" for line in source_text.splitlines())
                body = f"{body}{'\n\n' if body else ''}----- Original message -----\n{quote}"
        else:
            if not subject:
                subject = source_subject if source_subject.lower().startswith("fwd:") else f"Fwd: {source_subject}"
            if source_text:
                forwarded = [
                    "----- Forwarded message -----",
                    f"From: {headers.get('from', '')}",
                    f"Date: {headers.get('date', '')}",
                    f"Subject: {source_subject}",
                ]
                if headers.get("to"):
                    forwarded.append(f"To: {headers['to']}")
                if headers.get("cc"):
                    forwarded.append(f"Cc: {headers['cc']}")
                body = f"{body}{'\n\n' if body else ''}{'\n'.join(forwarded)}\n\n{source_text}"

    if not to and not cc and not bcc:
        raise GmailError("invalid_input", "Supply at least one email recipient.")
    return {
        "status": "prepared",
        "kind": kind,
        "from": own_address,
        "to": to,
        "cc": cc,
        "bcc": bcc,
        "subject": subject,
        "body": body,
        "source": source_summary,
        "source_has_plain_text": bool(source_text) if kind != "new" else None,
        "thread_id": thread_id if kind in {"reply", "reply_all"} else None,
        "in_reply_to": in_reply_to,
        "references": references,
        "rfc_message_id": make_msgid(),
    }


def _build_raw_message(prepared: Any) -> tuple[dict[str, str], str]:
    """Build Gmail's raw message body and return it with its RFC Message-ID."""
    if not isinstance(prepared, dict) or prepared.get("status") != "prepared":
        raise GmailError("invalid_input", "Prepare the email before saving or sending it.")
    if prepared.get("kind") not in {"new", "reply", "reply_all", "forward"}:
        raise GmailError("invalid_input", "The prepared email type is invalid.")
    if (
        not isinstance(prepared.get("from"), str)
        or not isinstance(prepared.get("subject"), str)
        or not isinstance(prepared.get("body"), str)
    ):
        raise GmailError("invalid_input", "The prepared email is incomplete.")
    if "\r" in prepared["subject"] or "\n" in prepared["subject"]:
        raise GmailError("invalid_input", "The subject must not contain line breaks.")
    try:
        from_name, from_address = parseaddr(prepared["from"], strict=True)
        Address(addr_spec=from_address)
    except (TypeError, ValueError) as error:
        raise GmailError("invalid_input", "The prepared email has an invalid sender.") from error
    if from_name or from_address != prepared["from"] or from_address.count("@") != 1:
        raise GmailError("invalid_input", "The prepared email has an invalid sender.")
    message_id = prepared.get("rfc_message_id")
    if not isinstance(message_id, str) or not re.fullmatch(r"<[^<>\s@]+@[^<>\s@]+>", message_id):
        raise GmailError("invalid_input", "The prepared email has no valid message ID.")
    recipients_found = False
    try:
        message = EmailMessage()
        message["From"] = prepared["from"]
        for header, key in (("To", "to"), ("Cc", "cc"), ("Bcc", "bcc")):
            recipients = prepared.get(key, [])
            if not isinstance(recipients, list):
                raise GmailError("invalid_input", "The prepared email has an invalid recipient list.")
            clean_recipients = []
            for item in recipients:
                if not isinstance(item, str):
                    raise GmailError("invalid_input", "The prepared email has an invalid recipient list.")
                name, address = parseaddr(item, strict=True)
                Address(addr_spec=address)
                if (
                    name
                    or address != item
                    or address.count("@") != 1
                    or any(ch.isspace() for ch in address)
                ):
                    raise GmailError("invalid_input", "The prepared email has an invalid recipient list.")
                clean_recipients.append(address)
            if clean_recipients:
                message[header] = ", ".join(clean_recipients)
                recipients_found = True
        if not recipients_found:
            raise GmailError("invalid_input", "Supply at least one email recipient.")
        message["Subject"] = prepared["subject"]
        message["Message-ID"] = message_id
        if prepared.get("in_reply_to"):
            in_reply_to = prepared["in_reply_to"]
            references = prepared.get("references")
            if not isinstance(in_reply_to, str) or not re.fullmatch(r"<[^<>\s@]+@[^<>\s@]+>", in_reply_to):
                raise GmailError("invalid_input", "The prepared reply header is invalid.")
            if not isinstance(references, str) or any(
                not re.fullmatch(r"<[^<>\s@]+@[^<>\s@]+>", item)
                for item in references.split()
            ):
                raise GmailError("invalid_input", "The prepared reply header is invalid.")
            message["In-Reply-To"] = in_reply_to
            message["References"] = references
        if prepared.get("kind") in {"reply", "reply_all"}:
            if (
                not isinstance(prepared.get("thread_id"), str)
                or not prepared["thread_id"]
                or not prepared.get("in_reply_to")
            ):
                raise GmailError("invalid_input", "The prepared reply has no valid thread information.")
        elif prepared.get("thread_id") is not None:
            raise GmailError("invalid_input", "Only a reply can use an existing Gmail thread.")
        message.set_content(prepared["body"])
        encoded = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    except GmailError:
        raise
    except (TypeError, ValueError) as error:
        raise GmailError("invalid_input", "The prepared email contains invalid message text.") from error
    result = {"raw": encoded}
    if prepared.get("thread_id"):
        result["threadId"] = prepared["thread_id"]
    return result, message_id


def create_draft(prepared: Any) -> dict[str, Any]:
    """Save one prepared email as a new Gmail draft."""
    message, message_id = _build_raw_message(prepared)
    service = _service(modify=True)
    draft = _call(
        lambda: service.users().drafts().create(
            userId="me", body={"message": message}
        ).execute()
    )
    return {"status": "draft_saved", "draft_id": draft.get("id"), "message_id": message_id}


def send_message(prepared: Any) -> dict[str, Any]:
    """Send one prepared email. Check Sent once after an unclear result; never retry."""
    message, rfc_message_id = _build_raw_message(prepared)
    service = _service(modify=True)
    messages = service.users().messages()
    try:
        sent = _call(lambda: messages.send(userId="me", body=message).execute())
    except GmailError as error:
        if error.code != "api_unavailable":
            raise
        query_id = rfc_message_id.strip("<>")
        try:
            matches = search(f"in:sent rfc822msgid:{query_id}")
        except GmailError:
            matches = []
        if len(matches) == 1:
            return {"status": "sent", "message_id": matches[0], "verified": True}
        raise GmailError(
            "send_unknown",
            "Gmail may have sent this email. Check Sent mail before you try again.",
        ) from error
    return {"status": "sent", "message_id": sent.get("id"), "verified": False}


def _part_headers(part: dict[str, Any]) -> Message:
    headers = Message()
    for header in part.get("headers", []):
        if header.get("name", "").lower() == "content-disposition":
            headers[header["name"]] = header.get("value", "")
    return headers


def _attachment_parts(part: dict[str, Any]):
    body = part.get("body", {})
    is_attachment = bool(part.get("filename")) or bool(body.get("attachmentId"))
    is_attachment = is_attachment or _part_headers(part).get_content_disposition() == "attachment"
    if is_attachment:
        yield part
    for child in part.get("parts", []):
        yield from _attachment_parts(child)


def _safe_message_id(message_id: str) -> str:
    safe_id = re.sub(r"[^A-Za-z0-9_-]+", "_", message_id).strip("_-.")
    return safe_id or "unknown"


def _safe_filename(filename: str | None, message_id: str, attachment_number: int) -> str:
    generated = f"attachment-{_safe_message_id(message_id)}-{attachment_number}"
    if not filename:
        return generated

    name = filename.replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join(
        "_" if character in INVALID_FILENAME_CHARS or unicodedata.category(character) == "Cc" else character
        for character in name
    ).strip().rstrip(". ")
    if name in ("", ".", ".."):
        return generated
    if name.split(".", 1)[0].upper() in WINDOWS_RESERVED_NAMES:
        name = f"_{name}"
    return name


def _attachment_entries(message_id: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    entries = []
    for number, part in enumerate(_attachment_parts(payload), start=1):
        part_id = part.get("partId")
        if not isinstance(part_id, str) or not part_id:
            raise GmailError("api_unavailable", "Gmail returned an attachment without a part ID.")
        body = part.get("body", {})
        data = body.get("data")
        size = body.get("size")
        if not isinstance(size, int) or size < 0:
            size = None
            if isinstance(data, str):
                try:
                    size = len(base64.b64decode(data + "=" * (-len(data) % 4), altchars=b"-_", validate=True))
                except (ValueError, binascii.Error) as error:
                    raise GmailError("api_unavailable", "Gmail returned invalid attachment data.") from error
        original_name = part.get("filename") or None
        entries.append(
            {
                "message_id": message_id,
                "part_id": part_id,
                "attachment_number": number,
                "filename": original_name,
                "save_name": _safe_filename(original_name, message_id, number),
                "mime_type": part.get("mimeType") or "application/octet-stream",
                "size": size,
            }
        )
    return entries


def list_attachments(message_ids: Sequence[str]) -> list[dict[str, Any]]:
    """List attachment metadata for one or more Gmail messages."""
    if not message_ids or any(not isinstance(message_id, str) or not message_id.strip() for message_id in message_ids):
        raise GmailError("invalid_input", "Supply one or more nonempty message IDs.")
    service = _service()
    messages = service.users().messages()
    results = []
    for message_id in dict.fromkeys(message_ids):
        message = _call(lambda: messages.get(userId="me", id=message_id, format="full").execute())
        results.extend(_attachment_entries(message_id, message.get("payload", {})))
    return results


def _find_attachment(payload: dict[str, Any], part_id: str) -> tuple[dict[str, Any], int]:
    for number, part in enumerate(_attachment_parts(payload), start=1):
        if part.get("partId") == part_id:
            return part, number
    raise GmailError("not_found", "The selected attachment is no longer available. List attachments again.")


def _output_folder(output_directory: str) -> Path:
    path = Path(output_directory)
    if not path.is_absolute():
        raise GmailError("invalid_input", "The output folder must be an absolute path.")
    try:
        folder = path.resolve(strict=True)
        if not folder.is_dir():
            raise GmailError("invalid_input", "The output path must be an existing folder.")
    except OSError as error:
        raise GmailError("storage_unavailable", f"Cannot access output folder: {path}.") from error
    return folder


def _attachment_data(service: Any, message_id: str, part: dict[str, Any]) -> bytes:
    body = part.get("body", {})
    attachment_id = body.get("attachmentId")
    if attachment_id:
        messages = service.users().messages()
        response = _call(
            lambda: messages.attachments()
            .get(userId="me", messageId=message_id, id=attachment_id)
            .execute()
        )
        data = response.get("data")
    else:
        data = body.get("data")
    if not isinstance(data, str):
        raise GmailError("api_unavailable", "Gmail returned no attachment data.")
    try:
        return base64.b64decode(data + "=" * (-len(data) % 4), altchars=b"-_", validate=True)
    except (ValueError, binascii.Error) as error:
        raise GmailError("api_unavailable", "Gmail returned invalid attachment data.") from error


def _write_attachment(folder: Path, filename: str, data: bytes, replace: bool) -> Path:
    target = folder / filename
    if target.parent != folder:
        raise GmailError("unsafe_path", "The attachment name points outside the output folder.")
    if target.is_symlink():
        raise GmailError("unsafe_path", "The target is a symbolic link. Choose a different output name.")
    if target.exists() and not replace:
        raise GmailError("file_exists", f"The target file already exists: {target}")

    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=folder, prefix=".gmail-attachment-", suffix=".tmp", delete=False
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            os.chmod(temporary_path, 0o600)
            temporary_file.write(data)
            temporary_file.flush()
            os.fsync(temporary_file.fileno())
        if replace:
            os.replace(temporary_path, target)
        else:
            os.link(temporary_path, target)
        return target
    except FileExistsError as error:
        raise GmailError("file_exists", f"The target file already exists: {target}") from error
    except OSError as error:
        raise GmailError("storage_unavailable", f"Could not save the attachment to {target}.") from error
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass


def save_attachment(
    message_id: str,
    part_id: str,
    output_directory: str,
    *,
    replace: bool = False,
) -> dict[str, Any]:
    """Save one selected Gmail attachment in the chosen folder."""
    if not message_id.strip() or not part_id.strip():
        raise GmailError("invalid_input", "Supply one nonempty message ID and part ID.")
    folder = _output_folder(output_directory)
    service = _service()
    messages = service.users().messages()
    message = _call(lambda: messages.get(userId="me", id=message_id, format="full").execute())
    part, number = _find_attachment(message.get("payload", {}), part_id)
    filename = _safe_filename(part.get("filename") or None, message_id, number)
    target = folder / filename
    if target.is_symlink():
        raise GmailError("unsafe_path", "The target is a symbolic link. Choose a different output name.")
    if target.exists() and not replace:
        raise GmailError("file_exists", f"The target file already exists: {target}")
    data = _attachment_data(service, message_id, part)
    path = _write_attachment(folder, filename, data, replace)
    return {
        "status": "saved",
        "message_id": message_id,
        "part_id": part_id,
        "path": str(path),
        "size": len(data),
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search, read, manage, and compose Gmail messages."
    )
    commands = parser.add_subparsers(dest="service", required=True)
    gmail_parser = commands.add_parser(
        "gmail", help="Search, read, manage, and compose Gmail messages"
    )
    gmail_commands = gmail_parser.add_subparsers(dest="gmail_command", required=True)
    search_parser = gmail_commands.add_parser("search", help="Search using Gmail query syntax")
    search_parser.add_argument("--query", required=True)
    get_parser = gmail_commands.add_parser("get", help="Read messages by ID")
    get_parser.add_argument("--message-id", action="append", required=True)
    labels_parser = gmail_commands.add_parser("labels", help="Inspect and manage labels")
    labels_commands = labels_parser.add_subparsers(dest="labels_command", required=True)
    labels_commands.add_parser("list", help="List labels")
    label_get_parser = labels_commands.add_parser("get", help="Get full label details by ID")
    label_get_parser.add_argument("--label-id", action="append", required=True)
    for action in ("create", "update"):
        labels_commands.add_parser(action, help=f"{action.capitalize()} custom labels from a JSON array")
    label_delete_parser = labels_commands.add_parser("delete", help="Delete confirmed custom labels")
    label_delete_parser.add_argument("--label-id", action="append", required=True)
    label_delete_parser.add_argument("--confirm-delete", action="store_true")
    for action in ("apply", "remove"):
        label_parser = labels_commands.add_parser(
            action, help=f"{action.capitalize()} one label on confirmed messages"
        )
        label_parser.add_argument("--message-id", action="append", required=True)
        label_parser.add_argument("--label-id", required=True)

    archive_parser = gmail_commands.add_parser("archive", help="Archive confirmed messages")
    archive_parser.add_argument("--message-id", action="append", required=True)
    flag_parser = gmail_commands.add_parser("flag", help="Star or unstar confirmed messages")
    flag_commands = flag_parser.add_subparsers(dest="flag_command", required=True)
    for action in ("star", "unstar"):
        flag_action = flag_commands.add_parser(action)
        flag_action.add_argument("--message-id", action="append", required=True)

    attachments_parser = gmail_commands.add_parser("attachments", help="List or save message attachments")
    attachments_commands = attachments_parser.add_subparsers(dest="attachments_command", required=True)
    list_parser = attachments_commands.add_parser("list", help="List attachments for one or more messages")
    list_parser.add_argument("--message-id", action="append", required=True)
    save_parser = attachments_commands.add_parser("save", help="Save one selected attachment")
    save_parser.add_argument("--message-id", required=True)
    save_parser.add_argument("--part-id", required=True)
    save_parser.add_argument("--output-directory", required=True)
    save_parser.add_argument("--replace", action="store_true")
    compose_parser = gmail_commands.add_parser("compose", help="Prepare, save, or send one email")
    compose_commands = compose_parser.add_subparsers(dest="compose_command", required=True)
    for action in ("prepare", "draft", "send"):
        compose_commands.add_parser(action, help=f"{action.capitalize()} one email from JSON on standard input")
    return parser


def main(arguments: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    parsed = parser.parse_args(arguments)
    try:
        if parsed.gmail_command == "search":
            result = search(parsed.query)
        elif parsed.gmail_command == "get":
            result = get_messages(parsed.message_id)
        elif parsed.gmail_command == "labels" and parsed.labels_command == "list":
            result = list_labels()
        elif parsed.gmail_command == "labels" and parsed.labels_command == "get":
            result = get_labels(parsed.label_id)
        elif parsed.gmail_command == "labels" and parsed.labels_command in {"create", "update"}:
            try:
                request = json.load(sys.stdin)
            except (json.JSONDecodeError, UnicodeDecodeError):
                raise GmailError("invalid_input", "Supply one valid JSON array on standard input.")
            result = manage_label_definitions(parsed.labels_command, request)
        elif parsed.gmail_command == "labels" and parsed.labels_command == "delete":
            result = manage_label_definitions(
                "delete",
                [{"id": identifier} for identifier in parsed.label_id],
                confirm_delete=parsed.confirm_delete,
            )
        elif parsed.gmail_command == "labels":
            result = change_labels(parsed.message_id, parsed.label_id, parsed.labels_command)
        elif parsed.gmail_command == "archive":
            result = archive_messages(parsed.message_id)
        elif parsed.gmail_command == "flag":
            result = set_star(parsed.message_id, parsed.flag_command == "star")
        elif parsed.gmail_command == "attachments" and parsed.attachments_command == "list":
            result = list_attachments(parsed.message_id)
        elif parsed.gmail_command == "attachments":
            result = save_attachment(
                parsed.message_id,
                parsed.part_id,
                parsed.output_directory,
                replace=parsed.replace,
            )
        elif parsed.gmail_command == "compose":
            try:
                request = json.load(sys.stdin)
            except (json.JSONDecodeError, UnicodeDecodeError):
                raise GmailError("invalid_input", "Supply one valid JSON object on standard input.")
            if parsed.compose_command == "prepare":
                result = prepare_message(request)
            elif parsed.compose_command == "draft":
                result = create_draft(request)
            else:
                result = send_message(request)
        print(json.dumps(result, sort_keys=True))
        return 0
    except GmailError as error:
        print(json.dumps({"error": error.code, "message": str(error)}, sort_keys=True), file=sys.stderr)
        return 1
    except Exception:
        print(
            json.dumps({"error": "internal_error", "message": "The operation failed unexpectedly."}),
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
