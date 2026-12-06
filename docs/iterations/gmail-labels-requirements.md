# Gmail custom label requirements — BL-036

Date: 2026-12-02  
Backlog revision: 177  
Scope revision: 1, approved as APR-GMAIL-LABEL-SCOPE-001  
Requirements: revision 1 approved as APR-GMAIL-LABEL-REQ-001  
Execution mode: queue  
Approved queue: revision 20  
Active item: BL-036, rank 22, iteration planning

## Goal

Let the user create, change, and delete custom Gmail labels.

## Confirmed decisions

- Manage custom labels only. Do not create, change, or delete system labels.
- Support label name, color, and visibility changes.
- Use the current shared Gmail sign-in and its `gmail.modify` permission.
- Before deletion, show message and thread counts, warn that this feature cannot check Gmail rules, and ask for confirmation. The user accepted this flow on 2026-12-01.
- Do not manage automatic label rules. BL-037 covers that feature.

## Requirements

- **GLM-001 — Show custom labels:** List labels with the ID, name, type, and visibility that Gmail returns. Do not expect `labels.list` to return color or counts. When the user asks to see those details, fetch them by label ID with `labels.get`. Use a Gmail batch request for independent detail reads when the user selects several labels. Do not offer system labels for change or deletion.
- **GLM-002 — Create a custom label:** Let the user set a name and supported visibility values. For color, propose simple color names that map to Gmail-supported text and background values. If the name does not match a supported choice, ask the user to choose. Do not silently select another color.
- **GLM-003 — Change a custom label:** Let the user select one custom label and change its name, color, or visibility. Keep fields that the user does not ask to change. Do not change system labels.
- **GLM-004 — Use Gmail visibility values:** Support message visibility values `show` and `hide`. Support label-list values `labelShow`, `labelShowIfUnread`, and `labelHide`. Tell the user when a requested value is not supported.
- **GLM-005 — Preview label deletion:** Before deletion, fetch full details for each selected label with `labels.get`. Group independent reads in a Gmail batch request when the user selects several labels. Show each label name, message count, and thread count. If Gmail does not return a count, say that it is unavailable. State that Gmail will remove each label from messages and threads that use it. State that the skill cannot check whether a Gmail rule uses a label.
- **GLM-006 — Confirm label deletion:** Ask once for clear confirmation of the full set in the preview. Delete none if the user declines, changes the set, or gives an unclear answer. Show a new preview and ask again if the set changes.
- **GLM-007 — Report deletion result:** After a confirmed deletion, report success only when Gmail confirms it. If Gmail reports an error or the result is unclear, report that result without claiming success. Do not claim what happens to any Gmail rule that refers to the deleted label.
- **GLM-008 — Use the shared sign-in:** Use `google-auth-provider` and the existing Gmail `label_change` profile. Do not save separate credentials or return credential values.
- **GLM-009 — Handle requests for several labels:** Gmail has no bulk label-definition method; each create, change, or delete operation applies to one label. When the user requests changes to several labels, group independent operations in Gmail batch requests where supported. Do not rely on request order. Report each label result in one summary, including partial failures.

## Out of scope

- Apply or remove labels on messages. BL-018 already supports this.
- Create, list, change, or delete Gmail rules. BL-037 covers this.
- Change system labels.
- Inspect messages or message contents.

## Evidence and limits

The current `gmail.py` script calls `labels.list`. It returns ID, name, type, and visibility; it does not return color or counts. Google says `labels.get` returns full label details. The current script applies or removes labels from arrays of message IDs through `messages.batchModify`. The Gmail label API exposes create, patch, update, and delete methods, each for one label. Gmail also supports HTTP batch requests for independent API calls. A batch can contain up to 100 calls; Google recommends no more than 50, counts each inner call against quota, and does not guarantee request order. Gmail's label resource defines custom and system labels, visibility values, color fields, and message and thread counts. Gmail's delete method removes a label from messages and threads that use it. Google does not state what happens to filters that refer to a deleted label in the reviewed API references. BL-036 does not have the `gmail.settings.basic` permission that filter access requires.

Sources: [Manage labels](https://developers.google.com/workspace/gmail/api/guides/labels), [label resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels), [list labels](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/list), [get a label](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/get), [Gmail batch requests](https://developers.google.com/workspace/gmail/api/guides/batch), [label update](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/patch), [label delete](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/delete), [filter access](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.settings.filters).

No live Gmail account was used. Research used official Google developer documentation and the current repository code. Requirements do not approve architecture, design, implementation, or Google consent.

## Approval

Requirements revision 1 is approved as **APR-GMAIL-LABEL-REQ-001**. Architecture revision 1 is approved as **APR-GMAIL-LABEL-ARCH-001**. Design revision 1 is approved as **APR-GMAIL-LABEL-DES-001**. Iteration planning is active. These approvals do not approve implementation or Google consent.
