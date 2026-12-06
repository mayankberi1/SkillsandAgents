# Gmail label management lifecycle — BL-036

Date: 2026-12-03  
Backlog revision: 180  
Queue revision: 20  
Execution mode: queue  
Active item: none; BL-036, rank 22, complete

## Approved scope

BL-036 scope revision 1 is approved as APR-GMAIL-LABEL-SCOPE-001. It covers create, rename, color, visibility, and delete for custom Gmail labels. It does not change system labels. The existing `gmail.modify` permission supports the label API actions. Deleting a label removes it from messages and threads that use it.

## Requirements stage

The user ran `/next` on 2026-11-30. Requirements revision 1 is saved in [gmail-labels-requirements.md](gmail-labels-requirements.md) and was approved as APR-GMAIL-LABEL-REQ-001 on 2026-12-01.

### Evidence read

- The Gmail skill already lists labels and applies or removes labels from message ID arrays.
- `skills/gmail/scripts/gmail.py` uses `users.labels.list` for label IDs, names, types, and visibility. It uses `messages.batchModify` for message label changes.
- The current Google API reference says `labels.list` returns ID, name, visibility, and type. Use `labels.get` to retrieve color and counts. Gmail supports batch requests for independent API calls; batch results can differ per label and the server does not promise request order. [List labels](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/list), [get a label](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/get), [Gmail batch requests](https://developers.google.com/workspace/gmail/api/guides/batch).
- Google says `labels.delete` removes the label from all messages and threads that use it. The label resource provides message and thread counts. [Label resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels), [delete label](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/delete).
- Google says custom labels can be created, changed, and deleted; system labels cannot be changed or deleted. [Manage labels](https://developers.google.com/workspace/gmail/api/guides/labels).

### Confirmed decisions

- Manage custom labels only.
- Support name, color, and visibility changes.
- Use the current `gmail.modify` profile.
- The user has asked Gmail features to group independent API calls in batch requests when Gmail supports them.

### Deletion decision

On 2026-12-01, the user accepted the recommended flow. Before deletion, BL-036 will show message and thread counts, warn that it cannot check Gmail rules, and ask for confirmation. The Gmail API docs do not say what happens to a rule that uses the deleted label. BL-036 must not claim that it checked or changed such rules.

## Architecture stage

Architecture revision 1 is saved in [gmail-labels-architecture.md](gmail-labels-architecture.md) and was approved as APR-GMAIL-LABEL-ARCH-001 on 2026-12-01. It keeps code in `gmail.py`, uses Gmail batch requests for independent calls, and requires `--confirm-delete` after the skill obtains clear user approval.

## Solution design stage

The user chose one confirmation for each create or update group on 2026-12-01. Design revision 1 is saved in [gmail-labels-design.md](gmail-labels-design.md) and was approved as APR-GMAIL-LABEL-DES-001 on 2026-12-02. The user kept separate list and detail functions.

## Iteration plan stage

Iteration plan revision 1 is saved in [gmail-labels-plan.md](gmail-labels-plan.md) and was approved as APR-GMAIL-LABEL-PLAN-001 on 2026-12-03. It includes a baseline copy for the untracked Gmail files, one code iteration, focused checks, and no live Gmail use.

## Coding stage

The user approved proposal APR-GMAIL-LABEL-CODE-001 on 2026-12-03. The implementation is complete. It changed only these approved Gmail files:

- `skills/gmail/scripts/gmail.py`: add `get_labels(label_ids)`, `manage_label_definitions(action, items, *, confirm_delete=False)`, and one `_run_label_batch` helper. Add list, detail, create, update, and delete command routes. Create and update read JSON arrays from standard input; detail and delete accept repeated `--label-id` values.
- `skills/gmail/SKILL.md`: explain label list and detail use, group previews, confirmations, supported colors, deletion warning, `--confirm-delete`, and result handling.
- `skills/gmail/tests/test_gmail.py`: add offline checks that use fake Gmail API responses.

Before editing, copies of the three untracked files were saved in `/tmp/bl036-baseline.aUCGah`. The final files were compared with those copies. No file was restored from Git.

The code adds `get_labels(label_ids)`, `manage_label_definitions(action, items, *, confirm_delete=False)`, and `_run_label_batch`. It checks all input before writes, checks that changed labels are custom, uses Gmail batch requests for independent calls in groups of up to 50, keeps results in input order, and does not retry writes. Updates send only fields that the user changed. Deletion needs `--confirm-delete`. No auth, settings, dependencies, installers, data files, or Gmail rules changed.

Official Google docs were checked again on 2026-12-03. They confirm the label methods and fields, allowed visibility values and color values, and a maximum batch size of 100 with a recommendation to use no more than 50. The code uses batches of up to 50. [Gmail label resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels), [Gmail batch requests](https://developers.google.com/workspace/gmail/api/guides/batch).

## Verification and reviews

- **Tests:** `uv run --no-project --offline --with google-api-python-client==2.201.0 --with google-auth==2.62.0 --with keyring==25.7.0 --with pytest==9.0.2 pytest -q skills/gmail/tests/test_gmail.py` passed: 123 tests. The tests use fake Gmail responses. They cover label reads, array inputs, color and visibility values, custom-label checks, batch limits, partial and unknown results, and CLI routes. No live Gmail account was used.
- **Ruff:** `ruff check` and `ruff format --check` were not run because Ruff is not installed.
- **Diff checks:** `git diff --check` passed. No Python trailing spaces were found. The three implementation files were compared with their saved copies.
- **Code review:** Pass. The changes match the approved scope and design. No blocking finding. This review was done in the main chat and was not independent.
- **Security review:** Pass for `gmail.py`, `SKILL.md`, `test_gmail.py`, and the updated records. The code checks IDs and label types, uses the shared Gmail permission, and does not print credentials. The skill treats Gmail label data as untrusted and requires user approval. The `--confirm-delete` option is a command guard; the skill must still ask the user. This review was done in the main chat and was not independent. No automated security scan was run.
- **Simplification review:** Pass. The new functions and validation support the approved array behavior, batch calls, and safe per-label results. No new dependency or extra service was added. This review was done in the main chat and was not independent.

Known limits: Gmail batch calls can return mixed results and do not guarantee execution order. A deleted label can affect messages and threads. Gmail may omit counts, and the skill cannot check rules that use a label. The tests do not verify live Gmail behavior.

## Completion

BL-036 is Done. No next queue item was selected. Use `/next` to select the next eligible item.
