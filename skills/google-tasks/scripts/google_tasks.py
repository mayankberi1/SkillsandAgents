#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
# ]
# ///
"""Read Google task lists and tasks through the shared Google sign-in."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path
from typing import Any

from google.auth.exceptions import GoogleAuthError
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "google-auth-provider" / "scripts"))

from google_credentials import AuthError, TASKS_READ_WRITE, credentials_for_use  # noqa: E402


class TasksError(Exception):
    """A read error that can be reported without exposing Google's raw response."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _call(operation: Callable[[], Any]) -> Any:
    try:
        return operation()
    except HttpError as error:
        code, message = {
            400: ("invalid_input", "Google Tasks rejected the request. Check the list ID."),
            401: ("reauthorization_required", "Use google-auth-provider to prepare the saved sign-in."),
            403: ("permission_denied", "Check Google Tasks permissions and API access."),
            404: ("not_found", "The requested task list was not found."),
            429: ("rate_limited", "Google Tasks rate limit reached. Retry later."),
        }.get(error.resp.status, ("api_unavailable", "Google Tasks is unavailable. Retry later."))
        raise TasksError(code, message) from error
    except GoogleAuthError as error:
        raise TasksError("reauthorization_required", "Use google-auth-provider to prepare the saved sign-in.") from error
    except OSError as error:
        raise TasksError("api_unavailable", "Could not connect to Google Tasks. Retry later.") from error


def _read_pages(read_page: Callable[[str | None], dict[str, Any]]) -> list[dict[str, Any]]:
    records: dict[str, dict[str, Any]] = {}
    seen_tokens: set[str] = set()
    page_token = None
    while True:
        page = _call(lambda: read_page(page_token))
        try:
            for item in page.get("items", []):
                records.setdefault(item["id"], item)
            page_token = page.get("nextPageToken")
        except (AttributeError, KeyError, TypeError) as error:
            raise TasksError("invalid_response", "Google Tasks returned invalid list data.") from error
        if not page_token:
            return list(records.values())
        if not isinstance(page_token, str) or page_token in seen_tokens:
            raise TasksError("invalid_response", "Google Tasks returned an invalid or repeated page token.")
        seen_tokens.add(page_token)


def list_task_lists(service: Any) -> list[dict[str, str]]:
    """List every task list by ID and title."""
    resource = service.tasklists()
    items = _read_pages(lambda token: resource.list(pageToken=token).execute())
    return [{"id": item["id"], "title": item.get("title", "")} for item in items]


def _task_summary(item: dict[str, Any], *, include_notes: bool) -> dict[str, Any]:
    task = {key: item[key] for key in ("id", "title", "status") if key in item}
    try:
        if item.get("due"):
            task["due"] = date.fromisoformat(item["due"][:10]).isoformat()
    except (TypeError, ValueError) as error:
        raise TasksError("invalid_response", "Google Tasks returned an invalid due date.") from error
    if include_notes and "notes" in item:
        task["notes"] = item["notes"]
    return task


def list_tasks(
    service: Any,
    list_ids: Sequence[str],
    *,
    include_completed: bool = False,
    include_notes: bool = False,
) -> dict[str, Any]:
    """Read selected lists and report failures separately from successful lists."""
    resource = service.tasks()
    task_lists = []
    errors = []
    for list_id in dict.fromkeys(list_ids):
        try:
            items = _read_pages(
                lambda token: resource.list(
                    tasklist=list_id,
                    pageToken=token,
                    showCompleted=include_completed,
                    showHidden=include_completed,
                ).execute()
            )
            tasks = [_task_summary(item, include_notes=include_notes) for item in items]
        except TasksError as error:
            errors.append({"list_id": list_id, "error": error.code, "message": str(error)})
        else:
            task_lists.append({"list_id": list_id, "tasks": tasks})
    status = "ok"
    if errors:
        status = "partial" if task_lists else "error"
    return {"status": status, "task_lists": task_lists, "errors": errors}


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read Google task lists and tasks.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("lists", help="Find task lists.")
    tasks_parser = commands.add_parser("tasks", help="Read tasks from selected or all lists.")
    selection = tasks_parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--list-id", action="append")
    selection.add_argument("--all-lists", action="store_true")
    tasks_parser.add_argument("--include-completed", action="store_true")
    tasks_parser.add_argument("--include-notes", action="store_true")
    args = parser.parse_args(arguments)

    try:
        credentials = credentials_for_use({TASKS_READ_WRITE})
        service = _call(lambda: build("tasks", "v1", credentials=credentials, cache_discovery=False))
        if args.command == "lists":
            result = {"status": "ok", "task_lists": list_task_lists(service)}
        else:
            list_ids = [item["id"] for item in list_task_lists(service)] if args.all_lists else args.list_id
            result = list_tasks(
                service,
                list_ids,
                include_completed=args.include_completed,
                include_notes=args.include_notes,
            )
    except (AuthError, TasksError) as error:
        result = {"status": "error", "error": error.code, "message": str(error)}
    print(json.dumps(result))
    return int(result["status"] == "error")


if __name__ == "__main__":
    raise SystemExit(main())
