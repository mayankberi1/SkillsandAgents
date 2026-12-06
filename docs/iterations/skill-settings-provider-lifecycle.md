# Shared settings provider lifecycle — BL-034

Date: 2026-11-21  
Backlog revision: 115; scope revision 1 approved as APR-SETTINGS-SCOPE-001  
Requirements revisions 1 and 2 approved as APR-SETTINGS-REQ-001 and APR-SETTINGS-REQ-002  
Architecture revision 1 approved as APR-SETTINGS-ARCH-001  
Design revision 1 approved as APR-SETTINGS-DES-001  
Approved queue: revision 18  
Execution mode: queue  
Active item: BL-034, rank 17, Done  
BL-017: paused at rank 18, architecture

## User request

Build a simple settings skill. Other skills must be able to save and retrieve settings through it. The user wants one output folder for all skills and does not want each skill to repeat the storage logic.

## Proposed outcome

Create a `skill-settings-provider` skill with code that stores and returns shared, non-secret settings. Other skills call its functions through their skill instructions. The provider owns the settings file path, format, validation, and read/write behavior.

## Approved scope revision 1

- Provide `set_setting` and `get_setting` functions for non-secret string values.
- Use namespaced keys so each skill can save its own values.
- Provide a shared `global.output_directory` value for one output folder across skills.
- Let other skills call the provider's command through their instructions. For example, a file skill asks the model to run `get_setting` for `global.output_directory`, then passes the returned path to its own script.
- If the provider is missing or cannot read the setting, stop and explain the problem. Do not copy the settings code into the client skill.
- Keep credentials out of this provider. The Google Auth Provider continues to own Google credentials.

Status: **Approved as APR-SETTINGS-SCOPE-001 on 2026-11-21.**

## Confirmed direction

- Use one output folder across file-saving skills.
- Keep settings storage logic in one provider skill.
- Other skills must be able to ask the provider to save and return values.
- The user agreed to pause BL-017 and prioritize BL-034 before it.

## Requirements revision 1 — approved

Requirements SSP-001–SSP-010 are in [BL-034 requirements](skill-settings-provider-requirements.md). The proposal keeps values as non-secret strings, uses namespaced keys, and has client skills call provider commands through their instructions. It also defines first-use, missing-provider, storage-error, and cross-harness behavior.

Requirements revision 1 was approved as APR-SETTINGS-REQ-001 on 2026-11-21.

## Requirements revision 2 — approved

The user clarified that the provider must create the settings file if it does not exist. If it cannot create the file, it must return an error. Requirements revision 2 changes SSP-002 and SSP-009 to record that behavior. The user approved requirements revision 2 as APR-SETTINGS-REQ-002 on 2026-11-21.

## Architecture proposal revision 1

Status: **Approved as APR-SETTINGS-ARCH-001 on 2026-11-21.** See [BL-034 architecture](skill-settings-provider-architecture.md).

The user chose one fixed settings folder under the user home folder and a readable JSON file. The approved architecture uses `Path.home() / ".skillsandagents" / "settings.json"` by default and `SKILLSANDAGENTS_CONFIG_DIR` for a container or managed harness. It proposes `filelock` to prevent concurrent skill processes from losing updates. This adds one package to the provider script; no package was installed.

## Solution design proposal revision 1

Status: **Approved as APR-SETTINGS-DES-001 on 2026-11-21.** See [BL-034 design](skill-settings-provider-design.md).

## Queue state and next action

The user agreed to pause BL-017 and prioritize BL-034 first. The user approved BL-034 scope revision 1 as APR-SETTINGS-SCOPE-001, requirements revisions 1 and 2 as APR-SETTINGS-REQ-001 and APR-SETTINGS-REQ-002, architecture revision 1 as APR-SETTINGS-ARCH-001, and design revision 1 as APR-SETTINGS-DES-001. Approved queue revision 18 puts BL-034 at rank 17 and moves BL-017 to rank 18. The user approved iteration plan revision 1 as APR-SETTINGS-PLAN-001 on 2026-11-21. Coding and reviews are complete; 17 tests passed.

## Iteration plan revision 1

The user approved plan revision 1 as APR-SETTINGS-PLAN-001 on 2026-11-21. Coding and reviews are complete. The user later asked for tests; 17 tests passed.

## Coding and review checkpoint

The provider skill, script, catalog entry, and README entry are complete. The main chat reviewed the source and skill instructions against the approved design. The code review found no scope or design mismatch. The security review found no secret storage; set and error results do not show values, while get returns the requested value by design. New settings files use owner-only permissions where the OS supports them. The simplification review found no unnecessary layers. `git diff --check` passed for changed tracked files; the new skill files have no trailing whitespace. After the user asked for tests, the main chat added `tests/test_settings_provider.py` with PEP 723 metadata and ran `uv run --no-project --with filelock==4.2.12 --with pytest==9.0.2 pytest -q skills/skill-settings-provider/tests/test_settings_provider.py`. Result: 17 passed in 0.09 seconds. The suite checked file permissions on this OS. The offline run first stopped because the pinned packages were not cached. A run through the project environment first hit the existing `pyproject.toml` build error; `--no-project` avoided that unrelated build path. Code review, security review, and simplification review were completed by the main chat. BL-034 is Done.
