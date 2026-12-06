# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
#     "pytest==9.0.2",
# ]
# ///
"""Exercise the Google Tasks command without a live account or keyring."""

import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from shutil import copytree
from unittest.mock import Mock, call

import pytest
from googleapiclient.errors import HttpError
from httplib2 import Response

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import google_tasks  # noqa: E402
import google_credentials  # noqa: E402


def response(data):
    return Mock(execute=Mock(return_value=data))


def http_error(status):
    return HttpError(Response({"status": str(status)}), b'{"error":{"message":"private data"}}')


def test_list_task_lists_reads_all_pages_and_keeps_distinct_ids():
    service = Mock()
    first = {"id": "one", "title": "Home"}
    second = {"id": "two", "title": "Home"}
    read = service.tasklists.return_value.list
    read.side_effect = [
        response({"items": [first], "nextPageToken": "next"}),
        response({"items": [first, second]}),
    ]

    assert google_tasks.list_task_lists(service) == [first, second]
    assert read.call_args_list == [call(pageToken=None), call(pageToken="next")]
    service.tasks.assert_not_called()


def test_tasks_use_open_defaults_and_date_only_on_every_page():
    service = Mock()
    item = {"id": "one", "title": "Pay bill", "status": "needsAction", "due": "2026-12-07T00:00:00Z", "notes": "private"}
    second = {"id": "two", "title": "Call"}
    read = service.tasks.return_value.list
    read.side_effect = [response({"items": [item], "nextPageToken": "next"}), response({"items": [item, second]})]

    result = google_tasks.list_tasks(service, ["home", "home"])

    assert result == {
        "status": "ok",
        "task_lists": [{"list_id": "home", "tasks": [
            {"id": "one", "title": "Pay bill", "status": "needsAction", "due": "2026-12-07"}, second,
        ]}],
        "errors": [],
    }
    assert read.call_args_list == [
        call(tasklist="home", pageToken=None, showCompleted=False, showHidden=False),
        call(tasklist="home", pageToken="next", showCompleted=False, showHidden=False),
    ]


def test_all_lists_command_keeps_notes_and_completed_tasks_when_requested(monkeypatch, capsys):
    service = Mock()
    service.tasklists.return_value.list.return_value = response({"items": [{"id": "home"}, {"id": "work"}]})
    completed = {"id": "one", "status": "completed", "notes": "Done on Monday"}
    read = service.tasks.return_value.list
    read.side_effect = [response({"items": [completed]}), response({})]
    monkeypatch.setattr(google_tasks, "credentials_for_use", lambda required: object())
    monkeypatch.setattr(google_tasks, "build", lambda *args, **kwargs: service)

    assert google_tasks.main(["tasks", "--all-lists", "--include-completed", "--include-notes"]) == 0

    output = json.loads(capsys.readouterr().out)
    assert output["task_lists"] == [{"list_id": "home", "tasks": [completed]}, {"list_id": "work", "tasks": []}]
    assert read.call_args_list == [
        call(tasklist="home", pageToken=None, showCompleted=True, showHidden=True),
        call(tasklist="work", pageToken=None, showCompleted=True, showHidden=True),
    ]


def test_failed_page_is_reported_and_other_lists_continue():
    service = Mock()
    read = service.tasks.return_value.list
    read.side_effect = [response({"items": [{"id": "one"}], "nextPageToken": "next"}), http_error(404), response({})]

    result = google_tasks.list_tasks(service, ["missing", "empty"])

    assert result["status"] == "partial"
    assert result["task_lists"] == [{"list_id": "empty", "tasks": []}]
    assert result["errors"][0]["error"] == "not_found"
    assert result["errors"][0]["list_id"] == "missing"
    assert "private data" not in json.dumps(result)


def test_repeated_page_token_is_reported_as_a_failed_read():
    service = Mock()
    read = service.tasks.return_value.list
    read.return_value = response({"nextPageToken": "same"})

    result = google_tasks.list_tasks(service, ["home"])

    assert result["status"] == "error"
    assert result["errors"][0]["error"] == "invalid_response"
    assert read.call_count == 2


def test_credential_reader_returns_a_token_only_credential(monkeypatch):
    backend = Mock(spec=["get_password", "set_password"])
    backend.get_password.return_value = json.dumps({
        "token": "sample-token",
        "refresh_token": "sample-refresh-token",
        "expiry": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "scopes": [google_credentials.TASKS_READ_WRITE],
    })
    monkeypatch.setattr(google_credentials.keyring, "get_keyring", lambda: backend)
    monkeypatch.setattr(google_credentials, "NATIVE_BACKEND_MODULES", (type(backend).__module__,))

    result = google_credentials.credentials_for_use({google_credentials.TASKS_READ_WRITE})

    backend.get_password.assert_called_once_with("google-workspace-gmail", "default")
    assert result.valid
    assert result.refresh_token is None
    assert result.scopes == [google_credentials.TASKS_READ_WRITE]
    backend.set_password.assert_not_called()


def test_cli_reports_missing_scope_without_contacting_google(monkeypatch, capsys):
    backend = Mock(spec=["get_password"])
    backend.get_password.return_value = json.dumps({
        "token": "sample-token",
        "expiry": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
    })
    monkeypatch.setattr(google_credentials.keyring, "get_keyring", lambda: backend)
    monkeypatch.setattr(google_credentials, "NATIVE_BACKEND_MODULES", (type(backend).__module__,))
    build = Mock()
    monkeypatch.setattr(google_tasks, "build", build)

    assert google_tasks.main(["lists"]) == 1
    output = capsys.readouterr().out
    assert json.loads(output)["error"] == "insufficient_scope"
    assert "sample-token" not in output
    build.assert_not_called()


def test_installed_gmail_and_tasks_find_the_same_provider(tmp_path):
    skills = Path(__file__).resolve().parents[2]
    for skill in ("gmail", "google-tasks", "google-auth-provider"):
        copytree(skills / skill / "scripts", tmp_path / skill / "scripts")

    for skill, script in (("gmail", "gmail.py"), ("google-tasks", "google_tasks.py")):
        result = subprocess.run(
            [sys.executable, str(tmp_path / skill / "scripts" / script), "--help"],
            cwd=tmp_path,
            text=True,
            capture_output=True,
        )
        assert result.returncode == 0, result.stderr
        assert "usage:" in result.stdout
