# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
#     "pytest==9.0.2",
# ]
# ///
"""Verify Calendar reads with sample Google responses."""

import json
import subprocess
import sys
from datetime import date
from pathlib import Path
from shutil import copytree
from unittest.mock import Mock

import pytest
from googleapiclient.errors import HttpError
from httplib2 import Response

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import google_calendar as calendar  # noqa: E402

DAY = date(2026, 11, 1)
PRIMARY = {"id": "primary", "summary": "Home", "primary": True, "accessRole": "owner", "timeZone": "America/New_York"}


class Batch:
    def __init__(self):
        self.requests = []

    def add(self, request, *, callback, request_id):
        self.requests.append((request, callback, request_id))

    def execute(self):
        for request, callback, request_id in self.requests:
            try:
                result = request.execute()
            except HttpError as error:
                callback(request_id, None, error)
            else:
                callback(request_id, result, None)


def google_service(calendars, events=None, busy=None):
    service = Mock()
    service.calendarList.return_value.list.side_effect = [
        Mock(execute=Mock(return_value=page)) for page in calendars
    ]
    service.new_batch_http_request.side_effect = Batch
    if events is not None:
        def event_request(calendarId, pageToken, **parameters):
            page = events[calendarId, pageToken]
            if isinstance(page, Exception):
                return Mock(execute=Mock(side_effect=page))
            return Mock(execute=Mock(return_value=page))

        service.events.return_value.list.side_effect = event_request
    if busy is not None:
        service.freebusy.return_value.query.return_value.execute.return_value = {"calendars": busy}
    return service


def timed(summary, start="2026-11-01T15:00:00Z", end="2026-11-01T16:00:00Z", **values):
    return {"summary": summary, "start": {"dateTime": start}, "end": {"dateTime": end}, **values}


def test_reads_every_page_and_displays_timed_all_day_and_busy_results():
    service = google_service(
        [
            {"items": [PRIMARY], "nextPageToken": "calendar-page"},
            {"items": [
                {"id": "shared", "summary": "Shared", "accessRole": "reader", "timeZone": "Pacific/Kiritimati"},
                {"id": "busy", "summary": "Busy only", "accessRole": "freeBusyReader"},
            ]},
        ],
        {
            ("primary", None): {
                "items": [timed("Repeating event", organizer={"displayName": "Anna"},
                                attendees=[{"email": "guest@example.test"}])],
                "nextPageToken": "event-page",
            },
            ("primary", "event-page"): {"items": [timed("Moved occurrence", start="2026-11-01T18:00:00Z",
                                                       end="2026-11-01T19:00:00Z")]},
            ("shared", None): {"items": [
                {"summary": "All day", "start": {"date": "2026-11-01"}, "end": {"date": "2026-11-02"}},
                {"summary": "Previous day", "start": {"date": "2026-10-31"}, "end": {"date": "2026-11-01"}},
                timed("Outside requested hours", start="2026-11-01T00:00:00Z", end="2026-11-01T01:00:00Z"),
                timed("Cancelled", status="cancelled"),
            ]},
        },
        {"busy": {"busy": [{"start": "2026-11-01T15:00:00Z", "end": "2026-11-01T16:00:00Z"}]}},
    )

    result = calendar.read_calendar(service, DAY, DAY)

    assert result["status"] == "ok"
    assert result["time_zone"] == "America/New_York"
    primary, shared, busy = result["calendars"]
    assert primary["events"] == [
        {"title": "Repeating event", "start": "2026-11-01T10:00:00-05:00",
         "end": "2026-11-01T11:00:00-05:00", "organiser": "Anna", "all_day": False},
        {"title": "Moved occurrence", "start": "2026-11-01T13:00:00-05:00",
         "end": "2026-11-01T14:00:00-05:00", "all_day": False},
    ]
    assert shared["events"] == [{"title": "All day", "start": "2026-11-01", "end": "2026-11-02", "all_day": True}]
    assert busy["events"] == [{"title": "unnamed", "start": "2026-11-01T10:00:00-05:00",
                               "end": "2026-11-01T11:00:00-05:00", "all_day": False}]
    calendar_calls = service.calendarList.return_value.list.call_args_list
    assert [call.kwargs["pageToken"] for call in calendar_calls] == [None, "calendar-page"]
    assert all(call.kwargs["showHidden"] for call in calendar_calls)
    assert service.new_batch_http_request.call_count == 2
    calls = [call.kwargs for call in service.events.return_value.list.call_args_list]
    assert [request["pageToken"] for request in calls] == [None, None, "event-page"]
    assert all(request["singleEvents"] and "attendees" not in request["fields"] for request in calls)
    assert calls[0]["timeMin"] == "2026-11-01T00:00:00-04:00"
    assert calls[0]["timeMax"] == "2026-11-02T00:00:00-05:00"
    assert calls[1]["timeMin"] == "2026-11-01T00:00:00+14:00"
    assert service.freebusy.return_value.query.call_args.kwargs["body"]["items"] == [{"id": "busy"}]


