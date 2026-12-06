# Gmail attachments architecture — BL-017

Date: 2026-11-21  
Backlog revision: 116  
Scope: revision 2, approved as APR-GMAIL-ATTACH-SCOPE-001  
Requirements: revision 1, approved as APR-GMAIL-ATTACH-REQ-001  
Approved queue: revision 18  
Dependency: BL-034, shared settings provider, Done  
Architecture: revision 5, approved as APR-GMAIL-ATTACH-ARCH-001

## Goal

Let the user find and save one or more Gmail attachments, then show, summarize, or pass saved files to another skill when asked.

## Decision proposal

Use the approved `skill-settings-provider` for the shared output folder. The Gmail skill instructions ask the model to run the provider's `get_setting` and `set_setting` commands with key `global.output_directory`. The model passes the returned folder path to Gmail's command as data. Gmail does not read or write the settings file itself.

Keep Gmail API work in `skills/gmail/scripts/gmail.py`. Move the current API functions from `gmail_api.py` into that file, then remove `gmail_api.py`. The Gmail script owns Gmail attachment listing and retrieval, safe file names, file saving, and per-file results. Keep Google sign-in in `google-auth-provider` and use its current `gmail.read` profile.

### Alternatives

| Option | Benefits | Costs and failure cases |
|---|---|---|
| Ask the model to use `skill-settings-provider`, then pass the value to Gmail | One owner for the file path, JSON, locking, and permissions. Other skills use the same value. This follows approved BL-034. | The harness must load both skills and let the model run both commands. A copied Gmail skill without the settings provider cannot use saved settings. |
| Let Gmail read and write `settings.json` itself | No provider command step when Gmail runs. | Duplicates storage rules, lets Gmail change provider-owned data, and breaks approved BL-034's client contract. |
| Import shared provider code into Gmail | Direct function calls from one Python process. | Skills install as separate folders. Imports couple Gmail to provider internals and do not follow the approved skill-command interface. |

Recommend the first option. It uses the existing provider contract and keeps settings ownership in one skill.

## Components and responsibilities

- `skills/gmail/SKILL.md`: guide the model through provider lookup, asking for a folder when `global.output_directory` is `not_set`, saving the chosen value, and passing it to Gmail. Define replacement confirmation and optional viewer or skill handoff.
- `skills/skill-settings-provider/SKILL.md` and its command: own settings storage and return the shared folder value. BL-034 is Done; do not change it in BL-017.
- `skills/gmail/scripts/gmail.py`: keep current Gmail search, read, and label behavior; add attachment list and save commands; accept the output folder as command data; preserve attachment bytes; report each result.
- `skills/gmail/scripts/gmail_api.py`: remove after its functions move into `gmail.py`.
- Gmail tests: cover attachment lookup, byte decode, path safety, conflicts, replacement confirmation flag, and per-file errors, while keeping existing Gmail behavior covered.
- `google-auth-provider`: continue to provide shared credentials. No changes or new OAuth scope are needed; attachment reads use the current `gmail.read` permission.

No extra settings library or package is needed in Gmail. Use its existing Google API packages and the Python standard library for paths, temporary files, and file replacement.

## Data flow

```mermaid
sequenceDiagram
    participant User
    participant Model as Harness model
    participant Gmail as Gmail skill and command
    participant Settings as Settings provider
    participant Auth as Google Auth Provider
    participant API as Gmail API
    participant Folder as User output folder
    User->>Model: Ask to list or save attachments
    Model->>Settings: get_setting global.output_directory
    Settings-->>Model: Value or not_set
    opt Value is not_set
        Model->>User: Ask for output folder
        User-->>Model: Give folder path
        Model->>Settings: set_setting global.output_directory
        Settings-->>Model: saved
    end
    Model->>Auth: prepare gmail.read access
    Auth-->>Model: ready status
    Model->>Gmail: Run command with folder path as data
    Gmail->>API: List or retrieve selected attachment
    API-->>Gmail: Metadata and encoded attachment bytes
    Gmail->>Folder: Save safely; replace only after exact confirmation
    Gmail-->>Model: Per-file results and saved paths
    opt User asks for display, summary, or handoff
        Model->>Model: Use an available viewer or skill with the saved path
    end
```

## File and replacement rules

- Require an absolute output folder from `global.output_directory`. If it is missing, ask the user and save their answer through the settings provider. If the provider is missing or returns an error, stop.
- Check that the folder exists and is a directory. Do not create a different output folder or fall back to a temporary folder.
- Treat Gmail attachment names and bytes as untrusted. Reduce names to a safe file name, keep writes inside the selected folder, and never execute attachments.
- List attachment name, type, and size for each selected message before save. Retain the message identity with each attachment.
- Fetch bytes through Gmail's attachment API. Decode them without changing bytes. Do not filter file types or add a file size limit.
- If a target exists, return the exact path as a conflict. The skill asks the user about each target. Only after a clear yes may it run the save command with an explicit replace choice.
- Save to a temporary file inside the output folder, then replace the target only after approval. Report success or failure for every file; continue after a declined replacement or per-file error.
- Save the file before display, summary, or handoff. The model uses an available viewer or suitable skill. Gmail does not parse attachment contents. If none is available, return the saved path and state the limit.
- Keep attachment data and message content private. Do not put message content or credentials in the settings file. Keep Google credentials in the OS keyring.

## Impacted files

- Change: `skills/gmail/SKILL.md`.
- Change: `skills/gmail/scripts/gmail.py`.
- Remove after migration: `skills/gmail/scripts/gmail_api.py`.
- Change: Gmail tests under `skills/gmail/tests/`.
- No change: `skills/skill-settings-provider/` and `skills/google-auth-provider/`.
- No installer changes.

## Limits and risks

- Gmail requires the settings provider and Gmail access skills to be available to the harness. The repository installs all skills together, but a user who copies Gmail alone must also install both providers.
- The model passes the folder path between commands. The command must treat it as data, not as shell instructions.
- Harness permissions may prevent writes to the selected folder. Report the error; do not save elsewhere.
- Gmail, account policy, and available storage can limit attachment retrieval or saving even though Gmail adds no file type or size filter.
- The `banking-financial-history` skill folder is absent from this checkout. Its ability to accept a saved path cannot be checked here. Offer a handoff only when a suitable skill is available.
- This design does not promise shared files between computers or temporary containers without persistent shared storage.

## History and approval

Architecture revision 4 proposed Gmail-owned access to the shared settings file. BL-034 is now complete and requires client skills to use its commands instead. Revision 5 replaces that part with the approved provider contract. It keeps the Gmail API, file safety, confirmation, and handoff decisions from revision 4.

The user approved architecture revision 5 as APR-GMAIL-ATTACH-ARCH-001 on 2026-11-23. Approval permits solution design only. It does not approve code, tests, or release work.
