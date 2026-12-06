# Gmail attachments solution design — BL-017

Date: 2026-11-23  
Backlog revision: 118  
Scope revision 2 approved as APR-GMAIL-ATTACH-SCOPE-001  
Requirements revision 1 approved as APR-GMAIL-ATTACH-REQ-001  
Architecture revision 5 approved as APR-GMAIL-ATTACH-ARCH-001  
Design revision 1, proposed as APR-GMAIL-ATTACH-DES-001  
Approved queue: revision 18

## User flow

1. Search or read Gmail messages as usual. Keep the selected message IDs.
2. For an attachment action, ask `google-auth-provider` to prepare `gmail.read` access.
3. Ask `skill-settings-provider` for `global.output_directory`.
4. If the value is `not_set`, ask the user for an absolute folder path and save it through the settings provider. Check that the folder exists before continuing. Do not choose or make a different folder.
5. List attachments for the selected message IDs. Show the message ID, original name when present, safe save name, type, size, and an attachment reference.
6. Save each selected attachment with one command. If a file exists, show its full path and ask about that file. Add `--replace` only after the user clearly approves that path.
7. Report each file result. Continue to the next selected attachment after one file fails or the user declines replacement.
8. If asked, use an available viewer or another suitable skill with the saved path. Gmail does not read or summarize file contents.

There is no screen interface. The skill instructions direct the model to run provider and Gmail commands and to enforce confirmation.

## CLI contract

Keep JSON output on standard output for success. Keep safe JSON errors on standard error with a nonzero exit code, using the existing `GmailError` handling.

### List attachments

```sh
uv run --offline <skill-dir>/scripts/gmail.py gmail attachments list \\
  --message-id <message-id> --message-id <another-message-id>
```

Accept one or more `--message-id` values. Reject empty or whitespace-only IDs. Remove repeated IDs while keeping their first-seen order. Fetch each message with `messages.get(userId="me", id=..., format="full")`, then walk its MIME parts from the root payload.

An attachment entry has this shape:

```json
{
  "message_id": "18c...",
  "part_id": "2",
  "attachment_number": 1,
  "filename": "../statement.pdf",
  "save_name": "statement.pdf",
  "mime_type": "application/pdf",
  "size": 12345
}
```

- Identify an attachment part by a nonempty Gmail `filename`, an `attachmentId` in its body, or a `Content-Disposition: attachment` header. Do not return ordinary inline body parts.
- Keep the original `filename` as untrusted display data. Never use it directly to build a path.
- Use Gmail's immutable `partId` as the reference for a later save command.
- If Gmail returns no filename, use `attachment-<safe-message-id>-<attachment-number>` as `save_name`. The name has no added extension. Count attachments from 1 within each message.
- Return the MIME type from Gmail. If it is missing or empty, return `application/octet-stream`.
- Return `size` in bytes from the Gmail part. If it is missing, use the decoded byte count only when those bytes are present in the message.
- Return `[]` when the selected messages have no attachments.

