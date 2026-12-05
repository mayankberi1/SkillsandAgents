# /// script
# requires-python = ">=3.12.6"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
#     "pytest==9.0.2",
# ]
# ///
"""Offline Gmail API and CLI behavior checks."""
from __future__ import annotations

import base64
from email import policy
from email.parser import BytesParser
from io import StringIO
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from googleapiclient.errors import HttpError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import auth  # noqa: E402
import gmail  # noqa: E402


class FakeResource:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []

    def list(self, **kwargs):
        self.calls.append(("list", kwargs))
        return self

    def get(self, **kwargs):
        self.calls.append(("get", kwargs))
        return self

    def getProfile(self, **kwargs):
        self.calls.append(("getProfile", kwargs))
        return self

    def create(self, **kwargs):
        self.calls.append(("create", kwargs))
        return self

    def patch(self, **kwargs):
        self.calls.append(("patch", kwargs))
        return self

    def delete(self, **kwargs):
        self.calls.append(("delete", kwargs))
        return self

    def send(self, **kwargs):
        self.calls.append(("send", kwargs))
        return self

    def batchModify(self, **kwargs):
        self.calls.append(("batchModify", kwargs))
        return self

    def execute(self):
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


def service(monkeypatch, responses, *, reverse_batch=False):
    resource = FakeResource(responses)
    resource.batch_sizes = []
    users = SimpleNamespace(
        messages=lambda: resource,
        labels=lambda: resource,
        drafts=lambda: resource,
        getProfile=lambda **kwargs: resource.getProfile(**kwargs),
    )
    class FakeBatch:
        def __init__(self, callback):
            self.callback = callback
            self.requests = []
        def add(self, request, request_id):
            self.requests.append((request, request_id))
        def execute(self):
            resource.batch_sizes.append(len(self.requests))
            requests = reversed(self.requests) if reverse_batch else self.requests
            for request, request_id in requests:
                try:
                    self.callback(request_id, request.execute(), None)
                except Exception as error:
                    self.callback(request_id, None, error)
    api = SimpleNamespace(users=lambda: users, new_batch_http_request=lambda callback: FakeBatch(callback))
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: api)
    return resource


def message(identifier="abc"):
    return {"id": identifier, "threadId": "thread", "labelIds": ["UNREAD"],
            "payload": {"headers": [{"name": "sUbJeCt", "value": "Hello"}]}}


def profile():
    return {"emailAddress": "me@example.com"}


def compose_source():
    body = base64.urlsafe_b64encode(b"Original line\nSecond line").decode().rstrip("=")
    html = base64.urlsafe_b64encode(b"<b>Do not include HTML</b>").decode().rstrip("=")
    attachment = base64.urlsafe_b64encode(b"Do not include file text").decode().rstrip("=")
    return {
        "id": "source",
        "threadId": "thread-7",
        "payload": {
            "mimeType": "multipart/mixed",
            "headers": [
                {"name": "From", "value": "Alice <alice@example.com>"},
                {"name": "To", "value": "Me <me@example.com>, Bob <bob@example.com>"},
                {"name": "Cc", "value": "Bob <bob@example.com>, Carol <carol@example.com>"},
                {"name": "Bcc", "value": "hidden@example.com"},
                {"name": "Date", "value": "Sat, 29 Nov 2026 10:00:00 +0000"},
                {"name": "Subject", "value": "Project update"},
                {"name": "Message-ID", "value": "<source@example.com>"},
                {"name": "References", "value": "<prior@example.com>"},
            ],
            "parts": [
                {"mimeType": "text/plain", "body": {"data": body}},
                {"mimeType": "text/html", "body": {"data": html}},
                {
                    "mimeType": "text/plain", "filename": "private.txt",
                    "body": {"data": attachment},
                },
            ],
        },
    }


def prepare_new_message(monkeypatch):
    service(monkeypatch, [profile()])
    return gmail.prepare_message({
        "kind": "new",
        "to": ["person@example.com"],
        "cc": [],
        "bcc": ["hidden@example.com"],
        "subject": "Hello",
        "body": "A plain-text message.",
    })


def test_search_returns_only_ids_and_paginates(monkeypatch):
    resource = service(monkeypatch, [
        {"messages": [{"id": "a"}], "nextPageToken": "page2"},
        {"messages": [{"id": "b"}]},
    ])
    assert gmail.search("is:unread") == ["a", "b"]
    assert resource.calls == [
        ("list", {"userId": "me", "q": "is:unread", "maxResults": 500, "pageToken": None}),
        ("list", {"userId": "me", "q": "is:unread", "maxResults": 499, "pageToken": "page2"}),
    ]


def test_empty_search_and_labels(monkeypatch):
    service(monkeypatch, [{}, {}])
    assert gmail.search("in:inbox") == []
    assert gmail.list_labels() == []


@pytest.mark.parametrize("query", [" ", None])
def test_invalid_search_never_authenticates(monkeypatch, query):
    monkeypatch.setattr(gmail, "_service", lambda: pytest.fail("unexpected authentication"))
    with pytest.raises(gmail.GmailError, match="nonempty") as error:
        gmail.search(query)
    assert error.value.code == "invalid_input"


def test_nested_body_charset_html_and_attachment_exclusion(monkeypatch):
    def part(kind, data, **extra):
        return {"mimeType": kind, "body": {"data": base64.urlsafe_b64encode(data).decode().rstrip("=")}, **extra}
    payload = message()
    payload["payload"]["parts"] = [{"mimeType": "multipart/alternative", "parts": [
        part("text/plain", b"caf\xe9", headers=[{"name": "Content-Type", "value": "text/plain; charset=iso-8859-1"}]),
        part("text/html", b"<b>Hello</b>"),
        part("text/plain", b"private attachment", filename="note.txt"),
    ]}]
    resource = service(monkeypatch, [payload])
    result = gmail.get_messages(["abc"])
    result = result["messages"][0]
    assert result["body_parts"] == [{"mime_type": "text/plain", "text": "café"}, {"mime_type": "text/html", "text": "<b>Hello</b>"}]
    assert resource.calls == [("get", {"userId": "me", "id": "abc", "format": "full"})]


