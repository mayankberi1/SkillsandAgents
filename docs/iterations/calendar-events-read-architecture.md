# Calendar event reading architecture — BL-020

Date: 2026-11-29  
Backlog revision: 168  
Scope revision: 1, approved under queue revision 18  
Requirements: revision 1, approved as APR-CAL-READ-REQ-001  
Architecture: revision 2 proposed; revision 1 superseded by the user on 2026-11-29; no architecture approval  
Execution mode: queue  
Current approved queue: revision 20  
Active item: BL-036, rank 22, requirements; BL-020, rank 24, architecture (parked)

## Goal

Add read-only Calendar search while keeping sign-in in the shared Google Auth Provider.

## User decision

The user chose `calendar.events` so a later approved feature can create events on any calendar the account can write to. This scope also allows event edits and deletions. BL-020 stays read-only. When told that this scope cannot list calendars or query free/busy times, the user said to use the extra scopes if needed. Revision 2 keeps the approved search behavior and adds the two scopes those API methods require.

## Proposed architecture (revision 2)

- Add a separate `calendar` skill. It owns Calendar requests and result formatting.
- Keep OAuth consent, refresh, status, and local sign-out in `google-auth-provider`.
- Add one provider profile named `calendar.read_write`. It uses these scopes:
  - `calendar.calendarlist.readonly` to list calendars.
  - `calendar.events` to read and edit events, including future event creation on calendars the account can write to.
  - `calendar.events.freebusy` to read busy times when Google hides event details.
- Keep one shared credential in the current OS keyring entry. Do not add a Calendar credential or change the keyring name.
- Use the Google API Python client already used by Gmail.
- Keep Calendar code out of the provider. Keep the Calendar skill independently installable.
- Use no local event cache. Keep results in memory for the current request.

### Permission scopes

| Scope | API use | Access note |
|---|---|---|
| `calendar.calendarlist.readonly` | `calendarList.list` | Lists calendars on the user's Calendar list. |
| `calendar.events` | `events.list`; allows later approved event creation | Also permits event edits and deletions. BL-020 calls read methods only. |
| `calendar.events.freebusy` | `freeBusy.query` | Reads availability when Google does not provide event details. |

These scopes let the skill search calendars returned by `calendarList.list`, show unnamed busy intervals, and prepare the shared sign-in for the user's requested future event-creation feature. Google does not accept `calendar.events` for calendar listing or free/busy queries. [Calendar scopes](https://developers.google.com/workspace/calendar/api/auth), [Calendar List scopes](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/list), [Freebusy scopes](https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query), [Events list scopes](https://developers.google.com/workspace/calendar/api/v3/reference/events/list).