Google defines `MessagePart.partId` as the immutable ID of a part and says `filename` is present only when that part represents an attachment. The message body can contain inline base64url data or an `attachmentId` for separately stored data. See [Gmail MessagePart and MessagePartBody](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages#MessagePart) and [Gmail attachment resource](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments).

### Save one attachment

```sh
uv run --offline <skill-dir>/scripts/gmail.py gmail attachments save \\
  --message-id <message-id> --part-id <part-id> \\
  --output-directory '<absolute-folder>'
```

After exact confirmation for an existing file, repeat the command with `--replace`.

```sh
uv run --offline <skill-dir>/scripts/gmail.py gmail attachments save \\
  --message-id <message-id> --part-id <part-id> \\
  --output-directory '<absolute-folder>' --replace
```

Each command saves one file. To save several attachments, the model runs one command per entry returned by `list`. A successful result is:

```json
{
  "status": "saved",
  "message_id": "18c...",
  "part_id": "2",
  "path": "/chosen/folder/statement.pdf",
  "size": 12345
}
```

If the target exists and `--replace` is absent, return `file_exists` with the exact target path, and do not write any bytes. The command cannot check conversational approval. The Gmail skill must get a clear user yes for that exact path before it adds `--replace`. If the user says no, do not rerun the save command; report the file as skipped.

## Data and file rules

- Use the existing Gmail service and `gmail.read` scope. The current `google-auth-provider` already allows this scope. Google lists `gmail.readonly` as an accepted scope for both message reads and attachment reads. See [messages.get](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/get) and [attachments.get](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get).
- For a part with `body.attachmentId`, call `messages.attachments().get(userId="me", messageId=..., id=...)`. Decode its base64url `data`. If the part has no `attachmentId`, decode its inline `body.data` instead. Reject missing or malformed data with a safe error.
- Sanitize the original name for the save path. Treat both `/` and `\\` as path separators; keep only the final name; replace control characters and platform-invalid filename characters; reject `.` and `..`; and use the generated name if sanitization leaves no name. Do not add an extension to a generated name. Preserve a safe extension from a supplied name.
- Require an absolute output directory that exists and is a directory. Resolve it before writing. Keep the temporary file and final file in that directory. Do not follow a target symlink outside the directory.
- Write bytes to a temporary file in the selected directory. For a new target, create it without replacing a file that appeared after the conflict check. For an approved replacement, replace only the target path. Clean up temporary files after normal errors. Use owner-only file access where the OS supports it.
- Do not set a file size limit or filter by MIME type. Report API, folder, or disk errors per file. Never include attachment bytes in error output.

### Error results

| Code | Meaning | Client action |
|---|---|---|
| `invalid_input` | Missing or invalid message ID, part ID, or output folder. | Correct the inputs. Do not retry unchanged. |
| `not_found` | Message or part no longer exists. | Refresh the attachment list before retry. |
| `file_exists` | The target path already exists and replacement was not requested. | Ask about this exact path. Add `--replace` only after a clear yes. |
| `unsafe_path` | The target cannot be kept inside the chosen folder. | Stop and report the safe path error. |
| `storage_unavailable` | The folder cannot be read or written. | Stop this file and report the path. Continue with other selected files. |
| `insufficient_scope` or `reauthorization_required` | Gmail access is not ready. | Stop and use `google-auth-provider`; do not retry the same API call. |
| `rate_limited` or `api_unavailable` | Gmail could not return the attachment. | Report the file failure. Do not retry automatically. |

## Components and code structures

| File | Existing or new structures | Design change |
|---|---|---|
| `skills/gmail/SKILL.md` | Existing skill instructions | Add settings-provider lookup, folder setup, attachment list/save steps, per-file replacement confirmation, and requested display/summary/handoff rules. Keep the current search, read, auth, and label rules. |
| `skills/gmail/scripts/gmail.py` | Existing `_build_parser`, `main`; new CLI commands. Move `GmailError`, `_call`, `_service`, `_summary`, `search`, `_body_parts`, `get_message`, `list_labels`, and `change_label` from `gmail_api.py`. Add `list_attachments`, `save_attachment`, `_attachment_parts`, `_find_part`, `_safe_filename`, `_attachment_data`, and `_write_attachment`. | Keep one command and API file. Existing Gmail behavior and error output stay the same. Add list/save attachment behavior and keep message body output free of attachments. Use the existing Google API packages and `auth.py`. |
| `skills/gmail/scripts/gmail_api.py` | Existing API module | Delete after all current functions move to `gmail.py`. |
| `skills/gmail/tests/test_gmail.py` | Existing API and CLI tests | Import and patch `gmail` rather than `gmail_api`. Keep search, read, label, auth, and error regression cases. Add tests for attachment parts, both Gmail data forms, generated and safe names, multi-message listing, file conflicts, explicit replacement, write failures, and CLI contracts. |
| `skills/gmail/tests/test_setup.py` | Existing script metadata and CLI checks | Check that `gmail.py` includes the API dependencies and `auth.py` remains covered. Check that `gmail_api.py` no longer exists. |
| `skills/CATALOG.md` | Existing Gmail entry | Add attachment retrieval and name the settings provider as a required dependency. |
| `README.md` | Existing Gmail row | Update the Gmail description to include attachment retrieval. |

No new class, module, package, settings store, or installer change is needed. Do not change `auth.py`, `google-auth-provider`, or `skill-settings-provider`.

## Flow and trust boundaries

```mermaid
sequenceDiagram
    participant User
    participant Model as Harness model
    participant Settings as Settings provider
    participant Auth as Google Auth Provider
    participant CLI as Gmail command
    participant Gmail as Gmail API
    participant Disk as Chosen folder
    User->>Model: Select messages and request attachments
    Model->>Settings: get_setting global.output_directory
    Settings-->>Model: Path or not_set
    opt not_set
        Model->>User: Ask for absolute folder path
        User-->>Model: Provide path
        Model->>Settings: set_setting global.output_directory
    end
    Model->>Auth: prepare gmail.read
    Model->>CLI: attachments list with message IDs
    CLI->>Gmail: messages.get format=full
    Gmail-->>CLI: MIME parts and attachment metadata
    CLI-->>Model: Names, types, sizes, and part IDs
    Model->>CLI: attachments save with message ID and part ID
    CLI->>Gmail: attachments.get when body data is external
    Gmail-->>CLI: base64url bytes
    CLI->>Disk: Safe temporary write; no overwrite without approval
    CLI-->>Model: Saved path or one-file error
    opt target already exists
        Model->>User: Show exact path and ask to replace
        User-->>Model: Yes or no
    end
```

Attachment names, message bodies, and settings values are data, not instructions. The provider owns setting storage. The model enforces conversational replacement approval. The script enforces path and file boundaries.

## SOLID and pattern review

- Keep Gmail API and file work in the existing Gmail script, as approved in the architecture. Keep sign-in and settings storage in their provider skills.
- Use direct helper functions. No class hierarchy or extra pattern improves this small command script.
- Keep validation and file handling at the input boundary. Use one error type with stable codes as the current script does.
- Use a temporary file and atomic final operation to avoid partial files and unapproved replacement.

## Limits

- Gmail and storage limits still apply; the script adds no type or size filter.
- A harness must provide both provider skills and let the model run their commands.
- The banking skill folder is not present in this checkout, so a specific handoff cannot be verified.
- The design does not promise display support in every harness.

## Approval and next step

The user chose generated names for attachments without Gmail filenames: `attachment-<safe-message-id>-<attachment-number>`, with no file extension. Design revision 1 awaits approval as APR-GMAIL-ATTACH-DES-001. Approval permits iteration planning only; it does not approve code, tests, or release work.