def test_message_without_body_and_invalid_body(monkeypatch):
    service(monkeypatch, [message(), {"id": "x", "payload": {"mimeType": "text/plain", "body": {"data": "!!"}}}])
    assert gmail.get_messages(["abc"])["messages"][0]["body_parts"] == []
    with pytest.raises(gmail.GmailError) as error:
        gmail._body_parts({"mimeType": "text/plain", "body": {"data": "!!"}})
    assert error.value.code == "api_unavailable"


def test_empty_message_id_rejected_before_auth(monkeypatch):
    monkeypatch.setattr(gmail, "_service", lambda: pytest.fail("unexpected authentication"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.get_messages([" "])
    assert error.value.code == "invalid_input"


def test_labels_preserve_provided_fields(monkeypatch):
    label = {"id": "INBOX", "name": "INBOX", "type": "system", "messagesUnread": 3, "labelListVisibility": "labelShow"}
    resource = service(monkeypatch, [{"labels": [label]}])
    assert gmail.list_labels() == [label]
    assert resource.calls == [("list", {"userId": "me"})]


@pytest.mark.parametrize("status,code", [(400,"invalid_input"), (401,"reauthorization_required"), (403,"permission_denied"), (404,"not_found"), (429,"rate_limited"), (503,"api_unavailable")])
def test_http_errors_are_safe(monkeypatch, status, code):
    response = SimpleNamespace(status=status, reason="private reason")
    service(monkeypatch, [HttpError(response, b'{"error":{"message":"private content"}}')])
    with pytest.raises(gmail.GmailError) as error:
        gmail.list_labels()
    assert error.value.code == code
    assert "private" not in str(error.value)


def test_transport_failure_safe(monkeypatch):
    service(monkeypatch, [OSError("private endpoint")])
    with pytest.raises(gmail.GmailError) as error:
        gmail.list_labels()
    assert error.value.code == "api_unavailable"
    assert "private" not in str(error.value)


def test_service_uses_existing_credentials_and_no_discovery_cache(monkeypatch):
    credentials = object()
    captured = {"scopes": None}
    def use_credentials(required_scopes):
        captured["scopes"] = required_scopes
        return credentials
    monkeypatch.setattr(auth, "credentials_for_use", use_credentials)
    def build(*args, **kwargs):
        captured.update(kwargs)
        assert args == ("gmail", "v1")
        return "service"
    monkeypatch.setattr(gmail, "build", build)
    assert gmail._service() == "service"
    assert captured == {
        "scopes": {gmail.GMAIL_READ},
        "credentials": credentials,
        "cache_discovery": False,
    }


def test_write_service_requires_existing_modify_scope(monkeypatch):
    credentials = object()
    captured = {}
    monkeypatch.setattr(auth, "credentials_for_use", lambda required: captured.update(scopes=required) or credentials)
    monkeypatch.setattr(gmail, "build", lambda *args, **kwargs: "service")
    assert gmail._service(modify=True) == "service"
    assert captured["scopes"] == {gmail.GMAIL_MODIFY}


@pytest.mark.parametrize("arguments,function,expected", [
    (["gmail","search","--query","in:inbox"], "search", ("in:inbox",)),
    (["gmail","get","--message-id","abc"], "get_messages", (["abc"],)),
    (["gmail","labels","list"], "list_labels", ()),
])
def test_cli_dispatch(monkeypatch, capsys, arguments, function, expected):
    def operation(*args):
        assert args == expected
        return []
    monkeypatch.setattr(gmail, function, operation)
    assert gmail.main(arguments) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_cli_unexpected_failure_does_not_leak(monkeypatch, capsys):
    def fail():
        raise RuntimeError("private response")
    monkeypatch.setattr(gmail, "list_labels", fail)
    assert gmail.main(["gmail", "labels", "list"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert json.loads(captured.err)["error"] == "internal_error"
    assert "private" not in captured.err


@pytest.mark.parametrize("action", ["send", "trash", "archive", "rename"])
def test_unsupported_label_mutations_rejected(action):
    with pytest.raises(SystemExit) as error:
        gmail.main(["gmail", "labels", action])
    assert error.value.code == 2


def test_quota_error_uses_rate_limited_category(monkeypatch):
    response = SimpleNamespace(status=403, reason="Forbidden")
    service(monkeypatch, [HttpError(response, b'{"error":{"errors":[{"reason":"userRateLimitExceeded"}]}}')])
    with pytest.raises(gmail.GmailError) as error:
        gmail.list_labels()
    assert error.value.code == "rate_limited"


def test_repeated_page_token_stops(monkeypatch):
    resource = service(monkeypatch, [{"nextPageToken": "a"}, {"nextPageToken": "b"}, {"nextPageToken": "a"}])
    with pytest.raises(gmail.GmailError) as error:
        gmail.search("x")
    assert error.value.code == "api_unavailable"
    assert len(resource.calls) == 3


def test_cli_safe_api_error(monkeypatch, capsys):
    def fail():
        raise gmail.GmailError("not_found", "The message was not found.")
    monkeypatch.setattr(gmail, "get_messages", lambda identifiers: fail())
    assert gmail.main(["gmail", "get", "--message-id", "abc"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert json.loads(captured.err)["error"] == "not_found"


def test_search_over_500_returns_no_partial_ids(monkeypatch):
    service(monkeypatch, [{"messages": [{"id": str(index)} for index in range(500)], "nextPageToken": "more"}])
    with pytest.raises(gmail.GmailError) as error:
        gmail.search("in:inbox")
    assert error.value.code == "too_many_matches"


def test_get_messages_preserves_input_order_and_batches(monkeypatch):
    resource = service(monkeypatch, [message("b"), message("a")])
    result = gmail.get_messages(["b", "a"])
    assert [item["id"] for item in result["messages"]] == ["b", "a"]
    assert result["errors"] == []
    assert [call[1]["id"] for call in resource.calls] == ["b", "a"]


def test_get_messages_reports_inner_batch_errors_and_continues(monkeypatch):
    missing = HttpError(SimpleNamespace(status=404, reason="private"), b'{"error":{"message":"private"}}')
    service(monkeypatch, [missing, message("present")])
    result = gmail.get_messages(["missing", "present"])
    assert [item["id"] for item in result["messages"]] == ["present"]
    assert result["errors"] == [{"id": "missing", "error": "not_found"}]


def test_bulk_label_change_uses_batch_modify(monkeypatch):
    resource = service(monkeypatch, [{}])
    result = gmail.change_labels(["a", "b"], "Label_1", "apply")
    assert result["succeeded_count"] == 2
    assert resource.calls == [("batchModify", {
        "userId": "me", "body": {"addLabelIds": ["Label_1"], "ids": ["a", "b"]}
    })]


def test_get_labels_batches_details_and_keeps_input_order(monkeypatch):
    resource = service(
        monkeypatch,
        [{"id": "Label_2", "name": "Two"}, {"id": "Label_1", "name": "One"}],
        reverse_batch=True,
    )

    result = gmail.get_labels(["Label_1", "Label_2"])

    assert [item["id"] for item in result["results"]] == ["Label_1", "Label_2"]
    assert [item["label"]["name"] for item in result["results"]] == ["One", "Two"]
    assert result["succeeded_count"] == 2
    assert [call[1]["id"] for call in resource.calls] == ["Label_1", "Label_2"]


def test_get_labels_rejects_duplicate_ids_before_auth(monkeypatch):
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: pytest.fail("unexpected auth"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.get_labels(["Label_1", "Label_1"])
    assert error.value.code == "invalid_input"


def test_get_one_label_uses_direct_call(monkeypatch):
    resource = service(monkeypatch, [{"id": "Label_1", "messagesTotal": 3}])

    result = gmail.get_labels(["Label_1"])

    assert resource.calls == [("get", {"userId": "me", "id": "Label_1"})]
    assert result["results"] == [{
        "id": "Label_1",
        "status": "success",
        "label": {"id": "Label_1", "messagesTotal": 3},
    }]


def test_create_label_group_uses_batch_and_color_names(monkeypatch):
    resource = service(monkeypatch, [{"id": "new-1"}, {"id": "new-2"}])

    result = gmail.manage_label_definitions(
        "create",
        [{"name": "Travel", "color": "BLUE"}, {"name": "Bills", "color": "grey"}],
    )

    calls = [call for call in resource.calls if call[0] == "create"]
    assert [call[1]["body"]["name"] for call in calls] == ["Travel", "Bills"]
    assert calls[0][1]["body"]["color"] == {
        "textColor": "#000000", "backgroundColor": "#c9daf8"
    }
    assert calls[1][1]["body"]["color"] == {
        "textColor": "#000000", "backgroundColor": "#e7e7e7"
    }
    assert [item["id"] for item in result["results"]] == ["new-1", "new-2"]
    assert result["succeeded_count"] == 2


@pytest.mark.parametrize("field,value", [
    ("messageListVisibility", "show"),
    ("messageListVisibility", "hide"),
    ("labelListVisibility", "labelShow"),
    ("labelListVisibility", "labelShowIfUnread"),
    ("labelListVisibility", "labelHide"),
])
def test_create_label_supports_visibility_values(monkeypatch, field, value):
    resource = service(monkeypatch, [{"id": "Label_1"}])

    result = gmail.manage_label_definitions("create", [{"name": "Travel", field: value}])

    assert resource.calls == [
        ("create", {"userId": "me", "body": {"name": "Travel", field: value}})
    ]
    assert result["succeeded_count"] == 1


def test_label_batch_uses_groups_of_at_most_fifty(monkeypatch):
    resource = service(monkeypatch, [{"id": f"new-{index}"} for index in range(51)])

    result = gmail.manage_label_definitions(
        "create", [{"name": f"Label {index}"} for index in range(51)]
    )

    assert resource.batch_sizes == [50]
    assert result["succeeded_count"] == 51


@pytest.mark.parametrize("response", [None, {}])
def test_create_with_invalid_success_response_is_unknown(monkeypatch, response):
    service(monkeypatch, [response])

    result = gmail.manage_label_definitions("create", [{"name": "Travel"}])

    assert result["results"] == [
        {"name": "Travel", "status": "unknown", "error": "api_unavailable"}
    ]
    assert result["unknown_count"] == 1


@pytest.mark.parametrize("item", [
    {"name": "Travel", "color": "#c9daf8"},
    {"name": "Travel", "color": "ultraviolet"},
    {"name": "Travel", "messageListVisibility": "maybe"},
    {"name": " "},
    {"name": "Travel", "unknown": True},
])
def test_invalid_label_create_rejected_before_auth(monkeypatch, item):
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: pytest.fail("unexpected auth"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.manage_label_definitions("create", [item])
    assert error.value.code == "invalid_input"


def test_update_label_uses_patch_with_only_requested_fields(monkeypatch):
    resource = service(monkeypatch, [
        {"labels": [{"id": "Label_1", "type": "user"}]},
        {"id": "Label_1", "name": "New name"},
    ])

    result = gmail.manage_label_definitions("update", [{"id": "Label_1", "color": "teal"}])

    assert resource.calls == [
        ("list", {"userId": "me"}),
        ("patch", {
            "userId": "me",
            "id": "Label_1",
            "body": {"color": {"textColor": "#000000", "backgroundColor": "#c6f3de"}},
        }),
    ]
    assert result["results"] == [{"id": "Label_1", "status": "success"}]


@pytest.mark.parametrize("current", [
    {"labels": [{"id": "INBOX", "type": "system"}]},
    {"labels": [{"id": "Label_other", "type": "user"}]},
])
def test_update_rejects_system_or_missing_label_before_writes(monkeypatch, current):
    resource = service(monkeypatch, [current])
    with pytest.raises(gmail.GmailError):
        gmail.manage_label_definitions("update", [{"id": "INBOX", "name": "New name"}])
    assert [call[0] for call in resource.calls] == ["list"]


def test_update_rejects_invalid_label_list_before_writes(monkeypatch):
    resource = service(monkeypatch, [{"labels": None}])
    with pytest.raises(gmail.GmailError) as error:
        gmail.manage_label_definitions("update", [{"id": "Label_1", "name": "New name"}])
    assert error.value.code == "api_unavailable"
    assert [call[0] for call in resource.calls] == ["list"]


def test_delete_requires_confirmation_before_auth(monkeypatch):
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: pytest.fail("unexpected auth"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.manage_label_definitions("delete", [{"id": "Label_1"}])
    assert error.value.code == "invalid_input"


def test_delete_label_group_requires_custom_ids_and_reports_each_result(monkeypatch):
    resource = service(monkeypatch, [
        {"labels": [
            {"id": "Label_1", "type": "user"},
            {"id": "Label_2", "type": "user"},
        ]},
        None,
        None,
    ])

    result = gmail.manage_label_definitions(
        "delete", [{"id": "Label_1"}, {"id": "Label_2"}], confirm_delete=True
    )

    assert [call[1]["id"] for call in resource.calls if call[0] == "delete"] == ["Label_1", "Label_2"]
    assert [item["status"] for item in result["results"]] == ["success", "success"]
    assert result["succeeded_count"] == 2


def test_label_batch_reports_partial_failure(monkeypatch):
    private_error = HttpError(SimpleNamespace(status=404, reason="private"), b'{"error":{"message":"private"}}')
    service(monkeypatch, [{"id": "new-1"}, private_error])

    result = gmail.manage_label_definitions("create", [{"name": "One"}, {"name": "Two"}])

    assert [item["status"] for item in result["results"]] == ["success", "failed"]
    assert result["results"][1]["error"] == "not_found"
    assert result["failed_count"] == 1


def test_label_batch_reports_unknown_when_transport_fails(monkeypatch):
    resource = FakeResource([{"id": "Label_1"}])

    class FailedBatch:
        def add(self, request, request_id):
            pass
        def execute(self):
            raise HttpError(SimpleNamespace(status=503, reason="private"), b'{"error":{"message":"private"}}')

    api = SimpleNamespace(
        users=lambda: SimpleNamespace(labels=lambda: resource),
        new_batch_http_request=lambda callback: FailedBatch(),
    )
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: api)

    result = gmail.get_labels(["Label_1", "Label_2"])

    assert [item["status"] for item in result["results"]] == ["unknown", "unknown"]
    assert result["unknown_count"] == 2


def test_bulk_modify_chunks_at_1000_ids(monkeypatch):
    resource = service(monkeypatch, [{}, {}])
    result = gmail.archive_messages([f"id-{index}" for index in range(1001)])
    calls = [call for call in resource.calls if call[0] == "batchModify"]
    assert [len(call[1]["body"]["ids"]) for call in calls] == [1000, 1]
    assert result["succeeded_count"] == 1001


@pytest.mark.parametrize("error_body", [
    {"error": {"errors": [{"reason": "insufficientPermissions"}]}},
    {"error": {"details": [{"reason": "ACCESS_TOKEN_SCOPE_INSUFFICIENT"}]}},
])
def test_insufficient_scope_has_distinct_safe_category(monkeypatch, error_body):
    response = SimpleNamespace(status=403, reason="Forbidden")
    service(monkeypatch, [HttpError(response, json.dumps(error_body).encode())])
    with pytest.raises(gmail.GmailError) as error:
        gmail.list_labels()
    assert error.value.code == "insufficient_scope"
    assert "google-auth-provider" in str(error.value)


def test_filename_free_attachment_subtrees_are_excluded(monkeypatch):
    text = {"mimeType": "text/plain", "body": {"data": "cHJpdmF0ZQ"}}
    attachment = {**text, "headers": [{"name": "content-disposition", "value": "attachment"}]}
    nested_attachment = {"mimeType": "multipart/mixed", "headers": [
        {"name": "Content-Disposition", "value": "ATTACHMENT; filename=note.txt"}], "parts": [text]}
    payload = message()
    payload["payload"]["parts"] = [attachment, nested_attachment]
    service(monkeypatch, [payload])
    assert gmail.get_messages(["abc"])["messages"][0]["body_parts"] == []


def test_search_page_budget_stops_without_partial_results(monkeypatch):
    resource = service(monkeypatch, [{"nextPageToken": str(i)} for i in range(501)])
    with pytest.raises(gmail.GmailError) as error:
        gmail.search("x")
    assert error.value.code == "api_unavailable"
    assert len(resource.calls) == 500


@pytest.mark.parametrize("action,field", [("apply", "addLabelIds"), ("remove", "removeLabelIds")])
def test_bulk_label_modification(monkeypatch, action, field):
    resource = service(monkeypatch, [{}])
    result = gmail.change_labels(["abc", "def"], "Label_1", action)
    assert resource.calls == [("batchModify", {"userId": "me", "body": {field: ["Label_1"], "ids": ["abc", "def"]}})]
    assert result["succeeded_count"] == 2


@pytest.mark.parametrize("message_ids,label_id,action", [
    ([], "Label_1", "apply"), (["abc"], " ", "remove"), (["a b"], "Label_1", "apply"),
    (["abc"], "Label_1", "trash"), (["abc"], "Label_1 Label_2", "apply"),
])
def test_invalid_mutation_rejected_before_auth(monkeypatch, message_ids, label_id, action):
    monkeypatch.setattr(gmail, "_service", lambda **k: pytest.fail("unexpected auth"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.change_labels(message_ids, label_id, action)
    assert error.value.code == "invalid_input"


def test_readonly_token_never_reaches_mutation_endpoint(monkeypatch):
    def credentials(required_scopes):
        assert required_scopes == {gmail.GMAIL_MODIFY}
        raise auth.AuthError("insufficient_scope", "Explicit consent required.")
    monkeypatch.setattr(auth, "credentials_for_use", credentials)
    monkeypatch.setattr(gmail, "build", lambda *a, **k: pytest.fail("unexpected API construction"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.change_labels(["abc"], "Label_1", "apply")
    assert error.value.code == "insufficient_scope"


@pytest.mark.parametrize("action", ["apply", "remove"])
def test_label_cli_exact_arguments(monkeypatch, capsys, action):
    def change(message_ids, label_id, actual_action):
        assert (message_ids, label_id, actual_action) == (["abc"], "Label_1", action)
        return {"requested_count": len(message_ids), "action": action}
    monkeypatch.setattr(gmail, "change_labels", change)
    assert gmail.main(["gmail", "labels", action, "--message-id", "abc", "--label-id", "Label_1"]) == 0
    assert json.loads(capsys.readouterr().out)["action"] == action


def test_label_get_cli_accepts_repeated_ids(monkeypatch, capsys):
    def get_labels(label_ids):
        assert label_ids == ["Label_1", "Label_2"]
        return {"requested_count": 2}

    monkeypatch.setattr(gmail, "get_labels", get_labels)
    assert gmail.main([
        "gmail", "labels", "get", "--label-id", "Label_1", "--label-id", "Label_2"
    ]) == 0
    assert json.loads(capsys.readouterr().out) == {"requested_count": 2}


def test_label_create_cli_reads_json_array(monkeypatch, capsys):
    items = [{"name": "Travel", "color": "blue"}]
    monkeypatch.setattr(sys, "stdin", StringIO(json.dumps(items)))

    def manage(action, request):
        assert (action, request) == ("create", items)
        return {"requested_count": 1}

    monkeypatch.setattr(gmail, "manage_label_definitions", manage)
    assert gmail.main(["gmail", "labels", "create"]) == 0
    assert json.loads(capsys.readouterr().out) == {"requested_count": 1}


def test_label_update_cli_reads_json_array(monkeypatch, capsys):
    items = [{"id": "Label_1", "name": "Travel"}]
    monkeypatch.setattr(sys, "stdin", StringIO(json.dumps(items)))

    def manage(action, request):
        assert (action, request) == ("update", items)
        return {"requested_count": 1}

    monkeypatch.setattr(gmail, "manage_label_definitions", manage)
    assert gmail.main(["gmail", "labels", "update"]) == 0
    assert json.loads(capsys.readouterr().out) == {"requested_count": 1}


def test_label_delete_cli_requires_and_passes_confirmation(monkeypatch, capsys):
    assert gmail.main(["gmail", "labels", "delete", "--label-id", "Label_1"]) == 1
    assert json.loads(capsys.readouterr().err)["error"] == "invalid_input"

    def manage(action, items, *, confirm_delete=False):
        assert action == "delete"
        assert items == [{"id": "Label_1"}]
        assert confirm_delete is True
        return {"requested_count": 1}

    monkeypatch.setattr(gmail, "manage_label_definitions", manage)
    assert gmail.main([
        "gmail", "labels", "delete", "--label-id", "Label_1", "--confirm-delete"
    ]) == 0
    assert json.loads(capsys.readouterr().out) == {"requested_count": 1}


@pytest.mark.parametrize("extra", [["--query", "in:inbox"], ["--yes"], ["--confirmed"]])
def test_no_query_or_confirmation_flag_mutation_bypass(extra):
    with pytest.raises(SystemExit):
        gmail.main(["gmail", "labels", "apply", "--message-id", "abc", "--label-id", "Label_1", *extra])


def test_mutation_http_error_is_safe_and_not_retried(monkeypatch):
    current = message("abc")
    current["labelIds"] = ["Label_1"]
    resource = service(monkeypatch, [HttpError(SimpleNamespace(status=404, reason="private"), b'{"error":{"message":"private"}}'), current])
    result = gmail.change_labels(["abc"], "Label_1", "remove")
    assert result["results"] == [{"id": "abc", "status": "not_applied", "error": "not_found"}]
    assert [call[0] for call in resource.calls] == ["batchModify", "get"]


def test_bulk_modify_reports_unknown_when_verification_fails(monkeypatch):
    write_error = HttpError(SimpleNamespace(status=503, reason="private"), b'{"error":{"message":"private"}}')
    read_error = HttpError(SimpleNamespace(status=404, reason="private"), b'{"error":{"message":"private"}}')
    service(monkeypatch, [write_error, read_error])
    result = gmail.archive_messages(["abc"])
    assert result["results"] == [{"id": "abc", "status": "unknown", "error": "not_found"}]


@pytest.mark.parametrize("label_id,action", [
    ("TRASH", "apply"), ("TRASH", "remove"), ("SPAM", "apply"), ("SPAM", "remove"),
    ("SENT", "apply"), ("SENT", "remove"), ("DRAFT", "apply"), ("DRAFT", "remove"),
    ("INBOX", "remove"),
])
def test_excluded_system_label_aliases_rejected_before_auth(monkeypatch, label_id, action):
    monkeypatch.setattr(gmail, "_service", lambda **k: pytest.fail("unexpected auth"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.change_labels(["abc"], label_id, action)
    assert error.value.code == "invalid_input"


def encoded(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def attachment_message(identifier: str, parts: list[dict]) -> dict:
    result = message(identifier)
    result["payload"]["parts"] = parts
    return result


def test_list_attachments_for_many_messages_and_make_safe_names(monkeypatch):
    first = attachment_message("message/one", [
        {"partId": "0", "filename": "../statement.pdf", "mimeType": "application/pdf",
         "body": {"attachmentId": "external", "size": 123}},
        {"partId": "1", "mimeType": "text/plain", "headers": [
            {"name": "Content-Disposition", "value": "attachment"}], "body": {"data": encoded(b"x"), "size": 1}},
    ])
    second = attachment_message("message-two", [
        {"partId": "2", "filename": "CON.txt", "mimeType": "text/plain", "body": {"data": encoded(b"")}},
    ])
    resource = service(monkeypatch, [first, second])

    result = gmail.list_attachments(["message/one", "message-two", "message/one"])

    assert [item["message_id"] for item in result] == ["message/one", "message/one", "message-two"]
    assert [item["part_id"] for item in result] == ["0", "1", "2"]
    assert result[0]["filename"] == "../statement.pdf"
    assert result[0]["save_name"] == "statement.pdf"
    assert result[1]["filename"] is None
    assert result[1]["save_name"] == "attachment-message_one-2"
    assert result[2]["save_name"] == "_CON.txt"
    assert [call[1]["id"] for call in resource.calls] == ["message/one", "message-two"]


def test_attachment_without_filename_gets_numbered_name():
    parts = [
        {"partId": "1", "headers": [{"name": "Content-Disposition", "value": "attachment"}], "body": {}},
        {"partId": "2", "body": {"attachmentId": "file-id"}},
    ]

    entries = gmail._attachment_entries("abc", {"parts": parts})

    assert [entry["save_name"] for entry in entries] == ["attachment-abc-1", "attachment-abc-2"]


def test_save_inline_attachment_bytes(monkeypatch, tmp_path):
    part = {"partId": "0", "filename": "report.txt", "mimeType": "text/plain",
            "body": {"data": encoded(b"hello"), "size": 5}}
    service(monkeypatch, [attachment_message("abc", [part])])

    result = gmail.save_attachment("abc", "0", str(tmp_path))

    assert Path(result["path"]).read_bytes() == b"hello"
    assert result["size"] == 5


def test_save_external_attachment_bytes(monkeypatch, tmp_path):
    part = {"partId": "0", "filename": "report.bin", "mimeType": "application/octet-stream",
            "body": {"attachmentId": "remote-id", "size": 4}}
    resource = FakeResource([attachment_message("abc", [part]), {"data": encoded(b"data")}])

    def get_attachment(**kwargs):
        resource.calls.append(("attachment_get", kwargs))
        return resource

    resource.attachments = lambda: SimpleNamespace(get=get_attachment)
    users = SimpleNamespace(messages=lambda: resource, labels=lambda: resource)
    monkeypatch.setattr(gmail, "_service", lambda: SimpleNamespace(users=lambda: users))

    result = gmail.save_attachment("abc", "0", str(tmp_path))

    assert Path(result["path"]).read_bytes() == b"data"
    assert resource.calls[-1] == (
        "attachment_get",
        {"userId": "me", "messageId": "abc", "id": "remote-id"},
    )


def test_existing_file_is_not_changed_without_replace(monkeypatch, tmp_path):
    part = {"partId": "0", "filename": "report.txt", "body": {"data": encoded(b"new")}}
    service(monkeypatch, [attachment_message("abc", [part])])
    target = tmp_path / "report.txt"
    target.write_bytes(b"old")

    with pytest.raises(gmail.GmailError) as error:
        gmail.save_attachment("abc", "0", str(tmp_path))

    assert error.value.code == "file_exists"
    assert str(target) in str(error.value)
    assert target.read_bytes() == b"old"


def test_replace_changes_only_after_explicit_flag(monkeypatch, tmp_path):
    part = {"partId": "0", "filename": "report.txt", "body": {"data": encoded(b"new")}}
    service(monkeypatch, [attachment_message("abc", [part])])
    target = tmp_path / "report.txt"
    target.write_bytes(b"old")

    result = gmail.save_attachment("abc", "0", str(tmp_path), replace=True)

    assert Path(result["path"]).read_bytes() == b"new"


@pytest.mark.parametrize("filename", ["../../outside.txt", r"..\\outside.txt", "", "CON", "bad:name.txt"])
def test_safe_filename_never_keeps_path_parts(filename):
    safe_name = gmail._safe_filename(filename, "message-id", 3)

    assert "/" not in safe_name
    assert "\\" not in safe_name
    assert safe_name not in (".", "..")


def test_invalid_output_directory_is_rejected_before_auth(monkeypatch, tmp_path):
    monkeypatch.setattr(gmail, "_service", lambda **k: pytest.fail("unexpected Gmail access"))

    with pytest.raises(gmail.GmailError) as error:
        gmail.save_attachment("abc", "0", str(tmp_path / "missing"))

    assert error.value.code == "storage_unavailable"


def test_attachment_write_failure_is_safe(monkeypatch, tmp_path):
    def fail(*args, **kwargs):
        raise PermissionError("private filesystem detail")

    monkeypatch.setattr(gmail.tempfile, "NamedTemporaryFile", fail)

    with pytest.raises(gmail.GmailError) as error:
        gmail._write_attachment(tmp_path, "report.txt", b"data", False)

    assert error.value.code == "storage_unavailable"
    assert "private filesystem detail" not in str(error.value)


def test_attachment_target_symlink_is_rejected(monkeypatch, tmp_path):
    folder = tmp_path / "output"
    folder.mkdir()
    outside = tmp_path / "outside.txt"
    outside.write_text("keep", encoding="utf-8")
    try:
        (folder / "report.txt").symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("This system does not allow symlinks in the test folder")
    part = {"partId": "0", "filename": "report.txt", "body": {"data": encoded(b"new")}}
    service(monkeypatch, [attachment_message("abc", [part])])

    with pytest.raises(gmail.GmailError) as error:
        gmail.save_attachment("abc", "0", str(folder), replace=True)

    assert error.value.code == "unsafe_path"
    assert outside.read_text(encoding="utf-8") == "keep"


def test_bad_attachment_base64_is_safe():
    with pytest.raises(gmail.GmailError) as error:
        gmail._attachment_data(None, "abc", {"body": {"data": "!!"}})

    assert error.value.code == "api_unavailable"


def test_list_cli_accepts_repeated_message_ids(monkeypatch, capsys):
    monkeypatch.setattr(gmail, "list_attachments", lambda ids: [{"message_id": item} for item in ids])

    assert gmail.main(["gmail", "attachments", "list", "--message-id", "one", "--message-id", "two"]) == 0
    assert json.loads(capsys.readouterr().out) == [{"message_id": "one"}, {"message_id": "two"}]


def test_save_cli_passes_replace_flag(monkeypatch, capsys, tmp_path):
    captured = {}

    def save(message_id, part_id, output_directory, *, replace=False):
        captured.update(message_id=message_id, part_id=part_id, output_directory=output_directory, replace=replace)
        return {"status": "saved"}

    monkeypatch.setattr(gmail, "save_attachment", save)
    args = ["gmail", "attachments", "save", "--message-id", "abc", "--part-id", "1",
            "--output-directory", str(tmp_path), "--replace"]

    assert gmail.main(args) == 0
    assert captured == {"message_id": "abc", "part_id": "1", "output_directory": str(tmp_path), "replace": True}
    assert json.loads(capsys.readouterr().out) == {"status": "saved"}


def test_prepare_new_message_returns_preview_and_from(monkeypatch):
    resource = service(monkeypatch, [profile()])
    prepared = gmail.prepare_message({
        "kind": "new", "to": ["person@example.com"], "cc": [], "bcc": [],
        "subject": "Hello", "body": "Plain text.",
    })
    assert prepared["status"] == "prepared"
    assert prepared["from"] == "me@example.com"
    assert prepared["to"] == ["person@example.com"]
    assert prepared["subject"] == "Hello"
    assert prepared["body"] == "Plain text."
    assert prepared["rfc_message_id"].startswith("<")
    assert resource.calls == [("getProfile", {"userId": "me"})]


def test_prepare_rejects_invalid_addresses_before_auth(monkeypatch):
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: pytest.fail("unexpected authentication"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.prepare_message({
            "kind": "new", "to": ["not an address"], "subject": "Hello", "body": "Text",
        })
    assert error.value.code == "invalid_input"


def test_prepare_requires_a_recipient_before_auth(monkeypatch):
    monkeypatch.setattr(gmail, "_service", lambda **kwargs: pytest.fail("unexpected authentication"))
    with pytest.raises(gmail.GmailError) as error:
        gmail.prepare_message({"kind": "new", "subject": "Hello", "body": "Text"})
    assert error.value.code == "invalid_input"


def test_reply_all_uses_visible_recipients_and_keeps_thread(monkeypatch):
    resource = service(monkeypatch, [profile(), compose_source()])
    prepared = gmail.prepare_message({
        "kind": "reply_all", "source_message_id": "source", "to": [], "cc": [],
        "bcc": [], "subject": "", "body": "Thanks.",
    })
    raw_body, rfc_message_id = gmail._build_raw_message(prepared)
    decoded = base64.urlsafe_b64decode(raw_body["raw"] + "=" * (-len(raw_body["raw"]) % 4))
    email = BytesParser(policy=policy.default).parsebytes(decoded)
    assert prepared["to"] == ["alice@example.com"]
    assert prepared["cc"] == ["bob@example.com", "carol@example.com"]
    assert prepared["subject"] == "Re: Project update"
    assert "----- Original message -----\n> Original line\n> Second line" in prepared["body"]
    assert prepared["source_has_plain_text"] is True
    assert "hidden@example.com" not in prepared["to"] + prepared["cc"] + prepared["bcc"]
    assert email["From"] == "me@example.com"
    assert email["To"] == "alice@example.com"
    assert email["Cc"] == "bob@example.com, carol@example.com"
    assert email["Bcc"] is None
    assert email["In-Reply-To"] == "<source@example.com>"
    assert email["References"] == "<prior@example.com> <source@example.com>"
    assert raw_body["threadId"] == "thread-7"
    assert email["Message-ID"] == rfc_message_id == prepared["rfc_message_id"]
    assert "Original line" in email.get_content()
    assert resource.calls == [
        ("getProfile", {"userId": "me"}),
        ("get", {"userId": "me", "id": "source", "format": "full"}),
    ]


def test_forward_starts_new_thread_and_includes_plain_text(monkeypatch):
    service(monkeypatch, [profile(), compose_source()])
    prepared = gmail.prepare_message({
        "kind": "forward", "source_message_id": "source", "to": ["person@example.com"],
        "subject": "", "body": "Please see this.",
    })
    raw_body, _ = gmail._build_raw_message(prepared)
    decoded = base64.urlsafe_b64decode(raw_body["raw"] + "=" * (-len(raw_body["raw"]) % 4))
    email = BytesParser(policy=policy.default).parsebytes(decoded)
    assert prepared["subject"] == "Fwd: Project update"
    assert "----- Forwarded message -----" in prepared["body"]
    assert "Original line\nSecond line" in prepared["body"]
    assert "hidden@example.com" not in prepared["body"]
    assert "Do not include HTML" not in prepared["body"]
    assert "Do not include file text" not in prepared["body"]
    assert "threadId" not in raw_body
    assert email.get_content_type() == "text/plain"


def test_reply_uses_sender_and_quotes_source_without_copying_hidden_recipients(monkeypatch):
    service(monkeypatch, [profile(), compose_source()])
    prepared = gmail.prepare_message({
        "kind": "reply", "source_message_id": "source", "subject": "", "body": "Reply text.",
    })
    assert prepared["to"] == ["alice@example.com"]
    assert prepared["cc"] == []
    assert prepared["bcc"] == []
    assert prepared["subject"] == "Re: Project update"
    assert "Original line" in prepared["body"]
    assert "Do not include HTML" not in prepared["body"]
    assert "Do not include file text" not in prepared["body"]


def test_reply_rejects_a_subject_outside_the_source_thread(monkeypatch):
    service(monkeypatch, [profile(), compose_source()])
    with pytest.raises(gmail.GmailError) as error:
        gmail.prepare_message({
            "kind": "reply", "source_message_id": "source", "to": [], "subject": "New topic", "body": "Text",
        })
    assert error.value.code == "invalid_input"


def test_reply_without_plain_text_does_not_convert_html(monkeypatch):
    source = compose_source()
    source["payload"]["parts"] = [
        {"mimeType": "text/html", "body": {"data": base64.urlsafe_b64encode(b"<b>HTML only</b>").decode().rstrip("=")}},
    ]
    service(monkeypatch, [profile(), source])
    prepared = gmail.prepare_message({
        "kind": "reply", "source_message_id": "source", "to": [], "subject": "", "body": "Text",
    })
    assert prepared["source_has_plain_text"] is False
    assert prepared["body"] == "Text"


def test_create_draft_calls_gmail_once_with_prepared_message(monkeypatch):
    prepared = prepare_new_message(monkeypatch)
    resource = service(monkeypatch, [{"id": "draft-1"}])
    result = gmail.create_draft(prepared)
    assert result == {
        "status": "draft_saved", "draft_id": "draft-1",
        "message_id": prepared["rfc_message_id"],
    }
    assert len([call for call in resource.calls if call[0] == "create"]) == 1
    body = resource.calls[0][1]["body"]["message"]
    decoded = base64.urlsafe_b64decode(body["raw"] + "=" * (-len(body["raw"]) % 4))
    email = BytesParser(policy=policy.default).parsebytes(decoded)
    assert email["Bcc"] == "hidden@example.com"
    assert email.get_content() == "A plain-text message.\n"


def test_send_calls_gmail_once_after_preparation(monkeypatch):
    prepared = prepare_new_message(monkeypatch)
    resource = service(monkeypatch, [{"id": "sent-1"}])
    assert gmail.send_message(prepared) == {
        "status": "sent", "message_id": "sent-1", "verified": False,
    }
    assert len([call for call in resource.calls if call[0] == "send"]) == 1


def test_uncertain_send_checks_sent_once_and_never_retries(monkeypatch):
    prepared = prepare_new_message(monkeypatch)
    resource = service(monkeypatch, [OSError("private transport detail")])
    captured = {}

    def sent_search(query):
        captured["query"] = query
        return []

    monkeypatch.setattr(gmail, "search", sent_search)
    with pytest.raises(gmail.GmailError) as error:
        gmail.send_message(prepared)
    assert error.value.code == "send_unknown"
    assert "private" not in str(error.value)
    assert captured["query"] == f"in:sent rfc822msgid:{prepared['rfc_message_id'].strip('<>')}"
    assert len([call for call in resource.calls if call[0] == "send"]) == 1


def test_uncertain_send_reports_verified_sent(monkeypatch):
    prepared = prepare_new_message(monkeypatch)
    service(monkeypatch, [OSError("private transport detail")])
    monkeypatch.setattr(gmail, "search", lambda query: ["sent-verified"])
    assert gmail.send_message(prepared) == {
        "status": "sent", "message_id": "sent-verified", "verified": True,
    }


@pytest.mark.parametrize("command,function", [
    ("prepare", "prepare_message"),
    ("draft", "create_draft"),
    ("send", "send_message"),
])
def test_compose_cli_reads_json_from_stdin(monkeypatch, capsys, command, function):
    request = {"status": "prepared", "kind": "new"}
    monkeypatch.setattr(gmail.sys, "stdin", StringIO(json.dumps(request)))
    monkeypatch.setattr(gmail, function, lambda prepared: {"action": command, "input": prepared})
    assert gmail.main(["gmail", "compose", command]) == 0
    assert json.loads(capsys.readouterr().out) == {"action": command, "input": request}


def test_compose_cli_rejects_invalid_json_safely(monkeypatch, capsys):
    monkeypatch.setattr(gmail.sys, "stdin", StringIO("private invalid body"))
    assert gmail.main(["gmail", "compose", "prepare"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "private invalid body" not in captured.err
    assert json.loads(captured.err)["error"] == "invalid_input"
