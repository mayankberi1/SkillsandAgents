# Gmail attachments implementation plan — BL-017

Date: 2026-11-23  
Backlog revision: 119  
Scope revision 2 approved as APR-GMAIL-ATTACH-SCOPE-001  
Requirements revision 1 approved as APR-GMAIL-ATTACH-REQ-001  
Architecture revision 5 approved as APR-GMAIL-ATTACH-ARCH-001  
Design revision 1 approved as APR-GMAIL-ATTACH-DES-001  
Plan revision 1, approved as APR-GMAIL-ATTACH-PLAN-001  
Approved queue: revision 18

## Goal

Add Gmail attachment listing and saving. Use the shared settings provider for the output folder. Keep current search, read, label, and sign-in behavior.

## Delivery steps

| Step | Goal | Files | Work |
|---|---|---|---|
| 1 | Keep Gmail in one script | `skills/gmail/scripts/gmail.py`, remove `skills/gmail/scripts/gmail_api.py`, `skills/gmail/tests/test_gmail.py`, `skills/gmail/tests/test_setup.py` | Move current API functions into `gmail.py`; preserve commands and error results; update tests and script metadata checks for the removed file. |
| 2 | Add attachment list and save | `skills/gmail/scripts/gmail.py`, `skills/gmail/tests/test_gmail.py` | Add attachment CLI commands and functions; support named and unnamed parts, inline and external Gmail data, safe filenames, user-selected folder checks, no-overwrite saves, explicit replacement, atomic writes, and per-file errors. |
| 3 | Explain provider and user flow | `skills/gmail/SKILL.md`, `skills/CATALOG.md`, `README.md` | Require both provider skills; describe folder setup, attachment selection, exact replacement confirmation, optional display/summary/handoff, and current limits. Update Gmail descriptions. |
| 4 | Review and reconcile | Approved implementation files and BL-017 records | Run focused tests, review code, security, and simplicity; reconcile backlog and lifecycle evidence. |

Steps 1 and 2 form one code change because the design moves existing API functions into the CLI script and removes their module. Step 3 follows the command contract. Step 4 follows implementation.

## Acceptance checks

- `attachments list` accepts one or more message IDs and returns attachment name, safe save name, type, size, message ID, and part ID.
- Unnamed attachments use `attachment-<safe-message-id>-<attachment-number>` with no extension.
- `attachments save` retrieves inline or external attachment bytes and saves one file to the supplied absolute output folder.
- A target conflict returns the exact path and leaves the file unchanged unless the model gets clear approval and runs with `--replace`.
- Safe names and path checks keep files inside the chosen folder. No file type filter or skill-side size limit is added.
- Each attachment gets its own result. One failure does not prevent later selected files from being tried.
- Existing search, message read, label, and shared-auth behavior remains unchanged.
- The Gmail skill asks the settings provider for `global.output_directory`, and never reads or writes its JSON file directly.
- Requested display, summary, or handoff uses the saved path. Gmail does not parse attachment contents.
- The README and catalog describe the updated Gmail capability and both provider dependencies.

## Test and review plan

Run the focused Gmail tests with the script's pinned dependencies:

```sh
uv run --no-project \\
  --with google-api-python-client==2.201.0 \\
  --with google-auth==2.62.0 \\
  --with keyring==25.7.0 \\
  --with pytest==9.0.2 \\
  pytest -q skills/gmail/tests/test_gmail.py skills/gmail/tests/test_auth.py skills/gmail/tests/test_setup.py
```

Keep API calls mocked. Cover existing Gmail behavior plus nested attachment listing, inline and separate attachment data, multiple messages, generated names, unsafe names, missing folders, file conflicts, explicit replacement, write failure, no-leak errors, and exact CLI arguments. Run `git diff --check` after the changes.

The existing `skills/gmail/tests/test_checks.py` imports `checks`, but this checkout has no `skills/gmail/scripts/checks.py`. It is unrelated to attachments and is excluded from this plan. Do not create a replacement `checks.py` under BL-017.

After coding, run code review, security review, and simplification review in the main chat. Review all new and changed files. These reviews are not independent. Do not use a live Gmail account or real email for tests.

## Risks and limits

- The harness must provide Gmail, Google Auth Provider, and Settings Provider skills.
- Google API and local storage limits still apply; Gmail adds no file size or type filter.
- The banking skill folder is absent, so a specific handoff cannot be tested.
- A viewer may not be available in every harness; the skill then returns the saved path.
- Existing uncommitted changes in Gmail, README, and catalog predate this plan. Preserve them unless a named change above needs an update.

## Approval and next action

The user approved plan revision 1 as APR-GMAIL-ATTACH-PLAN-001 and coding as APR-GMAIL-ATTACH-CODE-001 on 2026-11-23. Coding, tests, and reviews are complete. The user accepted the low-severity folder-name case without a code change. BL-017 is Done. Approval does not permit release or installation into a user harness.
