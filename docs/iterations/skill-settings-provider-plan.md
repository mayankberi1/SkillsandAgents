# Shared settings provider iteration plan — BL-034

Date: 2026-11-21  
Backlog revision: 112  
Scope revision 1 approved as APR-SETTINGS-SCOPE-001  
Requirements revision 2 approved as APR-SETTINGS-REQ-002  
Architecture revision 1 approved as APR-SETTINGS-ARCH-001  
Design revision 1 approved as APR-SETTINGS-DES-001  
Plan revision 1, approved as APR-SETTINGS-PLAN-001  
Approved queue: revision 18

## Goal

Create the shared settings provider skill and its command script. Add the skill to the project catalog and README. Keep settings in the approved JSON file path and let other skills use the provider commands through their instructions.

## Delivery steps

| Step | Goal | Files | Work |
|---|---|---|---|
| 1 | Add the provider instructions | `skills/skill-settings-provider/SKILL.md` | Add the skill name and description, setup needs, command forms, key rules, safe use rules, error behavior, and client skill contract. |
| 2 | Add the settings command | `skills/skill-settings-provider/scripts/settings_provider.py` | Add PEP 723 metadata for Python 3.12+ and pinned `filelock`; implement the CLI, first-use creation, JSON validation, key validation, locking, safe atomic updates, permissions, and documented JSON results. |
| 3 | List the skill | `skills/CATALOG.md`, `README.md` | Add the provider and state that client skills need it. Do not change installers. |
| 4 | Review and reconcile records | The files above and BL-034 records | Review changes against approved requirements/design; record security and code review findings; update backlog and lifecycle status with evidence. |

Steps 1 and 2 form one deliverable because the instructions depend on the command contract. Step 3 follows them. Step 4 follows implementation.

## Acceptance points

- `get_setting` and `set_setting` accept only valid namespaced keys and text values.
- A first read creates the settings folder and file; a missing key returns `not_set`.
- A write preserves other valid keys and does not print the value.
- Invalid JSON or schema is not replaced. Errors use JSON on stderr and a nonzero exit code.
- Reads and writes use the shared lock and safe file replacement described in the approved design.
- The default path and `SKILLSANDAGENTS_CONFIG_DIR` behavior match the approved design.
- The skill tells client skills to use this provider and not to read or write the settings file directly.
- The README and catalog list the provider.

## Checks and review

- No test files will be added and no tests will be run in this iteration unless the user asks for tests or verification.
- Review the code and skill instructions against requirements SSP-001–SSP-010 and the approved design.
- Run the required security review and code review before recording completion.
- Do not claim runtime behavior as verified without runtime evidence.

## Risks and limits

- The host harness must let the model run the installed provider script and read its output.
- A container needs a persistent mount if settings must survive container replacement.
- Lock behavior on a network file system remains dependent on that file system.
- The settings file stores non-secret values only.

## Approval and next action

The user approved plan revision 1 as APR-SETTINGS-PLAN-001 on 2026-11-21. Coding is complete. Reviews are complete. The user later asked for tests. Seventeen tests passed. This approval does not approve release or installation into a user harness.
