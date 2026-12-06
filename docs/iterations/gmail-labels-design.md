# Gmail label design — BL-036

Date: 2026-12-02  
Backlog revision: 177  
Scope revision: 1, approved as APR-GMAIL-LABEL-SCOPE-001  
Requirements: revision 1, approved as APR-GMAIL-LABEL-REQ-001  
Architecture: revision 1, approved as APR-GMAIL-LABEL-ARCH-001  
Design: revision 1 approved as APR-GMAIL-LABEL-DES-001 on 2026-12-02  
Execution mode: queue  
Approved queue: revision 20  
Active item: BL-036, rank 22, iteration planning

## User flow

### List and inspect

1. `gmail labels list` shows label ID, name, type, and visibility.
2. The skill offers only custom labels for changes.
3. When the user asks for color or counts, `gmail labels get` returns full details for one or more label IDs.
4. Show a label name and ID together when the user must choose. If more than one label has the requested name, ask the user to choose by ID.

### Create or update

1. The skill builds a group of requested changes.
2. It shows one summary with each label name and all requested values. It shows simple color names, not raw color codes.
3. It asks once for clear approval of the full group.
4. After approval, it sends the full group. If any value or label changes, it shows a new summary and asks again.
5. It reports a result for each label. It does not ask again for each label.

The user chose this group confirmation on 2026-12-01. It follows the current Gmail message-change flow.

### Delete

1. The skill gets full details and counts for every selected label.
2. If Gmail cannot return details for any selected ID, it stops and reports the error. It does not delete labels from an incomplete preview.
3. It shows the full label names and IDs, message and thread counts, and the warning that it cannot check Gmail rules. It says when a count is unavailable.
4. It asks once for clear approval of the full set.
5. After approval, it calls `gmail labels delete` with the same IDs and `--confirm-delete`.
6. It reports each result. A failed label does not hide a successful deletion of another label.

If the user changes the deletion set, the skill gets new details and asks again. It deletes nothing after a decline or an unclear answer.

## Python functions

| Function | Input | Result and use |
|---|---|---|
| Existing `list_labels()` | None | Keep the current function. Return the fields Gmail provides for each label. |
| New `get_labels(label_ids: Sequence[str])` | A non-empty array of unique label IDs | Return full label details and one result per ID. Use a direct call for one ID and Gmail batch requests for several IDs. |
| New `manage_label_definitions(action, items, *, confirm_delete=False)` | `action` is `create`, `update`, or `delete`; `items` is a non-empty array. | Validate the whole input before changes. Use one Gmail label call per item. Use batch requests for independent groups. Require `confirm_delete=True` for delete. Return one status per item in input order. |
| New internal `_run_label_batch(requests)` | Prepared Gmail requests, each with a stable item ID | Group at most 50 independent calls, map each response to its item ID, and return separate successes and errors. Keep `_batch_get` for message reads; do not refactor it. |

Do not add public single-label functions. Gmail's label methods act on one label per call, so the array functions use one call per item inside the script.

### `manage_label_definitions` item shapes

Create:

```json
{"name":"Travel","color":"blue","messageListVisibility":"show","labelListVisibility":"labelShow"}
```

The `color`, `messageListVisibility`, and `labelListVisibility` fields are optional. If omitted during creation, leave them out of the Gmail request so Gmail applies its defaults. During an update, send only fields that the user supplied; keep all other fields unchanged.

Update:

```json
{"id":"Label_123","color":"blue"}
```

An update must include an ID and at least one change. Reject system labels. Use Gmail `labels.patch` so omitted fields stay unchanged.

Delete:

```json
{"id":"Label_123"}
```

The delete command receives repeated `--label-id` values and requires `--confirm-delete`. The skill obtains user approval before it runs this command.

## CLI commands

```sh
uv run --offline <skill-dir>/scripts/gmail.py gmail labels list
uv run --offline <skill-dir>/scripts/gmail.py gmail labels get --label-id <id-1> --label-id <id-2>
uv run --offline <skill-dir>/scripts/gmail.py gmail labels create
uv run --offline <skill-dir>/scripts/gmail.py gmail labels update
uv run --offline <skill-dir>/scripts/gmail.py gmail labels delete --label-id <id-1> --label-id <id-2> --confirm-delete
```

