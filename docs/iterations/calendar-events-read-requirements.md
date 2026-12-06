# Calendar event reading requirements — BL-020

Date: 2026-11-29  
Backlog revision: 160  
Scope revision: 1, approved under queue revision 18  
Requirements: revision 1, approved as APR-CAL-READ-REQ-001 on 2026-11-29  
Execution mode: queue  
Active item: BL-020, rank 21, architecture

## Goal

Let the user find and read events across calendars that the signed-in Google account can access.

## Confirmed decisions

- Search all calendars returned as available to the signed-in account.
- Ask the user for a date range when the request has none. Do not choose a default range.
- Return each occurrence of a recurring event that falls in the requested range.
- Show the event title, time, and organiser by default.
- Show invitees only when the user asks for them.
- For a busy interval with no event details, show the title as “unnamed” and show its start and end time.
- Use the shared `google-auth-provider`. Calendar must not save a separate sign-in.
- Keep this feature read-only. It must not create, change, cancel, or delete events.

## Proposed time display

Show timed events and busy intervals in the primary calendar's time zone so results from different calendars use one time zone. Show all-day events as dates. The user approved this rule as part of requirements revision 1.

## Requirements

- **CALR-001 — Require a date range:** If the user request has no date range, ask for one before searching. Do not search an inferred or default range.
- **CALR-002 — Search available calendars:** Use Google's calendar list to find calendars available to the signed-in account. Search every returned calendar that the account can read. Report an access error for a calendar that cannot be read; do not imply that it was searched successfully.
- **CALR-003 — Return occurrences in range:** Return matching one-off events and each recurring-event occurrence in the requested range. Do not show only the recurring series when the user asks what happens in the range.
- **CALR-004 — Show default fields:** For events with details, show the title, start and end time, and organiser when Google returns that field. Do not add descriptions, locations, or other fields by default.
- **CALR-005 — Show invitees on request:** Include the attendee list only when the user asks. If Google omits attendee data, say it is not available.
- **CALR-006 — Show free/busy-only intervals:** If Google returns a busy interval without event details, show it as “unnamed” with its start and end time. Do not invent a title, organiser, or invitees.
- **CALR-007 — Use the shared sign-in:** Obtain Calendar authorization through `google-auth-provider`. Do not store Calendar credentials separately. Architecture must select the required read-only scopes and add a Calendar profile to the provider before coding.
- **CALR-008 — Keep event data unchanged:** This feature only reads event and availability data. It must not create, update, cancel, or delete calendar data.
- **CALR-009 — Report incomplete results:** If Google reports a calendar or query error, state which calendar could not be read and do not present the result as complete.
- **CALR-010 — Use one time zone:** For timed events and busy intervals, use the primary calendar's time zone. Show all-day events as dates. 

## Out of scope

- Creating, editing, cancelling, or deleting events.
- Accepting or declining invitations.
- Writing event descriptions, locations, reminders, or notifications.
- Searching without a date range.
- Showing invitees by default.

## Evidence and limits

Official Google Calendar API documentation was reviewed on 2026-11-29. `calendarList.list` returns the calendars on the user's calendar list. `events.list` accepts time bounds and can expand recurring events into occurrences. Event resources contain summary, start, end, organiser, attendee, and time-zone fields. `freeBusy.query` returns busy intervals with start and end times, without event titles. Google documents read-only Calendar scopes and recommends narrow scopes. The exact scopes and provider changes belong to the architecture stage.

- [Calendar list reference](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/list)
- [Calendar sharing and access roles](https://developers.google.com/workspace/calendar/api/concepts/sharing)
- [Events list reference](https://developers.google.com/workspace/calendar/api/v3/reference/events/list)
- [Recurring events guide](https://developers.google.com/workspace/calendar/api/guides/recurringevents)
- [Event resource](https://developers.google.com/workspace/calendar/api/v3/reference/events)
- [Freebusy query](https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query)
- [Calendar time zones](https://developers.google.com/workspace/calendar/api/concepts/events-calendars)
- [Calendar API scopes](https://developers.google.com/workspace/calendar/api/auth)

No live Calendar account was used. Research covered the official API documentation only. Calendar list results include calendars on the user's calendar list; a calendar not returned by that method cannot be discovered by this search. The current `google-auth-provider` supports Gmail profiles only.

## Approval history

- Revision 1 was approved as **APR-CAL-READ-REQ-001** on 2026-11-29.
- Architecture is the current stage. No code or test changes are approved.
