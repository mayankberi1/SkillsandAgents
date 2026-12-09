# Calendar event reading lifecycle — BL-020

Date: 2026-11-30  
Backlog revision: 168  
Queue at selection: revision 18  
Current approved queue: revision 21
Execution mode: queue  
Active item: none; BL-020 canceled on 2026-12-09

## Cancellation · 2026-12-09

The user canceled Google-specific skill backlog work and confirmed that existing skill files stay. BL-020 and its dependent Calendar items BL-021 and BL-022 are canceled under backlog revision 221 and queue revision 21. Stop BL-020 coding and reviews. Preserve the local Calendar branch and worktree as past work; no deletion, merge, or account change was requested. Earlier plans and approval records below remain as history. A later Calendar skill request needs a new backlog decision.

## Selection

BL-019 is Done after its approved implementation, checks, reviews, and previous-commit comparison. `/next` selected BL-020, the next eligible item in approved queue revision 18.

## Approved scope

BL-020 scope revision 1 is Ready. It covers listing and reading Calendar events in a date range. Requirements revision 1 is approved as APR-CAL-READ-REQ-001 on 2026-11-29. No Calendar code has changed.

## Parked state

On 2026-11-30, the user asked to park BL-020 while they consider Gmail label features. The user approved queue revision 20: BL-036 is now active at rank 22, BL-037 is Ready at rank 23, and BL-020 remains Blocked at rank 24. BL-020 architecture revision 2 still awaits approval. No Calendar code has changed.

## User decisions

The user chose:

- Search all calendars the user can access.
- Ask for a date range if the request does not include one.
- Show each occurrence of a recurring event that falls in the requested range.
- Show title, time, and organiser by default; show invitees when requested.
- Label a busy interval as “unnamed” when Google does not return event details.
- The user first chose narrow read-only access to list calendars, read event details, and view busy times.
- The user then chose `calendar.events` so a later feature can add events to any calendar the account can write to. This permission also allows event edits and deletions. BL-020 remains read-only.
- When told that `calendar.events` cannot list calendars or query free/busy times, the user said to use the extra scopes if needed. The proposal now adds `calendar.calendarlist.readonly` and `calendar.events.freebusy` to keep the approved behavior.

## Requirements and architecture

Requirements revision 1 is in [calendar-events-read-requirements.md](calendar-events-read-requirements.md). The user approved showing timed events and busy intervals in the primary calendar's time zone, with all-day events shown as dates. The approval is recorded as APR-CAL-READ-REQ-001.

The user first directed the provider to use only `calendar.events`, then allowed extra scopes if needed to keep the approved requirements. Architecture revision 1 is superseded. Architecture revision 2 proposes `calendar.events`, `calendar.calendarlist.readonly`, and `calendar.events.freebusy`; it awaits approval. BL-020 ranks 24 under queue revision 20. No Calendar implementation work has started.

## Evidence

- Google `calendarList.list` returns calendars on the user's calendar list. The response includes access roles; a `freeBusyReader` can see availability but not event details. [Calendar list reference](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/list), [Calendar sharing](https://developers.google.com/workspace/calendar/api/concepts/sharing).
- Google `events.list` reads events for a calendar ID. It supports date bounds and `singleEvents` to expand recurring events into individual occurrences. [Events list reference](https://developers.google.com/workspace/calendar/api/v3/reference/events/list), [recurring events guide](https://developers.google.com/workspace/calendar/api/guides/recurringevents).
- Google event resources provide the title, start, end, organiser, attendees, and time-zone fields. The Freebusy API returns busy intervals without event titles. [Event resource](https://developers.google.com/workspace/calendar/api/v3/reference/events), [Freebusy query](https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query), [time zones](https://developers.google.com/workspace/calendar/api/concepts/events-calendars).
- Google provides scopes for calendar lists, event reads, event edits, and availability. The user chose `calendar.events` for future event creation. Google accepts it for event insertion, update, and deletion. [Calendar scopes](https://developers.google.com/workspace/calendar/api/auth), [event insert](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert), [event update](https://developers.google.com/workspace/calendar/api/v3/reference/events/update), [event delete](https://developers.google.com/workspace/calendar/api/v3/reference/events/delete).
- The current `google-auth-provider` code allows Gmail profiles only. Architecture revision 1 proposes adding the `calendar.read_write` profile to the same shared sign-in.

No live Calendar account was used. Research used official Google developer docs.

## Next step

Resume BL-020 only when the user asks. Architecture revision 2 still needs approval before solution design or coding.