The create and update commands read one JSON array from standard input. Each item uses the shapes above. The skill passes the array only after it gets one clear approval for the full group. The delete parser rejects a missing `--confirm-delete` option.

## Color names

Use case-insensitive names and map each name to a fixed Gmail-supported text and background pair. Use black text for these light backgrounds. `gray` and `grey` use the same pair.

| Name | Text | Background |
|---|---|---|
| red | `#000000` | `#f6c5be` |
| orange | `#000000` | `#ffe6c7` |
| yellow | `#000000` | `#fef1d1` |
| green | `#000000` | `#b9e4d0` |
| teal | `#000000` | `#c6f3de` |
| blue | `#000000` | `#c9daf8` |
| purple | `#000000` | `#e4d7f5` |
| pink | `#000000` | `#fcdee8` |
| gray / grey | `#000000` | `#e7e7e7` |

Gmail requires both text and background values, and accepts only listed color values. Reject an unknown color name. Ask the user to choose from the supported names; do not substitute a color. [Gmail label color values](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels).

## Validation and results

- Reject empty arrays, duplicate IDs, invalid actions, unknown input fields, empty names, and updates with no changed fields before sending any request.
- Check every update or delete ID against the label list. Reject the full group before writing if any ID is missing or belongs to a system label.
- Accept only the approved visibility values: message list `show` or `hide`; label list `labelShow`, `labelShowIfUnread`, or `labelHide`.
- Convert a color name to both Gmail color fields. Do not accept raw hex input in this design.
- Build output in input order, even when Gmail returns batch results in a different order.
- Return `requested_count`, `succeeded_count`, `failed_count`, and `results`. Each result has an ID or name, a status, and a safe error code when needed. For a batch transport failure with no per-item result, use `unknown`; do not report success.
- Do not retry failed or unknown writes. Let the user choose which failed items to retry.
- Use `gmail.readonly` for list and detail calls. Use the shared `label_change` profile and `gmail.modify` for create, update, and delete.

### Empty and error states

- If the mailbox has no labels, say that no labels exist.
- If it has no custom labels, say that none are available to change or delete.
- If any ID check or detail read fails before a delete preview, stop the whole delete request. Report the failed IDs and do not delete any label.
- If Gmail returns a label but omits a count, show that count as unavailable and allow the user to decide from the complete preview.
- If the user declines, gives an unclear answer, or changes the operation set, do not write. For a changed set, show a new preview and ask again.
- For a partial batch result, show each success and error. For an unknown result, do not claim success and do not retry automatically.
- If `gmail.modify` is missing, stop and use `google-auth-provider` for the existing `label_change` profile.
- Use plain text. Put each label and its proposed changes on a separate line. Do not rely on color alone to identify a label or a result.

The Gmail API requires both color fields and allows only its listed values. `labels.patch` changes the fields in its request body; the design sends only fields the user changed. [Label color values](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels), [patch a label](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/patch).

Gmail supports batch requests with separate results. The order is not guaranteed; this design groups only independent calls and keeps results in input order. [Gmail batch requests](https://developers.google.com/workspace/gmail/api/guides/batch).

## Files and code structures

| File | Change | Structures |
|---|---|---|
| `skills/gmail/SKILL.md` | Add label definition instructions and examples. | User flow for list, inspect, create, update, and delete; group previews and confirmations; color names; error reporting. |
| `skills/gmail/scripts/gmail.py` | Keep all label code in this file. | Keep `list_labels()`; add `get_labels()` and `manage_label_definitions()`; add internal `_run_label_batch()`; add `list`, `get`, `create`, `update`, and `delete` CLI routes. |
| `skills/gmail/tests/test_gmail.py` | Add checks after coding approval. | Validate arrays, color mapping, system-label rejection, batch results, partial errors, confirmations, and CLI routes. |

Do not change `skills/gmail/scripts/auth.py` or `skills/google-auth-provider/`. Do not add a dependency, settings value, data file, or service.

## Approval

Design revision 1 is approved as **APR-GMAIL-LABEL-DES-001**. Iteration planning is the next stage. The user chose separate list and detail functions. This approval does not approve coding.
