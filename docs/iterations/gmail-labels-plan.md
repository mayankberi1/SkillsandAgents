# Gmail label implementation plan — BL-036

Date: 2026-12-02  
Approved against backlog revision: 177  
Scope revision: 1, approved as APR-GMAIL-LABEL-SCOPE-001  
Requirements: revision 1, approved as APR-GMAIL-LABEL-REQ-001  
Architecture: revision 1, approved as APR-GMAIL-LABEL-ARCH-001  
Design: revision 1, approved as APR-GMAIL-LABEL-DES-001  
Iteration plan: revision 1 approved as APR-GMAIL-LABEL-PLAN-001 on 2026-12-03  
Execution mode: queue  
Approved queue: revision 20  
Active item at proposal: BL-036, rank 22, iteration planning

## Goal

Add custom Gmail label create, read, update, and delete actions to the existing Gmail skill. Use array inputs for selected labels. Do not change system labels or Gmail rules.

## Approved requirements covered

- GLM-001: list labels and fetch selected label details.
- GLM-002–GLM-004: create and update labels, names, colors, and visibility.
- GLM-005–GLM-007: show deletion details, confirm once, and report each result.
- GLM-008: use the shared sign-in and existing `label_change` profile.
- GLM-009: batch independent operations for multiple labels and report per-label results.

## Choices and approval

No delivery choice remains open. The user approved the design on 2026-12-02, including separate `list_labels()` and `get_labels(label_ids)` functions, one confirmation for each create or update group, and a required `--confirm-delete` option after approval of the full deletion set.

This plan proposes one coding iteration. Plan approval will not approve coding. Coding needs a separate approval.

## Baseline and changed files

The current files below are untracked by Git. Before coding, save copies of all three files in a task-specific temporary folder and compare each edited file with its saved copy. Do not replace them with a version from Git.

| File | Current state | Planned change |
|---|---|---|
| `skills/gmail/scripts/gmail.py` | Untracked; existing Gmail API and CLI code. | Add array-based label detail and definition functions, batch handling, validation, error results, and CLI routes. |
| `skills/gmail/SKILL.md` | Untracked; current Gmail instructions. | Add user flows, commands, confirmations, color names, and result handling for label definitions. |
| `skills/gmail/tests/test_gmail.py` | Untracked; offline Gmail checks. | Add checks for the new functions, CLI routes, batch results, and failure paths. |

No changes are planned for `skills/gmail/scripts/auth.py`, `skills/google-auth-provider/`, dependencies, settings, installers, or data files. The current Gmail files use the shared sign-in and already include the Google API client and batch pattern.

## Work steps

1. Save the three untracked files as the before-change baseline.
2. Add `get_labels(label_ids)` and `manage_label_definitions(action, items, *, confirm_delete=False)` to `gmail.py`. Keep `list_labels()`.
3. Add one internal batch helper. Use direct API calls for one label and batches of up to 50 independent calls for several labels. Keep results in input order. Do not retry writes.
4. Validate the full input group before any write. Reject invalid values, missing labels, system labels, unsupported colors or visibility values, and delete requests without `--confirm-delete`.
5. Add CLI routes for label details, create, update, and delete. Create and update read a JSON array from standard input. Detail and delete commands accept repeated label IDs.
6. Add offline tests with fake Gmail API responses. Cover one and several label IDs, supported color mapping, field preservation, custom-label checks, batch partial errors, unknown batch results, and confirmation requirements.
7. Update `SKILL.md` with list/detail use, group previews, one confirmation for create/update, the deletion warning and counts, `--confirm-delete`, and per-label results.
8. Review the final files against the saved baselines and approved design. Run the checks below, then complete code, security, and simplification reviews.

## Checks

- Run the focused Gmail tests with the pinned packages from `test_gmail.py`:
  `uv run --no-project --offline --with google-api-python-client==2.201.0 --with google-auth==2.62.0 --with keyring==25.7.0 --with pytest==9.0.2 pytest -q skills/gmail/tests/test_gmail.py`.
- If the pinned packages are not cached, use the same command without `--offline`.
- Run `ruff check skills/gmail/scripts/gmail.py skills/gmail/tests/test_gmail.py` and `ruff format --check skills/gmail/scripts/gmail.py skills/gmail/tests/test_gmail.py`, if Ruff is available.
- Run `git diff --check` for tracked files and compare the three untracked files with their saved before-change copies.
- Do not use a live Gmail account. Use fake API responses only.

After coding, run the code, security, and simplification reviews. Record each result in this lifecycle record. No review is independent because the main chat performs them.

## Acceptance

- The list command shows the overview fields. The detail function accepts an array and returns full details per ID.
- Create, update, and delete accept arrays. The script uses one Gmail label call per item and batches independent calls.
- The script does not change system labels. It preserves fields that the user did not ask to change.
- The skill asks once before each create or update group. It shows counts and the Gmail-rule warning before deletion, asks once for the whole set, then passes `--confirm-delete` with the same IDs.
- The result reports each label outcome. It does not claim success after an error or unknown result.
- The skill uses the existing shared sign-in and `gmail.modify` profile. It does not inspect or change Gmail rules.

## Risks and limits

- These Gmail files are not tracked by Git. Use the saved file copies to review changes.
- Gmail batch requests are not all-or-nothing. Some label calls can succeed while others fail. The script must report each result.
- Gmail does not promise batch order. Do not group calls that depend on order.
- Gmail may omit counts. Show an omitted count as unavailable.
- Gmail does not document what happens to rules that refer to a deleted label. Keep the approved warning and do not claim rule status.
- No live Gmail behavior can be checked in this plan.

## Approval

Iteration plan revision 1 was approved as **APR-GMAIL-LABEL-PLAN-001** on 2026-12-03. It does not approve code changes. The coding proposal is tracked separately as **APR-GMAIL-LABEL-CODE-001** in the lifecycle record.
