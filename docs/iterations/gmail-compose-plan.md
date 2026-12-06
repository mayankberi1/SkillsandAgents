# Gmail message writing implementation plan — BL-019

Date: 2026-11-29  
Backlog revision: 154  
Scope revision: 1, approved under queue revision 18  
Requirements: revision 1, approved as APR-GMAIL-WRITE-REQ-001 on 2026-11-25  
Architecture: revision 1, approved as APR-GMAIL-WRITE-ARCH-001 on 2026-11-29  
Design: revision 2, approved as APR-GMAIL-WRITE-DES-002 on 2026-11-29  
Plan: revision 1, approved as APR-GMAIL-WRITE-PLAN-001 on 2026-11-29  
Execution mode: queue  
Active item: BL-019, rank 20, coding

## Goal

Add new Gmail drafts, replies, reply-all, forwards, and one-at-a-time sending after clear user confirmation. Keep all Gmail code in the existing `gmail.py` script. Preserve existing search, read, label, archive, star, attachment, and sign-in behavior.

## Confirmed choices

- Use the existing `label_change` profile (`gmail.modify`). Do not add a profile or change provider code.
- Use plain text. Do not add HTML, attachments, saved-draft lookup, or automatic signatures.
- Include the source text below reply text.
- Preview the exact To, Cc, Bcc, subject, and body before sending.
- Send one message after the user confirms that preview. Do not retry an uncertain send.
- No delivery choices remain open.

## Delivery steps

| Step | Goal | Files | Work |
|---|---|---|---|
| 1 | Add message operations | `skills/gmail/scripts/gmail.py`, `skills/gmail/tests/test_gmail.py` | Add four functions: `prepare_message`, `_build_raw_message`, `create_draft`, and `send_message`. Add the compose command group. Read the account address for From and reply-all self-exclusion. Keep source loading, recipient defaults, and uncertain-send checks inside the related functions. Add mocked tests for validation, recipient rules, reply and forward content, threading, draft creation, one send, and uncertain results. |
| 2 | Explain use and permission | `skills/gmail/SKILL.md`, `skills/gmail/references/setup.md`, `skills/google-auth-provider/SKILL.md`, `skills/CATALOG.md`, `README.md` | Add the conversational preview and confirmation flow. Explain that Gmail uses the existing `label_change` profile for draft and send actions. Update Gmail capability summaries. Do not change provider code or permission scopes. |
| 3 | Reconcile records and review | Approved files and BL-019 records | Run the planned checks. Review code, security, and simplification. Update the backlog and lifecycle record with exact results. |

Steps 1 and 2 form one implementation iteration. Step 1 checks the API behavior. Step 2 makes the new commands usable and documents the permission. Step 3 follows both steps.

## Acceptance checks

- A valid request creates a new draft or sends one message through the Gmail API.
- A send requires the user to confirm the exact From, recipients, subject, and body shown. Any edit needs a new preview and confirmation.
- Replies and reply-all stay in the source thread. Reply-all includes only visible source recipients and excludes the account owner and source Bcc.
- Forwards start a new thread and include source plain text only.
- All messages use plain text and support To, Cc, and Bcc. The code rejects invalid or empty recipient sets.
- The script does not list, edit, or send saved drafts and does not add attachments, HTML, or signatures.
- An unclear send result triggers one Sent check when possible. The script never retries the send.
- Errors do not expose message bodies, Bcc values, OAuth values, or raw API responses.
- Existing Gmail search, read, organization, and attachment checks remain green.

## Checks after coding

Run the focused Gmail test set with the script's pinned packages. Keep Gmail API calls mocked; do not send real email or use a live account.

```sh
uv run --no-project \
  --with google-api-python-client==2.201.0 \
  --with google-auth==2.62.0 \
  --with keyring==25.7.0 \
  --with pytest==9.0.2 \
  pytest -q skills/gmail/tests/test_gmail.py
```

Then run `git diff --check`. After coding, run code review, security review, and simplification review on all changed files. These reviews run in the main chat and are not independent.

## Baseline and limits

- Existing primary code is `skills/gmail/scripts/gmail.py`; no new Python file or package is planned.
- Existing Gmail tests are in `skills/gmail/tests/test_gmail.py`.
- `README.md`, `skills/CATALOG.md`, and Gmail skill files have uncommitted changes from earlier Gmail work. Preserve those changes and update only the relevant capability text.
- No live Gmail account is available for verification. The plan covers local mocked API behavior only.
- Coding is approved. Limit work to the files and behavior in this plan.

## Approval and next action

The user approved this plan revision 1 as **APR-GMAIL-WRITE-PLAN-001** on 2026-11-29. The user approved coding as **APR-GMAIL-WRITE-CODE-001** on 2026-11-29. Coding is complete. The approved Gmail tests pass. The Python-version review follow-up is complete.
