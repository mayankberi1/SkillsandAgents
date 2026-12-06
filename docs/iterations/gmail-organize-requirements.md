# Gmail message organization requirements — BL-018

Date: 2026-11-24  
Backlog revision: 140
Scope revision: 1, approved under queue revision 18  
Requirements: revision 4, approved as APR-GMAIL-ORG-REQ-004 on 2026-11-24  
Execution mode: queue  
Active item: none; BL-018 is Done

## Goal

Let the user find, read, and organize one or more Gmail messages with a clear function contract for message IDs.

## Confirmed decisions

- Include search, reading, applying or removing labels, archive, star or unstar, and bulk actions.
- Only `search` accepts a Gmail query. It returns an array of message IDs.
- Every other function that reads or changes messages accepts an array of message IDs. It does not accept a query.
- A user can pass known message IDs directly. For query-based work, the skill calls `search`, then passes its returned ID array to the requested function.
- Use Gmail batch methods where they support the requested action. Use Google HTTP batch requests to group single-ID calls when no Gmail multi-message method exists. Do not implement bulk work by calling a single-message helper in a loop when a batch method is available.
- Confirm a collective summary once for the full change. Do not ask for a separate confirmation for each message.
- Treat “flag” as star or unstar.
- Do not include snooze or persistent rules for incoming mail. “Filter” means a Gmail search query for existing messages.

## Requirements

- **GORG-001 — Search messages:** Accept a Gmail search query and return only an array of matching message IDs. Return an empty array when no messages match. Do not return message summaries from this function.
- **GORG-002 — Stop large searches:** If a query matches more than 500 messages, return a safe `too_many_matches` error and no partial ID array. Ask the user to narrow the query.
- **GORG-003 — Read selected messages:** Accept an array of message IDs and return the details for each ID. Use Gmail HTTP batching to group the API's single-ID `messages.get` calls.
- **GORG-004 — Apply or remove labels:** Accept an array of message IDs and one existing label ID. Use Gmail's multi-message label method where supported. Report results for the selected IDs.
- **GORG-005 — Archive messages:** Accept an array of message IDs and remove the Inbox label with Gmail's multi-message label method. Do not delete or trash messages.
- **GORG-006 — Star messages:** Accept an array of message IDs and add or remove the Starred label with Gmail's multi-message label method.
- **GORG-007 — Confirm once per group:** Before a label, archive, or star change, show one summary with the action, the search query or direct-ID selection, and the message count. One clear confirmation applies to the whole ID array. A decline makes no change.
- **GORG-008 — Report results:** Report the group outcome and results for each message. Do not claim success for an uncertain result. Do not retry an uncertain change automatically.
- **GORG-009 — Protect message state:** Search and read do not change messages. Archive only removes the Inbox label. Label and star actions change only the requested label or star state.
- **GORG-010 — Use batch methods:** Use a Gmail multi-message method when it supports the requested action. When Google only provides a single-ID method, use Google HTTP batching where supported. Use separate API calls only when no applicable batch method exists.

## Out of scope

- Snooze.
- Persistent rules for future messages.
- Create, rename, or delete labels.
- Trash, permanent deletion, sending, and calendar actions.
- Message functions that accept Gmail query text directly, other than `search`.

## Evidence and limits

The current Gmail skill supports query search, reading one message, listing labels, and confirmed single-message label changes. Google's `messages.list` accepts Gmail query syntax and returns message IDs. `messages.get` accepts one ID per request, and the documented message methods do not list a multi-message read endpoint. Gmail HTTP batch requests can group these reads; Google notes that the inner calls still count as separate API operations. `messages.batchModify` accepts up to 1,000 IDs per request and changes labels on those messages. The user removed snooze from scope after the API review found no documented snooze method.

- [Gmail message listing](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list)
- [Gmail message methods](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages)
- [Gmail batch label changes](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/batchModify)
- [Gmail HTTP batch requests](https://developers.google.com/workspace/gmail/api/guides/batch)

## Approval history

- Requirements revision 1 approved as **APR-GMAIL-ORG-REQ-001** on 2026-11-24.
- Requirements revision 2 approved as **APR-GMAIL-ORG-REQ-002** on 2026-11-24. It set the 500-message search limit.
- Requirements revision 3 approved as **APR-GMAIL-ORG-REQ-003** on 2026-11-24. It set batch use and one collective confirmation.
- Revision 4 records the user's function contract: `search(query)` returns IDs; all other message functions accept ID arrays. It awaits approval as **APR-GMAIL-ORG-REQ-004**.

The user approved revision 4 as **APR-GMAIL-ORG-REQ-004** on 2026-11-24. Architecture revision 3 is the next approval gate. No code or test changes are approved.
