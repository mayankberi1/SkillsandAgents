# Gmail message writing design — BL-019

Date: 2026-11-29  
Backlog revision: 154  
Scope revision: 1, approved under queue revision 18  
Requirements: revision 1, approved as APR-GMAIL-WRITE-REQ-001 on 2026-11-25  
Architecture: revision 1, approved as APR-GMAIL-WRITE-ARCH-001 on 2026-11-29  
Design: revision 2, approved as APR-GMAIL-WRITE-DES-002 on 2026-11-29  
Execution mode: queue  
Active item: BL-019, rank 20, coding

## Purpose

Let Gmail prepare one new message, reply, reply-all, or forward. Let the user save it as a draft or send it after they confirm the exact message. Use plain text. Replies include the original message below the new text. Do not add a signature.

## Decisions

| Decision | Design |
|---|---|
| Code location | Keep Gmail code in `skills/gmail/scripts/gmail.py`. |
| Input | Read one JSON request from standard input. Do not put message text in command arguments. |
| Preview | Prepare and show the full message before draft creation or sending. |
| Send | Send one message directly after the skill receives a clear confirmation for the exact preview. Do not send batches or retry an uncertain send. |
| Replies | Use one selected source message. Reply to its sender by default. Reply-all uses the sender and visible To/Cc recipients, excluding the account owner. Never copy source Bcc. Add the original plain-text body below the reply text. |
| Forwards | Start a new thread. Add a plain-text forwarded-message section. Do not include files. |
| Signature | Do not add a saved Gmail signature automatically. |
| Drafts | Create new drafts only. Do not list or send existing drafts. |
| Permission | Reuse the approved `label_change` profile (`gmail.modify`) through `google-auth-provider`. |

## User flow

```mermaid
flowchart TD
    A[User asks to write, reply, reply-all, or forward] --> B[Resolve one source message if needed]
    B --> C[Collect and validate To, Cc, Bcc, subject, and text]
    C --> D[Show the full plain-text preview]
    D --> E{Requested action?}
    E -->|Draft| F[Create one Gmail draft]
    E -->|Send| G[Ask for clear confirmation]
    G -->|No or unclear| H[Stop without sending]
    G -->|Yes| I[Send one message]
    I --> J{Clear result?}
    J -->|Yes| K[Report sent]
    J -->|Unclear| L[Check Sent once; do not resend]
```

For reply, reply-all, and forward, use `search(query)` to find candidate message IDs. If the query returns more than one ID, show enough metadata to identify each message and ask the user to choose one. Pass only that one ID to the source-reading step. Do not rerun the query after the user chooses.

The preview must show message type, source subject when applicable, all To/Cc/Bcc addresses, subject, and the full text. If the user asked for a draft, create it after preparation. Sending needs a new, clear confirmation after the full preview. Any edit requires a new preview and confirmation.

## Code contract

Add these functions to the existing `gmail.py`. Keep the current search, read, label, and attachment functions unchanged.

| Function | Input | Output and behavior |
|---|---|---|
| `prepare_message(request)` | One mapping with `kind`, recipient arrays, `subject`, `body`, and optional `source_message_id`. | Validate the request. Read the account address for the From field and reply-all self-exclusion. For replies and forwards, fetch one source message. Set default recipients, quote the source text, and return the exact final message for preview. Do not write to Gmail. |
| `_build_raw_message(prepared)` | One prepared message mapping. | Use Python's standard `EmailMessage` to make and base64url-encode the plain-text message. Add reply headers and a unique RFC Message-ID. Return the encoded message, its Message-ID, and its thread ID when needed. |
| `create_draft(prepared)` | One prepared message mapping. | Call Gmail `users.drafts.create`; return the draft ID and a safe status. |
| `send_message(prepared)` | One prepared message mapping. | Call Gmail `users.messages.send` once. If the result is unclear, check Sent once with the Message-ID from `_build_raw_message`. Return sent or unknown. Do not retry. |

Request fields:

| Field | Type | Rules |
|---|---|---|
| `kind` | string | `new`, `reply`, `reply_all`, or `forward`. |
| `source_message_id` | string or omitted | Required for reply, reply-all, and forward. Must identify exactly one message. |
| `to`, `cc`, `bcc` | arrays of email address strings | Validate addresses. Require at least one recipient before draft or send. Never copy hidden Bcc from source. |
| `subject` | string | Required after preparation. Replies use the source subject with a `Re:` prefix only when needed. Forwards use `Fwd:` only when needed. |
| `body` | string | User-authored plain text. For replies and forwards, append the source plain-text body beneath a clear separator. |

`prepare_message` returns the exact From, recipients, subject, body, source summary, and reply fields for the preview. It reads the account address with `getProfile`, then uses that address for From and reply-all self-exclusion. It reads source headers and body within this function. If the source has no plain-text part, tell the skill; do not convert HTML or fetch attachments. A reply keeps the source `threadId`, `In-Reply-To`, and `References` values. A forward has no source thread ID or reply headers. `_build_raw_message` sets the Gmail `raw` field and adds `threadId` to the Gmail request only for a reply. `send_message` handles an uncertain result inline. It searches Sent once with the RFC Message-ID and does not call another helper.