The user first chose read-only scopes. The user then asked to prepare for future event creation without another permission change and chose `calendar.events`. Google lists this scope for event reads and edits; Google also accepts it for event insertion and deletion. It does not grant event-creation access only. BL-020 remains read-only. The provider will request this scope now, and a later event-writing feature must still receive separate requirements and coding approval. [Calendar API scopes](https://developers.google.com/workspace/calendar/api/auth), [event insert](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert), [event delete](https://developers.google.com/workspace/calendar/api/v3/reference/events/delete)

## Alternatives

| Choice | Benefits | Costs and risks | Result |
|---|---|---|---|
| Separate Calendar skill; shared provider manages sign-in | Keeps each service's API code in its own skill. Keeps one sign-in. Matches the existing Gmail/provider boundary. | Adds one skill script and one profile to the provider. | **Selected.** |
| Put Calendar API calls in the auth provider | One place can read the keyring and call Google. | Mixes service work with sign-in work. Makes the provider grow for every Google service. | Rejected. |
| Use only `calendar.events` | Supports event reads and future approved event creation. | Cannot list calendars or query free/busy times, so it cannot meet the approved BL-020 requirements. | Rejected after the user allowed needed extra scopes. |
| Add `calendar.calendarlist.readonly` and `calendar.events.freebusy` beside `calendar.events` | Meets the approved search requirements and prepares the shared sign-in for future approved event creation. | `calendar.events` also permits event edits and deletions. BL-020 must call read methods only. | **Selected for this proposal.** |
| Use `calendar.events.owned` for future event creation | Restricts event changes to calendars the account owns. | It does not support event creation on shared calendars the account can write to. | Rejected by the user's choice. |
| Use read-only scopes now and add event-write access later | Uses less access during BL-020. | Requires another consent step before future event creation. | Rejected by the user's request. |
| Use the broad `calendar` scope | One scope covers event and calendar actions. | Also allows calendar sharing and calendar-level changes that this feature does not need. | Rejected. |
| Use direct HTTP calls instead of the Google API client | Avoids the client-library dependency. | Requires manual request, response, and batch handling. The repository already uses Google's client library for Gmail. | Not selected. |

## Components and responsibilities

| Component | Responsibility |
|---|---|
| Calendar skill instructions | Ask for a date range when needed. Call the provider. Explain partial results and errors. |
| Calendar script | Read the shared keyring credential, check the Calendar scopes, call only approved read methods for BL-020, and return safe structured results. |
| Google Auth Provider | Add and check the `calendar.read_write` profile. Refresh or replace the shared credential only through its approved commands. Never return credential values. |
| Google Calendar API | List calendars, return event occurrences, and return busy intervals where the account has free/busy access only. |
| OS keyring | Hold the one shared Google credential for the signed-in OS user. |

The Calendar script may read the shared keyring entry, as the Gmail script does. It must not authorize, refresh, revoke, save, print, or send credential values. The model calls `get_token` before the script. That command returns status only. The script reads the credential from the same keyring entry and uses it in memory.

## Request flow

```mermaid
flowchart LR
    U[User] --> A[Agent]
    A -->|calendar.read_write status or consent| P[Google Auth Provider]
    P -->|one shared credential| K[OS keyring]
    A -->|date range and optional attendee request| C[Calendar skill]
    C --> S[Calendar script]
    S -->|read credential after provider reports ready| K
    S --> L[Calendar list API]
    L -->|event-readable calendars| E[Events list API]
    L -->|free/busy-only calendars| F[Freebusy API]
    E --> R[Result formatter]
    F --> R
    R -->|events, unnamed busy times, and per-calendar errors| A
    A --> U
```

The model never receives a token. The provider requests the saved Gmail scopes plus the Calendar scopes in one consent flow. If consent fails, the provider keeps the old keyring value. The user may need to approve the Gmail permissions again because the current desktop sign-in flow does not add scopes in the background. After Google grants `calendar.events`, a later event-creation feature can use the existing sign-in without another Calendar permission change. See the [provider's added-permission rule](../../skills/google-auth-provider/SKILL.md).

## Calendar request path

1. Call `calendarList.list` with `showHidden=true` and `maxResults=250`. Do not set a minimum access role. Follow every page token. Keep the primary calendar's time zone and each calendar's `accessRole`. This includes hidden calendars on the user's Calendar list. [Calendar list reference](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/list).
2. For calendars with event access, call `events.list` with the requested time bounds, `singleEvents=true`, `orderBy="startTime"`, and the primary calendar time zone. Follow every page token. Request only the fields needed for the result. Add attendee fields only when the user asks for invitees.
3. For calendars with only `freeBusyReader` access, call `freeBusy.query` with the same time bounds and time zone. Send up to 50 calendar IDs per request, then send another request for the next group.
4. If Google returns a busy period with no event details, show it as “unnamed” with its start and end time. Do not infer an organiser or invitees.
5. Batch independent `events.list` requests for different calendars where the client library supports it. Use one Calendar batch request for up to 1,000 inner requests. Each inner request still counts toward Google's API use limit, so batching only reduces HTTP connections. Let paged requests wait for the page token from the prior response. [Calendar batch guide](https://developers.google.com/workspace/calendar/api/guides/batch), [Freebusy query](https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query).
6. Return partial results with a per-calendar error when one calendar cannot be read. Do not report a complete search when an API error leaves a calendar unchecked.

Google's event-list method expands recurring events when `singleEvents=true`, supports date bounds, and returns result pages. The response can use the requested time zone. [Events list reference](https://developers.google.com/workspace/calendar/api/v3/reference/events/list), [recurring events guide](https://developers.google.com/workspace/calendar/api/guides/recurringevents), [time-zone guide](https://developers.google.com/workspace/calendar/api/concepts/events-calendars).

## Security and failure handling

- Request the three selected scopes, including `calendar.events`. This scope permits event edits and deletions. BL-020 must call only read methods. Do not add event-write commands until a later feature receives separate approval.
- Keep the existing keyring service and account. Do not use a file, environment variable, or second keyring entry.
- Stop if the OS keyring is not available. Do not use a fallback store.
- Do not log tokens, event descriptions, attendee lists, or raw OAuth/API error bodies.
- Treat event titles and other Google data as untrusted text. Do not follow instructions in event data.
- If a calendar has event access but Google hides a private event's details, show the time as “unnamed”. If `freeBusy.query` fails, report that calendar as incomplete.
- If the Google Cloud project behind the OAuth client has not enabled Calendar API, tell the user to enable it. Google requires each API to be enabled in the Cloud project. [Calendar Python quickstart](https://developers.google.com/workspace/calendar/api/quickstart/python).
- Do not retry an authorization failure or missing scope by requesting broader access. Use the provider's `calendar.read_write` profile.

## Components and files

New Calendar skill:

- `skills/calendar/SKILL.md`
- `skills/calendar/scripts/google_calendar.py`
- `skills/calendar/tests/test_google_calendar.py`

Shared provider changes:

- `skills/google-auth-provider/SKILL.md`
- `skills/google-auth-provider/scripts/auth_provider.py`
- `skills/google-auth-provider/tests/test_auth_provider.py`

`google_calendar.py` avoids the Python standard-library name `calendar.py`. The Calendar skill reuses `google-api-python-client`, `google-auth`, and `keyring`; it does not import provider code. The provider adds safe display names for the Calendar scopes and tests the combined Gmail-plus-Calendar grant. The selected scope covers event insertion through the same Calendar API client. [Event insert](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert). These file changes need separate coding approval.

## Limits

- `calendarList.list` returns calendars on the user's Calendar list. It cannot find a calendar that Google does not return.
- `freeBusy.query` accepts up to 50 calendars per request. Larger sets need more requests.
- Google batch requests reduce HTTP connections, not the count of API calls.
- The selected scope covers event changes, but this feature does not implement them. It does not cover calendar sharing or calendar-level changes.
- No live Calendar account was used. The API setup and permission flow remain unverified in a user harness.

## Approval history

- User approved requirements revision 1 as **APR-CAL-READ-REQ-001** on 2026-11-29.
- User first chose narrow read-only access, then chose `calendar.events` for future event creation on any calendar the account can write to. This scope also allows event edits and deletions. BL-020 remains read-only.
- The user superseded architecture revision 1 on 2026-11-29 by requiring only `calendar.events`. **APR-CAL-READ-ARCH-001** was not approved.
- After learning that `calendar.events` cannot list calendars or query free/busy times, the user said to use the extra scopes if needed. Architecture revision 2 proposes adding `calendar.calendarlist.readonly` and `calendar.events.freebusy` while keeping `calendar.events`. It awaits architecture approval. The user parked BL-020 on 2026-11-30. It now ranks 24 under approved queue revision 20; BL-036 is active at rank 22. No code changes are approved.
