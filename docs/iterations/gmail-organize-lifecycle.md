# Gmail message organization lifecycle — BL-018

Date: 2026-11-25  
Backlog revision: 140
Approved queue: revision 18  
Execution mode: queue  
Active item: none; BL-018 is Done

## User request

Organize Gmail messages with labels, search-based filtering, archive, flag, and bulk actions.

## Confirmed decisions

- Actions must work on one or more messages and accept an array of message IDs.
- The user clarified that “filter” means finding message IDs. A separate search function can return IDs for read and other actions.
- The user agreed that all functions, including read and flag, should use the same message selection behavior.
- The user removed snooze from scope after the Gmail API review found no documented snooze method.
- “Flag” means star or unstar in the requirements proposal.

## Requirements stage

Requirements revisions 1–4 are saved in [BL-018 requirements](gmail-organize-requirements.md) and approved as APR-GMAIL-ORG-REQ-001 through APR-GMAIL-ORG-REQ-004 on 2026-11-24.

## Architecture stage

The user chose to stop a query-based action when more than 500 messages match and ask for a narrower query. The user then asked to use supported batch methods and one collective confirmation per group. Architecture revision 2 was approved as APR-GMAIL-ORG-ARCH-001 on 2026-11-24.

## Function contract update

The user requested that only `search(query)` accept a query and return message IDs. All other message functions must accept ID arrays. Bulk operations must use Google bulk methods when available and use per-message methods only when Google provides no bulk method. Requirements revision 4 is saved in [BL-018 requirements](gmail-organize-requirements.md) and approved as APR-GMAIL-ORG-REQ-004 on 2026-11-24. Architecture revision 3 is saved in [BL-018 architecture](gmail-organize-architecture.md) and approved as APR-GMAIL-ORG-ARCH-002 on 2026-11-24. Design revision 1 is held. Design revision 2 is saved in [BL-018 design](gmail-organize-design.md) and approved as APR-GMAIL-ORG-DES-002 on 2026-11-24. Iteration plan revision 1 is saved in [BL-018 plan](gmail-organize-plan.md) and approved as APR-GMAIL-ORG-PLAN-001. Coding later received approval APR-GMAIL-ORG-CODE-001. At the 2026-11-24 checkpoint, the new functions and checks were complete; reviews continued.

Evidence reviewed:

- Current Gmail skill instructions in `skills/gmail/SKILL.md`.
- [Gmail message listing](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list).
- [Gmail batch label changes](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/batchModify).
- [Gmail message methods](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages).

## Coding

Coding was approved as **APR-GMAIL-ORG-CODE-001** on 2026-11-24. The approved changes are complete:

- `search(query)` returns message IDs only and stops with no partial result above 500 matches.
- `get_messages(message_ids)` reads ID arrays with HTTP batch requests of up to 50.
- Label, archive, and star changes use `messages.batchModify` with ID groups of up to 1,000. Failed writes trigger batched label reads; writes are not retried.
- Gmail instructions, search reference, auth-provider instructions, catalog, and README now describe the array-based functions and group confirmation.
- Tests cover paging, the 500-result limit, batched reads and inner errors, bulk write sizes, and failed-write verification.

Files changed for BL-018: `skills/gmail/scripts/gmail.py`, `skills/gmail/tests/test_gmail.py`, `skills/gmail/SKILL.md`, `skills/gmail/references/gmail-search-syntax.md`, `skills/gmail/references/setup.md`, `skills/google-auth-provider/SKILL.md`, `skills/CATALOG.md`, `README.md`, and the BL-018 backlog and iteration records.

Checks: the approved focused command passed with 90 tests. `git diff --check` passed for tracked files. No live Gmail account was used.

## Reviews

- **Testing — Done.** The approved focused command passed: 90 tests. It covers ID-only search, the 500-result limit, batched reads and per-ID errors, 1,000-ID writes, write verification, and existing Gmail auth and setup behavior.
- **Code review — Done by the main chat.** The changed code follows the approved design. It uses Gmail HTTP batch reads and `messages.batchModify`. The review found and fixed a duplicate service setup and an unused optional helper argument.
- **Security review — Done by the main chat.** Inputs are checked before API calls. Email content stays in the requested result only. Error output excludes raw API errors and credentials. Attachment path checks were not changed. No live account or external security scan was used.
- **Simplification review — Done by the main chat.** No new package, class, or module was added. The batch helper now takes only the arguments it uses. No other safe reduction was identified.

### Approved documentation follow-up

The user approved the setup reference update as **APR-GMAIL-ORG-DOC-001** on 2026-11-25. The reference now says that `label_change` covers group label, archive, and star actions after one group confirmation. The focused checks passed again: 90 tests. `git diff --check` passed. BL-018 is complete.
