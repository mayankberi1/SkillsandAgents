#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "google-api-python-client==2.201.0",
#     "google-auth==2.62.0",
#     "keyring==25.7.0",
# ]
# ///
"""Read Google Calendar events and busy times through shared sign-in."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import date, datetime, time, timedelta
from itertools import batched
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from google.auth.exceptions import GoogleAuthError
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "google-auth-provider" / "scripts"))

from google_credentials import CALENDAR_PERMISSIONS, AuthError, credentials_for_use  # noqa: E402

EVENT_ROLES = {"reader", "writerWithoutPrivateAccess", "writer", "owner"}
READ_ERRORS = (GoogleAuthError, HttpError, OSError)


class CalendarError(Exception):
    """A read error that can be reported without exposing Google's response."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


def _read_error(error: Exception) -> CalendarError:
    if isinstance(error, GoogleAuthError) or (isinstance(error, HttpError) and error.resp.status == 401):
        return CalendarError("reauthorization_required", "Use google-auth-provider to prepare the saved sign-in.")
    if isinstance(error, HttpError):
        status = error.resp.status
        if status in (403, 404):
            return CalendarError("calendar_unavailable", "Check Calendar API access and calendar sharing.")
        if status == 429:
            return CalendarError("rate_limited", "Google Calendar rate limit reached. Retry later.")
    return CalendarError("api_unavailable", "Could not read from Google Calendar. Retry later.")


def _next_page(page: dict[str, Any], seen: set[str]) -> str | None:
    token = page.get("nextPageToken")
    if token is None or token == "":
        return None
    if not isinstance(token, str) or token in seen:
        raise CalendarError("invalid_response", "Google Calendar returned an invalid or repeated page token.")
    seen.add(token)
    return token


def _calendars(service: Any) -> dict[str, dict[str, Any]]:
    resource = service.calendarList()
    calendars: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    token = None
    while True:
        page = resource.list(
            showHidden=True,
            maxResults=250,
            pageToken=token,
            fields="nextPageToken,items(id,summary,summaryOverride,accessRole,primary,timeZone)",
        ).execute()
        try:
            for calendar in page.get("items", []):
                calendar_id = calendar["id"]
                if not isinstance(calendar_id, str) or not calendar_id:
                    raise ValueError
                calendars[calendar_id] = calendar
            token = _next_page(page, seen)
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise CalendarError("invalid_response", "Google Calendar returned an invalid calendar list.") from error
        if token is None:
            return calendars


def _timed(value: str, zone: ZoneInfo, source_zone: str | None = None) -> str:
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=ZoneInfo(source_zone) if source_zone else zone)
    return instant.astimezone(zone).isoformat()


def _event_summary(event: dict[str, Any], zone: ZoneInfo, role: str, include_invitees: bool) -> dict[str, Any]:
    start, end = event["start"], event["end"]
    all_day = "date" in start
    if all_day:
        start_value = date.fromisoformat(start["date"]).isoformat()
        end_value = date.fromisoformat(end["date"]).isoformat()
    else:
        start_value = _timed(start["dateTime"], zone, start.get("timeZone"))
        end_value = _timed(end["dateTime"], zone, end.get("timeZone"))
    hidden = event.get("visibility") == "private" and role in {"reader", "writerWithoutPrivateAccess"}
    title = None if hidden else event.get("summary")
    item = {"title": title or "unnamed", "start": start_value, "end": end_value, "all_day": all_day}
    if not hidden:
        organiser = event.get("organizer") or {}
        if name := organiser.get("displayName") or organiser.get("email"):
            item["organiser"] = name
    if include_invitees:
        invitees = None if hidden or event.get("attendeesOmitted") else event.get("attendees")
        item["invitees"] = None if invitees is None else [
            name for person in invitees if (name := person.get("displayName") or person.get("email"))
        ]
    return item


