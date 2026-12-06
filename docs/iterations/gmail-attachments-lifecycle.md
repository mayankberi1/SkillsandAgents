# Gmail attachments lifecycle — BL-017

Date: 2026-11-21  
Backlog revision: 122; BL-017 scope revision 2; approved queue revision 18  
Execution mode: queue  
BL-017: Done at rank 18 in approved queue revision 18
Next queue item: not selected  
Current stage: coding  
Stage status: Complete

## Goal

Let a user find and save an attachment from a selected Gmail message.

## Approved backlog scope

- List attachments on selected message(s).
- Retrieve and save one or more attachments from one or more messages.
- Allow all file types and apply no extra file size limit. Gmail account and service limits and available storage still apply.
- Let the user set one fixed save folder and store it in a config file.
- Ask before replacing an existing file.
- When the user asks, support displaying, summarizing, or handing saved files to another skill. Gmail does not parse the attachment itself for these actions.
- Requirements revision 1 is approved as APR-GMAIL-ATTACH-REQ-001. Architecture revision 5 is approved as APR-GMAIL-ATTACH-ARCH-001. No solution design or code is approved.

Scope revision 1 was approved in queue revision 17. On 2026-11-20 the user approved scope revision 2 as APR-GMAIL-ATTACH-SCOPE-001. Queue revision 17 and ranks did not change. This does not approve requirements, design, implementation, or tests.

On 2026-11-21, the user approved BL-034, a shared settings provider, and agreed to prioritize it before BL-017. Queue revision 18 moves BL-017 from rank 17 to rank 18 and adds BL-034 at rank 17. BL-017 now depends on BL-034. BL-034 is Done, so BL-017 may resume at architecture.

## Queue selection

On 2026-11-20, BL-033 was complete and its record was current. BL-017 was the highest-ranked approved unfinished item with completed dependencies in queue revision 17. `/next` selected BL-017 for requirements discovery. Ranks and the approved queue did not change.

## Baseline evidence

- `skills/gmail/SKILL.md` says attachments are not fetched.
- `skills/gmail/scripts/gmail_api.py` returns inline text and HTML and skips attachment parts.
- `skills/gmail/tests/test_gmail.py` checks that attachment subtrees do not enter message body output.
- The backlog cites Google's Gmail attachment retrieval endpoint: [Gmail API attachment reference](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments).
- The Gmail skill uses `google-auth-provider`; its `gmail.read` profile covers the attachment API. No new OAuth scope appears necessary. See Google's [attachment get method](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get).

## User answers and requirements decisions

On 2026-11-20, the user said:

- Accept all file types with no added size limit.
- Save files in one fixed folder.
- Ask before replacing a file with the same name.
- Support one or more attachments.
- On request, summarize or display the attachment, or pass it to another skill such as banking history.

The user approved these choices as scope revision 2, APR-GMAIL-ATTACH-SCOPE-001. The user also confirmed that one request may cover several messages. Display, summary, and handoff are optional actions that run only when the user asks.

Gmail's attachment API returns attachment data and its size, and its `get` method allows the `gmail.readonly` scope. This fits the current provider's Gmail read profile. See [attachment resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments) and [attachment get method](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get).

