# Gmail message writing lifecycle — BL-019

Date: 2026-11-29  
Backlog revision: 157
Approved queue: revision 18  
Execution mode: queue  
Active item: BL-020, rank 21, requirements. BL-019, rank 20, Done.

## Selection

BL-018 is complete. Queue revision 18 made BL-019 the highest-ranked approved unfinished item with no incomplete dependency. `/next` selected BL-019 for requirements. After BL-019 completion, `/next` selected BL-020, the next eligible item, at requirements. BL-020's requirements are not approved.

## Confirmed decisions

- Create new drafts, replies, reply-all messages, and forwards.
- Support To, Cc, and Bcc recipients.
- Use plain text only. Exclude HTML.
- Send one email at a time, only after the user confirms its recipients and content.
- Exclude outgoing attachments, including files from forwarded messages.
- Do not find or send a previously saved draft.
- Do not add a saved Gmail signature automatically.
- Include the source text below the new text in replies.

## Requirements

Requirements revision 1 is saved in [BL-019 requirements](gmail-compose-requirements.md). It covers drafting, reply, reply-all, forwarding, recipient checks, one-message confirmation, plain text, shared authorization, and uncertain send outcomes. The user approved it as **APR-GMAIL-WRITE-REQ-001** on 2026-11-25.

## Architecture proposal

Architecture revision 1 is saved in [BL-019 architecture](gmail-compose-architecture.md). The user chose the existing `label_change` profile and direct send after confirmation. The user approved it as **APR-GMAIL-WRITE-ARCH-001** on 2026-11-29.

## Design

Design revision 1 was replaced before approval after the user asked whether all functions were needed. Design revision 2 is saved in [BL-019 design](gmail-compose-design.md). It uses four functions in `gmail.py`: prepare a message, build its Gmail content, create a draft, and send one confirmed message. Source loading, recipient defaults, and uncertain-send checks stay inside the related function. The user approved it as **APR-GMAIL-WRITE-DES-002** on 2026-11-29.

## Iteration plan

Plan revision 1 is saved in [BL-019 plan](gmail-compose-plan.md). It covers the four functions, the compose commands, mocked Gmail checks, skill instructions, and capability records. The user approved it as **APR-GMAIL-WRITE-PLAN-001** on 2026-11-29.

## Coding

The user approved coding as **APR-GMAIL-WRITE-CODE-001** on 2026-11-29. The implementation follows the approved file list in [BL-019 plan](gmail-compose-plan.md). It adds the four approved functions and the compose commands in the existing Gmail script. No new dependency or file was added for the implementation.

## Checks and reviews

- The approved focused Gmail test command passed again: `uv run --no-project --with google-api-python-client==2.201.0 --with google-auth==2.62.0 --with keyring==25.7.0 --with pytest==9.0.2 pytest -q skills/gmail/tests/test_gmail.py` — 96 tests passed. Earlier runs found six failures from variable shadowing and one test collection error from indentation. The code and indentation were corrected before the passing runs.
- Main-chat code review found one compatibility issue. Python added the strict email address checks in version 3.12.6: [Python 3.12 email utilities](https://docs.python.org/3.12/library/email.utils.html). After the user asked the coordinator to choose, both script metadata blocks now require Python 3.12.6 or later. The main-chat follow-up review found no further issue.
- Main-chat security review found no material issue in the current files. Email content remains untrusted; the script does not log body text, Bcc values, credentials, or raw Gmail errors. No automated security scan ran. The main chat performed this review; it was not independent.
- Main-chat simplification review found no extra functions, dependencies, or layers beyond the four approved functions. The main chat performed this review; it was not independent.
- Previous-commit comparison: compared the current Gmail script, tests, skill instructions, and setup reference with commit `c4a2371` at their earlier `skills/google-workspace/` paths. The previous commit has no compose functions, commands, or tests. Current compose changes match the approved BL-019 design and plan. The complete diff also contains the previously approved Gmail rename, attachment, and organization work. The Google auth provider file did not exist in that commit; its current Gmail permission text matches the approved provider record.
- `git diff --check` passed after the code change. A final run after this record update is recorded below.

| File | Review result |
|---|---|
| `skills/gmail/scripts/gmail.py` | Compared with the previous commit. Compose code is new and matches the approved design. Python minimum matches strict email checks. No body, Bcc, credential, or raw API error logging found in the reviewed paths. |
| `skills/gmail/tests/test_gmail.py` | Compared with the previous commit. Compose tests are new and cover the approved paths and errors. Python minimum matches the Gmail script. |
| `skills/gmail/SKILL.md` | Pass for the current write flow. It requires a full preview and clear confirmation before send, and treats email as untrusted. |
| `skills/gmail/references/setup.md` | Pass for the current permission description. |
| `skills/google-auth-provider/SKILL.md` | Current Gmail permission text matches the approved provider record. Provider code and scopes did not change. |
| `skills/CATALOG.md` and `README.md` | Pass for the current Gmail capability summary. |
| `docs/product-backlog.md` and this lifecycle record | Updated with the previous-commit comparison and BL-020 selection. |

## Evidence

- User request, 2026-11-17; answers on 2026-11-25.
- [Gmail draft guide](https://developers.google.com/workspace/gmail/api/guides/drafts).
- [Gmail thread guide](https://developers.google.com/workspace/gmail/api/guides/threads).
- [Gmail sending guide](https://developers.google.com/workspace/gmail/api/guides/sending).
- [Gmail send method](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/send).
- [Gmail scope guide](https://developers.google.com/workspace/gmail/api/auth/scopes).

`git diff --check` passed after the record update. Requirements, architecture revision 1, design revision 2, and plan revision 1 are approved. Coding, tests, reviews, and the previous-commit comparison are complete under APR-GMAIL-WRITE-CODE-001. BL-019 is Done. The user chose no automatic Gmail signature and quoted source text in replies on 2026-11-29. `/next` selected BL-020 at requirements. Its requirements are not approved.
