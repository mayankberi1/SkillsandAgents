# Shared settings provider requirements — BL-034

Date: 2026-11-21  
Backlog revision: 111  
Scope revision: 1, approved as APR-SETTINGS-SCOPE-001  
Requirements: revision 2, approved as APR-SETTINGS-REQ-002  
Approved queue: revision 18

## Goal

Let skills save and retrieve shared, non-secret text settings through one settings provider.

## Requirements

- **SSP-001 — Save a setting:** Let a client skill save a non-secret text value under a named key. Reject an empty key. Return a clear success result or a safe error.
- **SSP-002 — Get a setting:** Let a client skill retrieve a value by its exact key. If the settings file does not exist, create it with an empty settings map, then return `not_set`. Return the exact saved value when one exists. Do not choose a default.
- **SSP-003 — Use namespaced keys:** Use keys that include an owner or purpose, such as `global.output_directory` or `gmail.signature`. A skill must not overwrite another key when it updates its own value.
- **SSP-004 — Share the output folder:** Use `global.output_directory` as the one folder setting for file-saving skills. A change made through one skill must be available to other skills that use the provider in the same user environment.
- **SSP-005 — Ask before first use:** If a skill needs `global.output_directory` and the provider returns `not_set`, the skill must ask the user for a folder path. It must save the user's chosen path through the provider before it saves a file. It must not choose a folder on the user's behalf.
- **SSP-006 — Call through skill instructions:** Client skills must call the provider's documented commands through their instructions. They must not import or copy the provider's settings code. The provider must return a result that the client skill can pass to its own script.
- **SSP-007 — Require the provider:** If a client skill needs a saved setting but cannot find or run the provider, it must stop and explain that the provider is required. It must not create a second settings store.
- **SSP-008 — Keep secrets out:** Store non-secret settings only. Do not store passwords, OAuth tokens, client secrets, or other credentials. The Google Auth Provider continues to own Google credentials in the OS keyring.
- **SSP-009 — Create the settings file:** If the settings file does not exist, create its parent folder as needed, then create the file with the approved JSON schema. If the provider cannot create the folder or file, or cannot read or write it, return a safe error. If the file exists but has invalid JSON or schema, return a safe error. Do not silently use a different file or storage method.
- **SSP-010 — Work across harnesses:** Skills that run as the same OS user and can access the same settings folder must read the same settings. An isolated container needs a persistent mount for the settings folder. A separate computer does not share settings unless the user or operator provides shared storage.

## Exclusions

- Storing credentials or secrets.
- Importing provider code into client skills.
- Automatically selecting or creating an output folder without the user's choice.
- Cloud sync between computers.
- Listing, deleting, or editing settings through separate functions unless the user requests them.

## Acceptance

- After a skill saves `global.output_directory`, another skill can retrieve the same value through the provider.
- A value saved under one key does not change a different key.
- A missing output folder setting causes the client skill to ask the user for a path before it saves a file.
- On first read, the provider creates the settings file and returns `not_set` for an absent key. If the provider cannot create the file, it returns a safe error.
- If the provider is missing or storage fails, the client skill stops and reports the problem. It does not use a private copy of the settings code or another store.
- No credential value is stored in the settings file.
- Two harnesses that can access the same user settings folder return the same value. The skill does not promise shared settings when a harness uses a separate or temporary folder.

## Open design points

- Define the command arguments and JSON results for `get_setting` and `set_setting`.
- Define how client skills locate and run the provider in each harness.
- Define the lock timeout and safe error results.

## Approval and next step

The user clarified first-use behavior on 2026-11-21: create the settings file when it is missing and return an error if creation fails. The user approved requirements revision 2 as APR-SETTINGS-REQ-002 on 2026-11-21. This does not approve code, dependency installation, tests, or release work.