def test_invitees_are_optional_and_private_event_details_are_hidden():
    shared = {"id": "private", "accessRole": "writerWithoutPrivateAccess"}
    service = google_service(
        [{"items": [PRIMARY, shared]}],
        {
            ("primary", None): {"items": [
                timed("With invitees", attendees=[{"displayName": "A"}, {"email": "b@example.test"}]),
                timed("Invitees omitted", attendees=[{"displayName": "A"}], attendeesOmitted=True),
                timed("No attendee field"),
            ]},
            ("private", None): {"items": [timed("Private title", visibility="private",
                                              organizer={"email": "private@example.test"},
                                              attendees=[{"displayName": "Private guest"}])]},
        },
    )
    result = calendar.read_calendar(service, DAY, DAY, include_invitees=True)
    assert [event["invitees"] for event in result["calendars"][0]["events"]] == [["A", "b@example.test"], None, None]
    private = result["calendars"][1]["events"][0]
    assert private["title"] == "unnamed"
    assert private["invitees"] is None
    assert "organiser" not in private
    assert "Private" not in json.dumps(result)
    assert "attendees" in service.events.return_value.list.call_args.kwargs["fields"]


def test_reports_each_unread_calendar_and_keeps_available_results():
    service = google_service(
        [{"items": [
            PRIMARY,
            {"id": "shared", "summaryOverride": "My label", "accessRole": "reader"},
            {"id": "blocked", "accessRole": "reader"},
            {"id": "busy", "accessRole": "freeBusyReader"},
            {"id": "none", "accessRole": "none"},
        ]}],
        {
            ("primary", None): {},
            ("shared", None): {"items": [timed("Available event")], "nextPageToken": "repeat"},
            ("shared", "repeat"): {"nextPageToken": "repeat"},
            ("blocked", None): HttpError(Response({"status": "403"}), b"raw private response"),
        },
        {"busy": {"errors": [{"reason": "notFound"}]}},
    )
    result = calendar.read_calendar(service, DAY, DAY)
    assert result["status"] == "partial"
    assert [item["calendar_id"] for item in result["calendars"]] == ["primary", "shared"]
    assert result["calendars"][1]["events"][0]["title"] == "Available event"
    assert [item["calendar_id"] for item in result["errors"]] == ["shared", "blocked", "busy", "none"]
    assert result["errors"][0]["title"] == "My label"
    assert "raw private response" not in json.dumps(result)


def test_busy_requests_have_at_most_fifty_calendar_ids():
    calendar_ids = [f"busy-{number}" for number in range(51)]
    service = google_service(
        [{"items": [PRIMARY, *({"id": key, "accessRole": "freeBusyReader"} for key in calendar_ids)]}],
        {("primary", None): {}}, {key: {"busy": []} for key in calendar_ids},
    )
    result = calendar.read_calendar(service, DAY, DAY)
    query = service.freebusy.return_value.query
    assert [len(call.kwargs["body"]["items"]) for call in query.call_args_list] == [50, 1]
    assert len(result["calendars"]) == 52
    assert result["status"] == "ok"


def test_reports_missing_primary_time_zone_without_querying_events():
    service = google_service([{"items": [{**PRIMARY, "timeZone": "Invalid/TimeZone"}]}])
    with pytest.raises(calendar.CalendarError, match="primary calendar time zone"):
        calendar.read_calendar(service, DAY, DAY)
    service.events.assert_not_called()


@pytest.mark.parametrize("args", [[], ["--start-date", "2026-11-02", "--end-date", "2026-11-01"]])
def test_requires_a_valid_range_before_using_sign_in(monkeypatch, args):
    auth = Mock()
    monkeypatch.setattr(calendar, "credentials_for_use", auth)
    with pytest.raises(SystemExit, match="2"):
        calendar.main(args)
    auth.assert_not_called()


def test_cli_reports_missing_scope_without_calling_google(monkeypatch, capsys):
    auth = Mock(side_effect=calendar.AuthError("insufficient_scope", "Prepare Calendar sign-in."))
    build = Mock()
    monkeypatch.setattr(calendar, "credentials_for_use", auth)
    monkeypatch.setattr(calendar, "build", build)
    assert calendar.main(["--start-date", "2026-11-01", "--end-date", "2026-11-01"]) == 1
    auth.assert_called_once_with(set(calendar.CALENDAR_PERMISSIONS))
    build.assert_not_called()
    assert json.loads(capsys.readouterr().out)["error"] == "insufficient_scope"


def test_installed_calendar_finds_the_shared_reader(tmp_path):
    skills = Path(__file__).resolve().parents[2]
    for skill in ("calendar", "google-auth-provider"):
        copytree(skills / skill / "scripts", tmp_path / skill / "scripts")
    installed = tmp_path / "calendar" / "scripts" / "google_calendar.py"
    result = subprocess.run([sys.executable, str(installed), "--help"], capture_output=True, text=True, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert "--start-date" in result.stdout