def _event_results(
    service: Any,
    calendars: dict[str, dict[str, Any]],
    window: tuple[datetime, datetime],
    zone: ZoneInfo,
    include_invitees: bool,
    results: dict[str, list[dict[str, Any]]],
    errors: dict[str, CalendarError],
) -> None:
    fields = "summary,start,end,organizer(displayName,email),status,visibility"
    if include_invitees:
        fields += ",attendees(displayName,email),attendeesOmitted"
    options = dict(timeZone=zone.key, singleEvents=True, orderBy="startTime", fields=f"nextPageToken,items({fields})")
    resource = service.events()
    start, end = window
    date_start, date_end = start.date().isoformat(), end.date().isoformat()
    limits = {}
    for calendar_id, calendar in calendars.items():
        try:
            calendar_zone = ZoneInfo(calendar.get("timeZone") or zone.key)
        except (TypeError, ValueError, ZoneInfoNotFoundError):
            errors[calendar_id] = CalendarError("missing_time_zone", "Google returned an invalid calendar time zone.")
            continue
        # Google filters all-day events in their own calendar's time zone.
        limits[calendar_id] = {
            "timeMin": min(start, start.replace(tzinfo=calendar_zone)).isoformat(),
            "timeMax": max(end, end.replace(tzinfo=calendar_zone)).isoformat(),
        }
    pending: dict[str, str | None] = dict.fromkeys(limits)
    seen: dict[str, set[str]] = {calendar_id: set() for calendar_id in pending}
    while pending:
        current = pending
        pending = {}
        for group in batched(current, 1000):
            batch = service.new_batch_http_request()
            replies = {}

            def receive(request_id: str, page: dict[str, Any] | None, error: Exception | None) -> None:
                replies[request_id] = (page, error)

            for request_id, calendar_id in enumerate(group):
                request = resource.list(calendarId=calendar_id, pageToken=current[calendar_id],
                                        **options, **limits[calendar_id])
                batch.add(request, callback=receive, request_id=str(request_id))
            try:
                batch.execute()
            except READ_ERRORS as error:
                for calendar_id in group:
                    errors[calendar_id] = _read_error(error)
                continue
            for request_id, calendar_id in enumerate(group):
                page, error = replies.get(str(request_id), (None, None))
                if error is not None:
                    errors[calendar_id] = _read_error(error)
                    continue
                try:
                    items = []
                    role = calendars[calendar_id]["accessRole"]
                    for event in page.get("items", []):
                        if event.get("status") == "cancelled":
                            continue
                        item = _event_summary(event, zone, role, include_invitees)
                        if item["all_day"]:
                            overlaps = item["start"] < date_end and item["end"] > date_start
                        else:
                            overlaps = datetime.fromisoformat(item["start"]) < end and datetime.fromisoformat(item["end"]) > start
                        if overlaps:
                            items.append(item)
                    token = _next_page(page, seen[calendar_id])
                except CalendarError as error:
                    errors[calendar_id] = error
                    continue
                except (AttributeError, KeyError, OverflowError, TypeError, ValueError):
                    errors[calendar_id] = CalendarError("invalid_response", "Google Calendar returned invalid events.")
                    continue
                results.setdefault(calendar_id, []).extend(items)
                if token is not None:
                    pending[calendar_id] = token


def _busy_results(
    service: Any,
    calendar_ids: list[str],
    bounds: dict[str, str],
    zone: ZoneInfo,
    results: dict[str, list[dict[str, Any]]],
    errors: dict[str, CalendarError],
) -> None:
    for group in batched(calendar_ids, 50):
        try:
            response = service.freebusy().query(body=dict(
                bounds, calendarExpansionMax=50, items=[{"id": calendar_id} for calendar_id in group],
            )).execute()
        except READ_ERRORS as error:
            for calendar_id in group:
                errors[calendar_id] = _read_error(error)
            continue
        for calendar_id in group:
            try:
                calendar = response["calendars"][calendar_id]
                if calendar.get("errors"):
                    errors[calendar_id] = CalendarError("calendar_unavailable", "Google could not return busy times.")
                    continue
                results[calendar_id] = [
                    {"title": "unnamed", "start": _timed(period["start"], zone),
                     "end": _timed(period["end"], zone), "all_day": False}
                    for period in calendar["busy"]
                ]
            except (AttributeError, KeyError, OverflowError, TypeError, ValueError):
                errors[calendar_id] = CalendarError("invalid_response", "Google Calendar returned invalid busy times.")


