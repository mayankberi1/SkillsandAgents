# Gmail label architecture — BL-036

Date: 2026-12-02  
Backlog revision: 177  
Scope revision: 1, approved as APR-GMAIL-LABEL-SCOPE-001  
Requirements: revision 1, approved as APR-GMAIL-LABEL-REQ-001  
Architecture: revision 1 approved as APR-GMAIL-LABEL-ARCH-001 on 2026-12-01  
Execution mode: queue  
Approved queue: revision 20  
Active item: BL-036, rank 22, iteration planning

## Goal and boundaries

Add custom Gmail label management to the current Gmail skill. Keep the shared Google sign-in and use its approved `gmail.modify` profile for changes. Do not add storage, a new package, or another service. Do not change message label actions or manage Gmail rules.

## Proposed design

- Keep label commands and API calls in the current `skills/gmail/scripts/gmail.py` file.
- Keep user choices, previews, warnings, and confirmation steps in `skills/gmail/SKILL.md`.
- Reuse `_service`, `_call`, `GmailError`, and the existing shared `auth.py` connection to the Google Auth Provider keyring.
- Use Gmail `labels.list` for label ID, name, type, and visibility. Use `labels.get` for color and counts when needed.
- Use `labels.create`, `labels.patch`, and `labels.delete` for label definitions. Each call changes one label.
- For several independent label calls, use Gmail HTTP batch requests through the existing Google client. Use groups of up to 50 calls. Report each label result. Do not batch calls that depend on another call, because Gmail does not promise request order.
- For deletion, the skill shows the full set, counts, and rule warning, then asks once for clear approval. The delete command also requires `--confirm-delete`. The skill must pass this option only after the user approves the full set.

Gmail handles each call in a batch separately. Some labels can succeed while others fail. A batch does not reduce Gmail quota use: each call still counts. Google allows up to 100 calls per batch and recommends no more than 50. [Gmail batch requests](https://developers.google.com/workspace/gmail/api/guides/batch).

## Component view

```mermaid
flowchart LR
    User[User] --> Skill[Gmail skill instructions]
    Skill --> CLI[gmail.py commands]
    CLI --> API[Gmail API]
    CLI --> Auth[Existing auth.py]
    Auth --> Keyring[Shared OS keyring]
    Provider[google-auth-provider] --> Keyring
```

The skill controls the conversation and asks for confirmation. The script checks input, uses the approved scope, calls Gmail, and reports safe per-label results. The model does not receive token values.

## Main flows

### List and inspect labels

1. The skill calls `gmail labels list`.
2. The script calls `labels.list` with the existing read scope.
3. When the user asks for color or counts, the skill asks the script to call `labels.get` for the chosen labels. The script groups independent reads in a Gmail batch when the user selects several labels.

Google says `labels.list` returns ID, name, visibility, and type. `labels.get` returns the full label resource, which includes color and counts. [List labels](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/list), [get a label](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/get), [label resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels).

### Create or change labels

The script uses `gmail.modify` through the current `label_change` profile. It calls the Gmail method for each label. For several independent labels, it groups calls in a batch and reports a result for each label. It does not use `messages.batchModify`, which changes labels on messages, not label definitions.

### Delete labels

1. The skill selects labels by ID and gets their counts.
2. It shows the complete deletion set, counts, and the warning that it cannot check Gmail rules.
3. It asks once for clear approval of that set.
4. After approval, it calls the delete command with `--confirm-delete` and the same IDs.
5. The script rejects a delete command without the option. It reports success or failure for each label.

The option guards against an accidental command call. The skill still owns the user confirmation step. Gmail removes a deleted label from messages and threads that use it. Google does not say what happens to Gmail rules that refer to the deleted label. [Delete a label](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/delete).

## Choices and trade-offs

| Choice | Option | Result |
|---|---|---|
| Code location | Add code to `gmail.py` | Reuses the current service, auth, error handling, and CLI. It follows the user's earlier choice to keep Gmail code in one file. |
| Code location | Add a separate label module | Keeps label code apart, but adds another file and an internal link to the current service and error handling. Not selected. |
| Several label calls | Send each call separately | Simple, but makes more HTTP connections. Not selected for independent groups. |
| Several label calls | Use Gmail HTTP batches | Fewer HTTP connections, with a separate result for each call. Selected for independent groups. Calls still count against quota and can finish in any order. |
| Delete approval | Rely on skill instructions only | Matches the current message-change flow, but the command has no explicit confirmation option. |
| Delete approval | Require both skill confirmation and `--confirm-delete` | Adds one command check while keeping the user's single confirmation. Selected at the user's direction on 2026-12-01. |

## Files and services

- Existing: `skills/gmail/SKILL.md` — document the user flow, commands, preview, confirmation, and safe reporting.
- Existing: `skills/gmail/scripts/gmail.py` — add label definition operations and CLI routes; use the existing auth and API helpers.
- Existing: `skills/gmail/tests/test_gmail.py` — add checks after design and coding approval.
- Unchanged: `skills/gmail/scripts/auth.py` and `skills/google-auth-provider/` — use the current shared keyring and `gmail.modify` profile.
- No new dependencies, data files, settings, or services.

## Limits and failure handling

- A batch can have mixed results. Report each label result; do not claim the whole group succeeded when one call failed.
- Do not rely on batch order. Send dependent calls separately.
- If Gmail omits a count, show it as unavailable.
- Use the label ID returned by Gmail for changes and deletion. Do not rely on a name that can change.
- If the shared sign-in lacks `gmail.modify`, stop and ask `google-auth-provider` to authorize the existing `label_change` profile. Do not create a separate sign-in.
- Do not inspect or change Gmail rules. Warn before deletion as defined in the approved requirements.

## Approval

Architecture revision 1 is approved as **APR-GMAIL-LABEL-ARCH-001**. Iteration planning is the next stage. This approval does not approve code or changes to Google consent.
