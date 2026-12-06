# Gmail skill rename lifecycle — BL-016

Date: 2026-11-17  
Backlog: revision 77; BL-016 scope revision 3; approved queue revision 15  
Execution mode: queue  
Active item: BL-016  
Current stage: complete  
Stage status: Done

## Goal

Rename the existing `google-workspace` Gmail skill to `gmail`. Keep its current functions and saved sign-in. Do not add Gmail attachment, organization or writing functions in this item.

## Approved inputs

- Backlog structure: revision 70 approved on 2026-11-17; queue revision 15.
- Requirements: GMR-001–GMR-006, approved as APR-GMAIL-REQ-001 on 2026-11-17.
- Solution design: approved as APR-GMAIL-DES-001 on 2026-11-17.
- Sign-in choice: keep current sign-in and keyring entry `google-workspace-gmail`, confirmed on 2026-11-17.

## Current file state

- The tracked Gmail skill is in `skills/google-workspace/` and has 11 tracked files.
- The skill uses `google-workspace-gmail` as its keyring service name. Setup notes use account `default`.
- `README.md` and `skills/CATALOG.md` have existing user changes for the financial-history skill rename. The Gmail work must preserve those changes.
- Other files have existing changes for the financial-history rename and tagging work. Do not alter or revert them.
- Untracked `.idea/`, `skills/.system/`, and `skills/banking-financial-history/` exist. Do not alter them.
- No file in `skills/google-workspace/` has an existing change in the current worktree.

## Proposed iteration

One increment: rename the skill folder and update its public name and listings. Do not change Gmail operations, OAuth scopes, dependencies, installer scripts, or installed copies outside this repository.

### Files and changes

| Current path | Planned path or change |
|---|---|
| `skills/google-workspace/` | Rename the directory to `skills/gmail/`; preserve every tracked file. |
| `skills/gmail/SKILL.md` | Set the skill name and heading to Gmail. Keep all current instructions and explain the retained keyring service name. |
| `skills/gmail/scripts/gmail.py` | Update the user-facing command description to Gmail. Keep command names and behavior. |
| `skills/gmail/references/setup.md` | State that the keyring service name remains `google-workspace-gmail`; keep commands based on the installed skill directory. |
| `skills/gmail/scripts/auth.py` | Move only. Keep `KEYRING_SERVICE` unchanged. |
| Other current skill files | Move only: search examples, `requirements.txt`, `gmail_api.py`, and four test files. |
| `README.md` | Add the Gmail skill row and update the skill count. Preserve the current financial-history changes. |
| `skills/CATALOG.md` | Add the Gmail skill row. Preserve the current financial-history change. |

No new function, class, command, dependency, or service is required. The generic installers copy skill folders by name, so their scripts do not need changes.

## Checks

| Check | Planned result | Status |
|---|---|---|
| Compare tracked files before and after the folder rename | Every current skill file has a matching path under `skills/gmail/`. | Pass: all 11 relative file paths match. |
| Search for old folder and display names | No active instructions refer to `skills/google-workspace`; retain `google-workspace-gmail` only as the keyring name and in its explanation. | Pass: only the keyring value and its help text remain. |
| Inspect README and catalog changes | Gmail appears once; existing financial-history edits remain intact. | Pass: README has 21 skill rows and one Gmail row; catalog has one Gmail row. Existing financial-history changes remain. |
| `git diff --check` | No whitespace errors. | Pass. |
| Run tests | Do not run; no code behavior changes and the user did not ask for tests. | Not Applicable |

## Risks and limits

- Keep the existing keyring service name so users can keep their saved sign-in.
- The installers do not remove old copies from external harnesses. This item does not migrate those copies.
- Preserve the existing uncommitted edits in `README.md` and `skills/CATALOG.md`.

## Coding and review evidence

| Check or review | Result |
|---|---|
| Code review | Pass by the main chat; not independent. The user found stale skill description text after completion; the follow-up corrected it. |
| Security review | Pass by the main chat; not independent. The keyring name and OAuth scopes remain unchanged. No credential values were added. |
| Simplification review | Pass by the main chat; not independent. The change adds no functions, classes, dependencies or extra code paths. |

### Security review by file