The user asks for no extra file size limit. Gmail account policy, API behavior, and available disk space can still limit retrieval or saving. Google states that the personal Gmail send limit is 25 MB and that Workspace administrators set receiving limits for work and school accounts. See [Gmail attachment limits](https://support.google.com/mail/answer/6584).

The user approved adding optional display, summary, and skill handoff to BL-017. Gmail must save the selected file first. It can then use a suitable available skill and give it the local path. Gmail must not inspect or summarize the file itself. If no suitable skill is available, Gmail must say so and give the saved path.

The catalog names `banking-financial-history`, but this checkout has no matching skill folder. Its input contract and ability to ingest a saved Gmail path cannot be checked here. Do not claim this handoff works until that skill is available and its instructions are inspected.

## Requirements revision 1 — approved

Status: **Approved as APR-GMAIL-ATTACH-REQ-001 on 2026-11-20.** Approval permits architecture work only.

### Requirements

- **GATT-001 — List message attachments:** Let the user choose one or more messages and show each message's attachment name, type, and size before saving. Keep the message identity with each attachment.
- **GATT-002 — Save selected attachments:** Save one or more attachments from one or more selected messages. When the user asks to save all attachments in the selected messages, save them all. Report the result for each file.
- **GATT-003 — Save folder setting:** Let the user set and change one default save folder. Store the folder path in a config file and reuse it for later requests. The user sets the folder; do not select a hidden or temporary folder by default.
- **GATT-004 — Confirm replacement:** Before replacing an existing file, show the user the target path and ask for confirmation for that file. If the user says no, keep the existing file and report that the new file was skipped. Other files in the same request may continue.
- **GATT-005 — File types and size:** Accept all file types and add no skill-specific size limit. Report retrieval or save failures caused by Gmail, account policy, system limits, or available storage. Do not claim that every message can contain an attachment of any size.
- **GATT-006 — Display:** When the user asks to display a saved attachment, use an available viewer or preview. If the current harness cannot display it, provide the saved path and state that display is not available.
- **GATT-007 — Summary and skill handoff:** When the user asks for a summary or asks to use another skill, save the file first and give its saved path to a suitable available skill. Do not parse or summarize file contents in Gmail. If no suitable skill is available, state this and provide the saved path. The `banking-financial-history` skill is absent from this checkout, so its handoff is not yet verified.
- **GATT-008 — Safe file names and contents:** Keep every saved file inside the configured folder. Treat attachment names and contents as untrusted. Prevent path traversal. Do not execute files. Pass file contents to another skill only when the user asks.
- **GATT-009 — Gmail access:** Use the provider's existing `gmail.read` profile. Stop if the provider reports that the shared sign-in is missing, expired, or unavailable. Do not add a broader Gmail scope for attachment reading.

### Exclusions

- Sending email, changing labels, or changing other Gmail data.
- Opening or running saved attachments automatically.
- Parsing attachment contents in the Gmail script.
- Promising a handoff to a skill that is not available or whose input path is not known.
- Adding a skill-side file size or file type filter.

### Acceptance

- The skill lists attachments across selected messages and can save all attachments when the user asks.
- The skill saves to the user's configured folder and asks before it replaces each existing file.
- The skill supports all file types and adds no size limit of its own.
- Requested display uses an available viewer or returns the saved path with a clear limit.
- Requested summaries and handoffs use a suitable available skill and the saved path. The Gmail script does not parse file contents.
- The skill keeps file writes inside the configured folder, reports per-file results, and does not execute attachments.
- Gmail attachment reading uses the shared provider and the existing `gmail.read` profile.

## Research evidence and limits

- Google's attachment resource has an attachment byte size and encoded body. The `attachments.get` method accepts `gmail.readonly`, which the provider already grants for Gmail reading: [attachment resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments), [attachment get method](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get).
- Personal Gmail has a 25 MB send limit. Workspace administrators set receiving limits for work and school accounts. This does not define a universal receive limit for this skill: [Gmail attachment limits](https://support.google.com/mail/answer/6584).
- The `banking-financial-history` skill appears in the catalog but its directory is absent from this checkout. Its input format and handoff behavior cannot be confirmed here.

## Architecture proposal revision 4 — superseded

Status: **Superseded by approved architecture revision 5.** See [architecture proposal](gmail-attachments-architecture.md).

The user wants one output folder for all skills. The proposal stores its path in one shared `settings.json` file under `Path.home() / ".skillsandagents"`. All file-saving skills use the same `output_directory` key. Each skill carries its own small read/write code, so it can install and run by itself.

For isolated containers, the proposal allows `SKILLSANDAGENTS_CONFIG_DIR` to set the config folder. The container operator must mount that config folder and the chosen output folder as persistent storage. Separate computers do not share these folders by default. The approach uses Python's standard library and adds no package.

The user asked why Python changes are needed if Gmail reads messages through its API. The current `gmail_api.py` reads message content but excludes attachment parts. The user prefers one Python file and notes that `gmail.py` is small. The revised proposal combines the command, Gmail API calls, config, and file saving in `gmail.py`, then removes `gmail_api.py`. This adds no new module.

## Approval and next action

Scope revision 2 is approved as APR-GMAIL-ATTACH-SCOPE-001. Requirements revision 1 is approved as APR-GMAIL-ATTACH-REQ-001. Architecture revision 4 was superseded by revision 5 after BL-034 completed. The user approved revision 5 as APR-GMAIL-ATTACH-ARCH-001 on 2026-11-23. No code changed.

## Architecture revision 5 — approved

BL-034 is Done. Revision 4 depended on Gmail reading and writing the shared settings file itself. The completed provider owns that file and requires clients to call its commands. Architecture revision 5 changes Gmail to call `get_setting` and `set_setting` through its skill instructions for `global.output_directory`, then pass the path to `gmail.py` as data. It keeps the Gmail API and file safety decisions, one `gmail.py` file, the existing `gmail.read` access, and optional handoff. The alternatives and full component/data flow are in [BL-017 architecture](gmail-attachments-architecture.md). The user approved it as APR-GMAIL-ATTACH-ARCH-001 on 2026-11-23. No Gmail code changed.

## Architecture approval and design decision

The user approved architecture revision 5 as APR-GMAIL-ATTACH-ARCH-001 on 2026-11-23. The user chose a generated name for an attachment without a filename: `attachment-<safe-message-id>-<attachment-number>`, with no extension. The user approved solution design revision 1 as APR-GMAIL-ATTACH-DES-001. No code changed.

## Solution design revision 1 — approved

The user approved the design in [BL-017 solution design](gmail-attachments-design.md) as APR-GMAIL-ATTACH-DES-001 on 2026-11-23. It defines the CLI contracts, MIME-part handling, file name rules, output-folder checks, replacement flow, errors, code structures, tests, and client skill instructions. No code changed.

## Implementation plan revision 1 — awaits approval

The implementation plan in [BL-017 plan](gmail-attachments-plan.md) lists the affected files, code steps, tests, reviews, limits, and risks. It excludes the unrelated `test_checks.py` because its `checks.py` module is absent. The user approved plan revision 1 as APR-GMAIL-ATTACH-PLAN-001 on 2026-11-23 and approved coding as APR-GMAIL-ATTACH-CODE-001. Coding is in progress.

## Review and completion

The focused Gmail, auth, and setup tests passed: 86 tests. The first test run exposed a test-fixture issue in the external attachment API check; the fixture was corrected, and the final run passed. Main-chat code, security, and simplification reviews found one low-severity case: a folder at the attachment target is reported as a file conflict, then fails if replacement is approved. No data is overwritten. The user said this is a remote case and asked to ignore it; no code change was made. The README and catalog had earlier user changes; this task preserved them and reviewed only its Gmail edits. Reviews were not independent.

The exact passing command was `uv run --no-project --with google-api-python-client==2.201.0 --with google-auth==2.62.0 --with keyring==25.7.0 --with pytest==9.0.2 pytest -q skills/gmail/tests/test_gmail.py skills/gmail/tests/test_auth.py skills/gmail/tests/test_setup.py`. `git diff --check` passed for tracked files. The separate `test_checks.py` was not run because its `checks.py` module is absent. No live Gmail account was used. The specific banking handoff and viewer behavior remain unverified. BL-017 is Done. No next queue item was selected.