def read_calendar(
    service: Any, start: date, end: date, *, include_invitees: bool = False,
) -> dict[str, Any]:
    """Read the signed-in account's calendar list and the requested dates."""
    calendars = _calendars(service)
    primary = next((calendar for calendar in calendars.values() if calendar.get("primary")), {})
    try:
        zone = ZoneInfo(primary["timeZone"])
    except (KeyError, TypeError, ValueError, ZoneInfoNotFoundError) as error:
        raise CalendarError("missing_time_zone", "Google did not return a usable primary calendar time zone.") from error

    window = (datetime.combine(start, time.min, zone), datetime.combine(end + timedelta(days=1), time.min, zone))
    bounds = {"timeMin": window[0].isoformat(), "timeMax": window[1].isoformat(), "timeZone": zone.key}
    roles = {calendar_id: calendar.get("accessRole") for calendar_id, calendar in calendars.items()}
    event_calendars = {calendar_id: calendars[calendar_id] for calendar_id, role in roles.items() if role in EVENT_ROLES}
    busy_ids = [calendar_id for calendar_id, role in roles.items() if role == "freeBusyReader"]
    errors = {
        calendar_id: CalendarError("calendar_unavailable", "The signed-in account cannot read this calendar.")
        for calendar_id, role in roles.items()
        if role not in EVENT_ROLES and role != "freeBusyReader"
    }
    results: dict[str, list[dict[str, Any]]] = {}
    if event_calendars:
        _event_results(service, event_calendars, window, zone, include_invitees, results, errors)
    _busy_results(service, busy_ids, bounds, zone, results, errors)

    def calendar_details(calendar_id: str) -> dict[str, str]:
        calendar = calendars[calendar_id]
        return {"calendar_id": calendar_id, "title": calendar.get("summaryOverride") or calendar.get("summary") or ""}

    return {
        "status": ("partial" if results else "error") if errors else "ok",
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "time_zone": zone.key,
        "calendars": [dict(calendar_details(calendar_id), events=results[calendar_id])
                      for calendar_id in calendars if calendar_id in results],
        "errors": [dict(calendar_details(calendar_id), error=errors[calendar_id].code, message=str(errors[calendar_id]))
                   for calendar_id in calendars if calendar_id in errors],
    }


def main(arguments: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read Google Calendar events and availability for an inclusive date range.")
    parser.add_argument("--start-date", type=date.fromisoformat, required=True, metavar="YYYY-MM-DD")
    parser.add_argument("--end-date", type=date.fromisoformat, required=True, metavar="YYYY-MM-DD")
    parser.add_argument("--include-invitees", action="store_true")
    args = parser.parse_args(arguments)
    if args.start_date > args.end_date or args.end_date == date.max:
        parser.error("Choose a valid date range with an end date on or after the start date.")

    try:
        credentials = credentials_for_use(set(CALENDAR_PERMISSIONS))
        service = build("calendar", "v3", credentials=credentials, cache_discovery=False)
        result = read_calendar(service, args.start_date, args.end_date, include_invitees=args.include_invitees)
    except READ_ERRORS as error:
        failure = _read_error(error)
        result = {"status": "error", "error": failure.code, "message": str(failure)}
    except (AuthError, CalendarError) as error:
        result = {"status": "error", "error": error.code, "message": str(error)}
    print(json.dumps(result))
    return int(result["status"] == "error")


if __name__ == "__main__":
    raise SystemExit(main())