| File | Result | Evidence |
|---|---|---|
| `skills/gmail/SKILL.md` | Pass | Name, heading and skill description now match the available functions; no token, scope or credential handling changed. |
| `skills/gmail/references/gmail-search-syntax.md` | Pass | File moved with no content change. |
| `skills/gmail/references/setup.md` | Pass | Keyring service and account stay the same; no secret value appears. |
| `skills/gmail/requirements.txt` | Pass | File moved with no dependency change. |
| `skills/gmail/scripts/auth.py` | Pass | File moved; keyring service constant stays the same. |
| `skills/gmail/scripts/gmail.py` | Pass | Command description changed; command inputs and actions did not change. |
| `skills/gmail/scripts/gmail_api.py` | Pass | File moved with no content change. |
| `skills/gmail/tests/test_auth.py` | Pass | File moved with no content change; not run. |
| `skills/gmail/tests/test_checks.py` | Pass | File moved with no content change; not run. |
| `skills/gmail/tests/test_gmail.py` | Pass | File moved with no content change; not run. |
| `skills/gmail/tests/test_setup.py` | Pass | File moved with no content change; not run. |
| `README.md` | Pass | Gmail listing only; preserved the existing financial-history changes. |
| `skills/CATALOG.md` | Pass | Gmail listing only; preserved the existing financial-history change. |
| `docs/product-backlog.md` | Pass | Records approved scope and completion; no secrets. |
| `docs/iterations/gmail-skill-rename-lifecycle.md` | Pass | Records the plan and evidence; no secrets. |

### Follow-up correction

The user reported that the skill description incorrectly said email reading was unavailable. The description now names Gmail sign-in, search, reading, label listing, and confirmed single-message label changes. It also states the current limits for attachments, filters, sending, archiving and deletion. The code, keyring name, OAuth scopes and commands did not change. `git diff --check` passed; tests were not run.

The worktree also contains unrelated financial-history and tagging changes. This task did not edit or revert them. The existing uncommitted financial-history changes in `README.md` and `skills/CATALOG.md` remain intact.

## Stage record

| Stage | Status | Evidence |
|---|---|---|
| Backlog | Done | BL-016–BL-032 approved in revision 70; queue revision 15. |
| Requirements | Done | GMR-001–GMR-006 approved as APR-GMAIL-REQ-001. |
| Architecture | Not Applicable | Rename only; no service, data store, or permission boundary changes. |
| Solution design | Done | Approved as APR-GMAIL-DES-001. |
| Iteration planning | Done | User approved the iteration plan on 2026-11-17. |
| Coding | Done | User approved as APR-GMAIL-CODE-001. Renamed the folder and updated the approved descriptions and listings. |
| Testing | Not Applicable | No code behavior changed; the approved plan excluded tests. |
| Code review | Done | Main-chat follow-up review confirmed the stale description fix. Not independent. |
| Security review | Done | Main-chat review confirmed the keyring name and OAuth scopes did not change. Not independent. |
| Simplification review | Done | No extra code or abstraction was added. Main-chat review; not independent. |
| Completion | Done | BL-016 scope revision 3 checks and reviews are reconciled. The user reported-error follow-up is complete. No release action was requested. |

## Approved coding plan

**One increment.** Rename the skill directory and update its name and listings. Preserve other current work in the shared files.

1. Rename `skills/google-workspace/` to `skills/gmail/` without changing the contents of moved files except the three documented text updates below.
2. Update `skills/gmail/SKILL.md`: set the skill name and heading to Gmail; retain the current functions and explain the old keyring service name.
3. Update `skills/gmail/scripts/gmail.py`: change its description to Gmail.
4. Update `skills/gmail/references/setup.md`: explain that the keyring entry still uses `google-workspace-gmail`.
5. Add the Gmail skill to `README.md`, raise the skill count from 20 to 21, and preserve all existing financial-history edits.
6. Add the Gmail skill to `skills/CATALOG.md` and preserve the existing financial-history edit.

**After coding:** compare the old and new tracked file lists; search active instructions for stale folder and skill names; check that the only remaining `google-workspace-gmail` use describes the retained keyring entry; inspect the scoped diff; run `git diff --check`. Do not run tests unless the user asks. Review code, security and simplification against the approved design. Main-chat reviews are not independent.

**Risks:** a broad rewrite of `README.md` or `skills/CATALOG.md` could remove unrelated work. Limit edits to the skill row and count. Do not alter other modified or untracked financial-history files.

**Coding approval:** APR-GMAIL-CODE-001. Coding and review are complete. See the evidence above.

## Next action

No further work remains for BL-016 scope revision 3. BL-017 is next in approved queue revision 15.
