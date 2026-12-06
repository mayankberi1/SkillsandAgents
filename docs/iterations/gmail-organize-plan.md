# Gmail message organization iteration plan — BL-018

Date: 2026-11-24  
Backlog revision: 140
Scope revision: 1  
Requirements revision: 4, approved as APR-GMAIL-ORG-REQ-004  
Architecture revision: 3, approved as APR-GMAIL-ORG-ARCH-002  
Design revision: 2, approved as APR-GMAIL-ORG-DES-002  
Iteration plan: revision 1, approved as APR-GMAIL-ORG-PLAN-001 on 2026-11-24

## Goal

Implement the approved Gmail message search, read, and group-change functions. Keep `search(query)` as the only message function that accepts a query. Pass ID arrays to every other message function.

## Decisions already approved

- Use Gmail query syntax in `search(query)` and return only a message ID array.
- Stop with no partial result if more than 500 messages match.
- Use `get_messages(message_ids)` for reads and Gmail HTTP batch requests of 50 or fewer inner calls.
- Use `messages.batchModify` for label, archive, and star changes, with up to 1,000 IDs per request.
- Ask once for the full group, then use the same ID array. Do not ask once per message.
- Keep existing Google sign-in profiles and scopes. Use `gmail.read` for search/read and `label_change` (`gmail.modify`) for changes.
- Do not add packages, scripts, installers, databases, or settings.

## Work increments

### 1. Search and read ID arrays

Files:

- `skills/gmail/scripts/gmail.py`
- `skills/gmail/tests/test_gmail.py`

Changes:

- Change `search` to return only `list[str]` IDs. Remove the public limit option or keep any limit internal so a query cannot return a silent partial array.
- Stop when a next page exists after 500 IDs. Return a safe `too_many_matches` error and no partial IDs.
- Remove the local single-message `get_message` function. Add `get_messages(message_ids)` that uses Gmail HTTP batch requests for `messages.get`.
- Keep one result per input ID and preserve input order. Continue after one inner read error and report a safe per-ID result.
- Change the `get` CLI command to accept repeated `--message-id` values only. Do not accept `--query` on `get`.

### 2. Bulk message changes

Files:

- `skills/gmail/scripts/gmail.py`
- `skills/gmail/tests/test_gmail.py`
- `skills/gmail/tests/test_auth.py`

Changes:

- Remove the local single-message `change_label` function.
- Add `change_labels(message_ids, label_id, action)`, `archive_messages(message_ids)`, and `set_star(message_ids, starred)`.
- Use `messages.batchModify` for each action. Split ID arrays into groups of no more than 1,000 after one collective confirmation.
- Validate IDs, label IDs, supported system labels, and operation values before making API calls.
- After a failed or uncertain batch, use HTTP batch reads to inspect the requested label state. Do not retry automatically. Report each ID as successful, not applied, or unknown.
- Add `archive` and `flag star|unstar` CLI commands. Make all message change commands accept repeated IDs only.
- Preserve the read-only token boundary. Changes must require the existing `gmail.modify` scope.

### 3. Update skill instructions and catalogs

Files:

- `skills/gmail/SKILL.md`
- `skills/gmail/references/gmail-search-syntax.md`
- `skills/google-auth-provider/SKILL.md`
- `skills/CATALOG.md`
- `README.md`

Changes:

- Direct the model to call `search(query)` first for query-based work, count the returned IDs, and pass the exact array to the requested function.
- For changes, show one group summary with the action and count, then ask once for confirmation. Use the fixed IDs after approval. Do not act on an incomplete or over-500 search.
- Keep the existing attachment and setup instructions. Do not change Gmail authentication code.
- Update the auth provider's `label_change` description for group label, archive, and star changes; do not change its profile or scope.
- Update the search reference, catalog, and README to describe ID-array search and group actions.

## Checks

Run the focused Gmail and auth checks after coding:

```sh
uv run --no-project --with google-api-python-client==2.201.0 --with google-auth==2.62.0 --with keyring==25.7.0 --with pytest==9.0.2 pytest -q skills/gmail/tests/test_gmail.py skills/gmail/tests/test_auth.py skills/gmail/tests/test_setup.py
```

Also run `git diff --check` for changed tracked files. Test batch reads, 500-ID search behavior, 1,000-ID write chunks, partial batch errors, uncertain-result verification, and collective confirmation instructions with local test doubles. Do not use a live Gmail account.

The separate `skills/gmail/tests/test_checks.py` imports a missing `checks.py` module. It is outside this scope and is not part of the focused command.

After coding, complete the workflow's code, security, and simplification reviews. Reviewers are the main chat, so they are not independent. Reconcile README, catalog, skill instructions, tests, and this plan with the final code. Do not install the skill, change credentials, commit, or release it.

## Risks and limits

- The `search` result changes from message summaries to an ID array. Existing command consumers may need to adapt.
- The `get` result changes to a group result with one entry per ID.
- Google HTTP batch reduces network requests for reads, not Gmail API operation counts.
- `messages.batchModify` returns an empty success body. On an error, read current labels before reporting final state.
- A direct ID array above 1,000 creates more than one write request. One confirmation covers the full array; results can be partial.
- A Gmail API error, permission limit, rate limit, or harness limit can stop a request. Report safe errors and do not retry uncertain writes automatically.

## Approval

The user approved iteration plan revision 1 as **APR-GMAIL-ORG-PLAN-001** on 2026-11-24 and coding as **APR-GMAIL-ORG-CODE-001** on 2026-11-24. The user approved the setup reference follow-up, recorded as **APR-GMAIL-ORG-DOC-001**, on 2026-11-25. Coding, reviews, and checks are complete. The focused checks pass: 90 passed.