Use the existing `_service(modify=True)` and `_call` helpers for all write and source-profile requests. The Gmail API uses `drafts.create` for new drafts and `messages.send` for direct sends. Replies need the source thread ID, matching subject, and reply headers to stay in the same thread. [Drafts guide](https://developers.google.com/workspace/gmail/api/guides/drafts), [threads guide](https://developers.google.com/workspace/gmail/api/guides/threads), [send method](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send).

## CLI contract

Add a `gmail compose` command group. Each write action reads one JSON object from standard input. The skill must use `uv run` as required by the existing script instructions.

```sh
uv run --offline <skill-dir>/scripts/gmail.py gmail compose prepare
uv run --offline <skill-dir>/scripts/gmail.py gmail compose draft
uv run --offline <skill-dir>/scripts/gmail.py gmail compose send
```

`prepare` reads a request, validates it, resolves a source when needed, and returns the full message for the preview without a Gmail write. `draft` and `send` read that same prepared message. They must use its exact recipients, subject, body, and reply headers. They must not fetch the source again or change the message. The skill must only call `send` after the user confirms the displayed message. A CLI argument cannot stand in for user confirmation.

Return JSON on standard output. The model keeps the prepared message data from `prepare` and passes that same data to `draft` or `send`. Use safe error JSON on standard error and a nonzero exit code. Do not log body text, Bcc values, OAuth values, or raw API errors. Reuse the current safe error categories; add `send_unknown` for an unresolved send result.

## Failure and recovery

- Invalid or missing addresses: stop, show which field needs correction, and do not call Gmail write methods.
- Missing source message or thread data: stop and ask the user to select a valid message or retry the search.
- Empty usable source text: show that Gmail has no plain-text body to quote or forward. Do not convert HTML.
- Permission not ready: use `google-auth-provider` with `gmail` and `label_change`; stop if it is not ready.
- Gmail rejects draft or send: report a short safe message. Do not show raw response data.
- Timeout or uncertain send result: do not send again. Search Sent once by the unique RFC Message-ID if possible. Report sent only when Gmail confirms a match; otherwise report unknown and wait for the user.

## Files and changes

| File | Existing or new | Structures and purpose |
|---|---|---|
| `skills/gmail/scripts/gmail.py` | Existing | Add four functions: `prepare_message`, `_build_raw_message`, `create_draft`, and `send_message`. Add the `gmail compose` parser branches. Keep source loading, reply recipient defaults, and uncertain-send checks inside the related function. Reuse `GmailError`, `_service`, `_call`, and existing ID validation. |
| `skills/gmail/SKILL.md` | Existing | Add the write flow, one-source selection, exact preview, draft confirmation, send confirmation, and rules for replies, forwards, signatures, and safe errors. Update the frontmatter description to include writing after confirmation. |
| `skills/google-auth-provider/SKILL.md` | Existing | State that Gmail uses `label_change` for drafts and confirmed sending. Do not change scopes or provider code. |
| `skills/gmail/tests/test_gmail.py` | Existing | Add local fake-based checks for validation, recipient defaults, quoting, thread headers, draft creation, one direct send, no Bcc copying, safe errors, and uncertain sends. |
| `skills/CATALOG.md`, `README.md` | Existing | Describe the new Gmail writing actions. |
| `docs/product-backlog.md`, `docs/iterations/gmail-compose-lifecycle.md` | Existing | Record the design proposal and approval state. |
| `docs/iterations/gmail-compose-design.md` | New | Keep this design and its implementation contract. |

No new script, package, settings value, service, database, or credential record is needed. Do not change installer files.

## Design checks

- **Single purpose:** preparation, draft creation, and send each have a clear task. Do not add a generic mail framework.
- **Open for extension:** keep message kind validation explicit. Add future message types only when approved.
- **Substitution:** use simple mappings and existing service helpers; no new class hierarchy is needed.
- **Small interfaces:** keep each function's inputs limited to the data it needs. Keep conversation confirmation in skill instructions, not in a false CLI approval flag.
- **Dependency direction:** the Gmail script calls the shared auth provider's existing supported path. The provider does not import Gmail code.
- **Patterns:** no new pattern is needed. One prepared mapping is enough to connect preview, draft, and send.

## Risks and limits

- Direct send has an uncertain outcome if the connection fails after Gmail accepts the request. The no-retry rule avoids duplicate mail, but the result can remain unknown.
- The agent must enforce exact user confirmation. The script cannot verify a conversational approval on its own.
- Gmail may not return a usable source plain-text body. The design does not convert HTML or include files.

## Approval

Design revision 1 was replaced before approval after the user asked whether all functions were needed. The user approved design revision 2 as **APR-GMAIL-WRITE-DES-002** on 2026-11-29. The user approved coding as **APR-GMAIL-WRITE-CODE-001** on 2026-11-29.
