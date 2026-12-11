# Generic MCP client lifecycle — BL-053

## Restart revision 1 · 2026-12-08

- **Request:** The user directed: "Start working on BL-053". The coordinator asked whether the restart reuses the previously approved revisions or re-examines requirements from scratch. The user chose "Reuse the approved revisions".
- **Approved basis for the restart:** scope revision 3 (`APR-MCP-BL-003`), requirements revision 3 (`APR-MCP-REQ-005`), architecture revision 3 option C (`APR-MCP-ARCH-005`, FastMCP client with OS keyring storage), solution design revision 3 (`APR-MCP-DES-005`) with interaction design revision 1, and implementation plan revision 3 (`APR-MCP-IMPL-005`). The standing no-adapter preference stands.
- **Baseline:** local `main` at `7382fe4` in `/home/mayank/PycharmProjects/SkillsandAgents`. The abandoned run's branches, worktrees, and code are deleted; the fresh write starts from this baseline.
- **Routine revision within approved scope:** implementation plan revision 3 step 1 described carrying forward the six files from `codex/mcp-client` at `8433bfa` and refactoring them onto FastMCP. That branch no longer exists. The coding now writes the same eight-file scope fresh from the baseline. The file list, pins, acceptance checks, batch structure, and delivery rules are unchanged. The coordinator made this decision; no new user approval is required.
- **Verified API facts from the abandoned run still apply:** `fastmcp-slim==4.2.7` installs the top-level module `fastmcp`; `py-key-value-aio==0.5.0` installs `key_value` with the keyring backend class `key_value.aio.stores.keyring.KeyringStore`. The old writable caches `/tmp/bl053-uv.Jh4cnt` (corrupted) and `/tmp/bl053-uv-bl053b` may no longer exist; the specialist must prepare a fresh writable uv cache.

| Action | Owner | Status | Evidence or next action |
|---|---|---|---|
| Confirm the restart basis with the user | Coordinator | Done | The user chose to reuse the approved revisions. |
| Record the restart decision | Coordinator | Done | This section, read back after the write. |
| Update the backlog entry | Coordinator | Done | BL-053 row set to In Progress at Coding, linked to this record. |
| Create the feature branch and worktree from `main` at `7382fe4` | Coordinator | Done | Branch `codex/bl-053-mcp-client` created at `7382fe4` in `/tmp/skillsandagents-bl-053-mcp-client`; verified with `git worktree list`. |
| Batch 1 coding and checks | Coordinator | Done | Two feature files written and checked on 2026-12-09; see the batch 1 verification and review below. |

**Resume checkpoint 3.** On 2026-12-08 the user invoked /next BL-053 and asked to resume after a server restart. The coordinator verified the actual state: the main repository is clean at `bf0e1e2`; the worktree `/tmp/skillsandagents-bl-053-mcp-client` exists on `codex/bl-053-mcp-client` at `7382fe4`, clean, with no feature commit and no `skills/mcp-client` files, so the ended session produced no batch 1 artifacts; the uv cache `/tmp/bl053-uv-bl053b` still exists (137 MB). Discrepancy found: local `main` has advanced from the recorded baseline `7382fe4` to `bf0e1e2` through the user's own commits `df61e19`, `c0814b4`, and `bf0e1e2`, which touch `README.md` and `skills/CATALOG.md` — both inside the BL-053 eight-file scope. The coordinator showed this reconstruction and asked whether to fast-forward the feature branch to `bf0e1e2` before the batch 1 coding handoff. No Git operations were performed; the handoff waits on that decision.

**Baseline fast-forward.** On 2026-12-08 the user chose to fast-forward the feature branch to current `main` (`bf0e1e2`) before the handoff. The coordinator ran `git merge --ff-only bf0e1e2` in `/tmp/skillsandagents-bl-053-mcp-client`; the branch is now at `bf0e1e2`, clean, with no feature commit, and the fresh write's baseline is `bf0e1e2`. The coordinator dispatched the batch 1 coding handoff with the approved basis, verified API facts, pins, uv cache, and acceptance checks. No other Git operations were performed.

**Resume checkpoint 4 (batch 1 re-dispatch).** On 2026-12-08 the user invoked /next BL-053 after another session ended. The coordinator verified the actual state: the main repository is on `main` at `bf0e1e2` (4 commits ahead of `origin/main`) with only this lifecycle record modified (uncommitted checkpoint 3 and baseline fast-forward paragraphs); the worktree `/tmp/skillsandagents-bl-053-mcp-client` is on `codex/bl-053-mcp-client` at `bf0e1e2`, clean, no feature commit, no `skills/mcp-client` files, so the ended session produced no batch 1 artifacts; the uv cache `/tmp/bl053-uv-bl053b` exists (255 MB). Discrepancy noted: the backlog revision 214 header still says "BL-053 is reset to Not Started" while the row records In Progress/Restarted; the header wording is stale and needs correction at the next record update. The user approved continuing; the coordinator re-dispatched the batch 1 coding handoff with the approved basis (restart reusing approved revisions), verified API facts, pins, uv cache, and acceptance checks. No Git operations were performed.

**Resume checkpoint 5 (inline batch 1).** On 2026-12-08 the user invoked /next BL-053 again. The coordinator verified the actual state: main repo on `main` at `bf0e1e2` with only this lifecycle record modified; the worktree on `codex/bl-053-mcp-client` at `bf0e1e2`, clean, still no `skills/mcp-client` files, so the dispatched session again produced no batch 1 artifacts; the uv cache `/tmp/bl053-uv-bl053b` exists (255 MB). The user chose "Implement inline" for the batch 1 handoff: the coordinator writes `skills/mcp-client/scripts/mcp_client.py` and `skills/mcp-client/tests/test_mcp_client.py` fresh onto the FastMCP client in the worktree, then runs the batch 1 acceptance checks. The coding plan below is recorded before editing. No Git operations were performed.

**Batch 1 coding plan (inline).** Fresh write on baseline `bf0e1e2` of the two approved batch 1 files: `scripts/mcp_client.py` (FastMCP `Client` with `StreamableHttpTransport`/`StdioTransport`, TOML trusted settings, `list`/`tools`/`call` CLI with JSON output and documented exit codes, configured headers only on the exact selected tool address, HTTPS-only remote with plain HTTP allowed for loopback test addresses, reject redirect responses as `endpoint_redirect`, per-server credential isolation, SDK log suppression during operations, safe error codes, no automatic retry) and `tests/test_mcp_client.py` (local Streamable HTTP and stdio servers, paginated discovery, unknown server/tool rejection, per-server header isolation, redirect rejection, log privacy, lost-response no-repeat, installed-copy smoke check). Acceptance checks per implementation plan revision 3 and the batch 1 record. Checks: focused pytest via the writable cache `/tmp/bl053-uv-bl053b`, Ruff lint and format, `git diff --check`.

**Batch 1 coding checkpoint.** On 2026-12-08 the coordinator wrote the two approved batch 1 files in `/tmp/skillsandagents-bl-053-mcp-client` on `codex/bl-053-mcp-client` at baseline `bf0e1e2`. The client uses FastMCP for both connections; it reads trusted TOML settings, lists configured servers without connecting, reads tool pages, checks a selected tool before one call, limits configured headers to the selected address, rejects redirects, redacts known credentials, and reports safe error codes. The tests use sample credentials and local process or mock HTTP servers. No OAuth, skill guide, catalog, or README feature file was changed. The main chat made the routine coding choices under the approved plan; its checks are not independent.

**Batch 1 checks.** Focused pytest passed **11 tests** and skipped the real loopback HTTP test because the execution sandbox denied socket creation (`PermissionError [Errno 1]`). The installed-copy stdio test passed. Python compilation passed. A read-only `git diff --no-index --check` on each new file gave no whitespace diagnostics; its exit code 1 means the files differ from `/dev/null`. Ruff lint and format did not run: Ruff is not cached, and a package fetch failed because DNS access is unavailable. `git add -N` failed because the shared `.git/worktrees/.../index.lock` path is read-only; no file was staged and no commit was made. The feature worktree has only the two new, untracked files. The real loopback check, Ruff, and the normal staged diff check remain unverified. Batch 1 is coded but not fully verified. Next: resolve the check limits in an authorised environment, review batch 1, then continue the approved OAuth batch 2. Do not mark BL-053 Done.

**Batch 1 verification follow-up · 2026-12-09.** The user enabled an unrestricted execution environment and asked to run the pending check. The coordinator ran focused pytest with the approved pinned packages through `uv run`: **12 passed**, including the real loopback HTTP server and installed-copy stdio checks. Ruff became available through `uv`; its first run found a non-executable shebang and a nested test context. The coordinator made the client executable, combined the test contexts, and applied Ruff formatting to the two batch 1 files. The final Ruff lint check passed; Ruff format check reported both files formatted; `git diff --check` passed after `git add -N` made the new files visible to diff. No feature files were staged for commit, and no commit was made. The previous socket, package, and index limits no longer block batch 1 checks. The main chat ran these checks; they are not independent. Batch 1 now has the planned local verification. Next: review the batch 1 change, then continue the approved OAuth batch 2. BL-053 remains In Progress.

**Batch 1 review · 2026-12-09.** The main chat reviewed the two new feature files against baseline `bf0e1e2` and approved requirements MCP-02, MCP-03, MCP-04 and MCP-05. These reviews were not independent. No feature file changed during review.

### Testing

Passed: `UV_CACHE_DIR=/tmp/bl053-uv-bl053b UV_LINK_MODE=copy uv run --offline --no-project --with 'fastmcp-slim[client]==4.2.7' --with 'mcp==2.3.0' --with 'httpx2==2.18.0' --with 'pytest==9.0.2' pytest -q -rs -p no:cacheprovider skills/mcp-client/tests/test_mcp_client.py` reported **12 passed**. Ruff lint, Ruff format check, and `git diff --check` passed. The local HTTP and installed-copy stdio tests establish both connection types. OAuth and cross-run renewal remain batch 2 work.

### Code review

Passed with no finding in the batch 1 scope. The client rejects an unknown server or tool before invocation, reads tool pages with FastMCP's bounded page reader, and reports an uncertain result after a possible call. The test file checks each path. The existing repository has no other generic MCP client owner to reuse. The change adds only the two approved files.

### Security review

Passed with no confirmed finding in the batch 1 scope. `mcp_client.py` reads credential names from trusted settings, sends configured headers only to the selected address, rejects redirects, keeps remote connections on HTTPS, hides known values in results, and suppresses SDK diagnostics during a call. A read-only sample-data probe sent `X-API-Key` to `https://tools.example/mcp` and sent no key to `https://identity.example/metadata`. The tests check credential separation, denied access, redirect rejection, private logs, and no automatic repeat after a lost result. `test_mcp_client.py` contains sample values only. OAuth issuer and token storage checks remain batch 2 work. The main-chat record and backlog edits contain no credentials.

### Simplification review

Passed with no finding in the batch 1 scope. FastMCP owns both connection types and tool pages. One client path handles discovery and calls. The added request checks protect the approved address, redirect, and repeat-call rules; removing them would weaken those rules. No new helper or dependency beyond the approved plan is proposed.

**Review decision.** The main chat applied the review surrogate and accepted batch 1 for the approved batch 2 work. This is an interim acceptance, not BL-053 completion. No commit was made. Next: present and record the batch 2 coding plan, then add OAuth sign-in, keyring storage, and renewal within the approved file list.

**Batch 2 coding plan · 2026-12-09.** The user said “Approved to proceed” after the batch 1 review. The approved basis remains `APR-MCP-REQ-005`, `APR-MCP-ARCH-005`, `APR-MCP-DES-005`, and `APR-MCP-IMPL-005` on baseline `bf0e1e2`. The main chat applied the review surrogate: the FastMCP client already owns connection and tool calls; `mcp_oauth.py` will own only OAuth setup, private manual return input, keyring selection, and a credential-free lock. The existing Google provider owns Google credentials and will not be changed. The approved feature files for this batch are `skills/mcp-client/scripts/mcp_client.py`, `skills/mcp-client/scripts/mcp_oauth.py`, `skills/mcp-client/tests/test_mcp_client.py`, and `skills/mcp-client/tests/test_mcp_oauth.py` in the feature worktree. The client will add `login SERVER` and `login SERVER --no-browser`, use saved OAuth on list and call without opening consent, and keep the batch 1 no-repeat and safe-output rules. Tests will use sample local OAuth services and a test store for consent, reuse, expiry, rotation, isolation, denial, changed issuer, storage failure, lock timeout, private output, and lost-result handling. The routine configuration names are `auth = "oauth"`, optional `scopes`, `client_id_env`, `client_secret_env`, and `issuer`. Check focused pytest, Ruff lint and format, Python compilation, and `git diff --check`. No live account or real keyring entry will be used. Static pre-registered clients may need new consent after restart; batch 3 will document that approved limit. No new material decision remains. The next action is batch 2 coding.

**Batch 2 blocked checkpoint · 2026-12-09.** The main chat added `mcp_oauth.py` and `test_mcp_oauth.py` and updated the two batch 1 files in the approved feature worktree. The partial code uses FastMCP `OAuth`, per-server `KeyringStore`, a credential-free `AsyncFileLock`, manual return parsing, and a `login` command. No live account or native keyring entry was used. A local sample service proved that manual consent works and a new client instance reuses the saved access token. After the token expires, the pinned SDK 2.3.0 builds a refresh request for `https://tools.example/token` instead of the discovered identity server `https://identity.example/token`: its `_refresh_token` falls back to the resource server when `oauth_metadata` is absent after a restart. FastMCP 4.2.7 persists tokens and expiry but does not persist the authorization metadata. The [upstream SDK issue](https://github.com/modelcontextprotocol/python-sdk/issues/3240) describes the same fallback. The draft client now stops a refresh request to the resource host before it sends the refresh token. This prevents the credential exposure but causes `sign_in_required`; it fails approved MCP-04 cross-run renewal for a different identity server. The already accepted static-client limitation does not cover this dynamic-registration failure.

**Checks and decision.** Focused pytest reported **14 passed, 1 failed**; the failed case is the required saved-token expiry and renewal path. Ruff lint, Ruff format check, and `git diff --check` passed for the four feature files. The four files have intent-to-add entries only; no feature commit was made. The main chat did not run final code, security, or simplification acceptance because MCP-04 fails. BL-053 is Blocked at batch 2. The software-development-workflow skill requires a user decision for a changed requirement or material architecture choice. Options: (A) retain the no-adapter rule and require a new sign-in when a saved token expires after restart, revising MCP-04; or (B) retain silent cross-run renewal and approve a different implementation or dependency after a new design review. The main chat recommends B if silent renewal is essential to the feature; otherwise A is the smaller change. Preserve this partial work and the failed test until the decision is recorded.

**Batch 2 decision APR-MCP-REQ-006 · 2026-12-09.** The user chose option A: revise MCP-04 so that a new sign-in is required when a saved token expires after restart, and keep the no-adapter rule. The requirement change: renewal with a saved token within the same CLI session is retained; after a restart with an expired saved token, the client reports `sign_in_required` and asks for a fresh `login` instead of refreshing silently. This applies to dynamic-registration clients; the static-client limitation already recorded under `APR-MCP-REQ-005` stands. The batch 2 acceptance check changes accordingly: the expired-token case verifies the safe `sign_in_required` report and no credential sent to the resource host, instead of silent renewal. The blocked refresh-request guard stays. Options B and any adapter or new dependency remain rejected. The failed renewal test is revised to the new acceptance check; partial batch 2 code is retained. Next action: revise the failing test and finish batch 2 coding under `APR-MCP-REQ-006` within the approved eight-file scope; then run the post-coding testing, code, security, and simplification reviews.

**Batch 2 completion and reviews · 2026-12-09.** The user said “go” and the coordinator finished batch 2 under `APR-MCP-REQ-006` in the worktree `/tmp/skillsandagents-bl-053-mcp-client` on `codex/bl-053-mcp-client` at baseline `bf0e1e2`. The renewal test became `test_manual_login_saved_use_and_expired_token_sign_in`: after restart with an expired saved token the client reports `sign_in_required`, sends no refresh request to any server, and never receives a post-renewal token. The OAuth modules and tests were unchanged otherwise; the first revised run failed only on a coordinator test bug (`SplitResult` has `hostname`, not `host`), which was fixed.

### Testing

Passed: focused pytest reported **15 passed** with the approved pins through `uv run --offline` and cache `/tmp/bl053-uv-bl053b`. A separate debug run confirmed no request reached `https://tools.example/token` and `refresh_count` stayed 0. Ruff lint passed, Ruff format check passed, `py_compile` passed, and `git diff --check` passed after `git add -N`. The main chat ran these checks; they are not independent. No live account or real keyring entry was used.

### Code review

Passed with no finding. `build_auth` is the single owner of OAuth settings validation; `SavedOAuth` and `ManualOAuth` override only the public redirect and callback handlers on the pinned FastMCP `OAuth`; the client keeps the batch 1 selection, no-repeat, and safe-output rules and adds `login`, the per-server lock (`sign_in_busy` on timeout), and the blocked-refresh guard. Login targets are limited to `auth = "oauth"` servers. The main-chat review is not independent.

### Security review

Passed with no confirmed finding. The native keyring check, hashed keyring service name, credential-free lock, HTTPS issuer validation, exact-address loopback return parsing, and private terminal handoff match the approved design. The refresh guard blocks any refresh request to the resource host before send, satisfying the APR-MCP-REQ-006 no-exposure rule, verified by test. Tests use sample credentials only. The main-chat review is not independent.

### Simplification review

Passed with no finding. No adapter or new dependency was added; the change reuses FastMCP `OAuth`, the documented keyring backend, and `filelock`, all approved under `APR-MCP-IMPL-005`. Removing the request guard or the settings validation would weaken approved rules.

**Review decision.** The main chat applied the review surrogate and accepted batch 2. BL-053 stays In Progress; batch 3 (skill instructions, configuration reference, README, and catalog entries) remains, then the final delivery checks and commit. The four feature files remain uncommitted (intent-to-add only).

**Batch 3 completion and reviews · 2026-12-09.** The user said “yes” to batch 3. The coordinator wrote `skills/mcp-client/SKILL.md` (app-tool preference, discovery, the `login` step, no silent cross-run renewal, keyring privacy) and `skills/mcp-client/references/configuration.md` (repository install path, PEP 723 pins with FastMCP, per-server credential isolation, the `login` command and `--no-browser` handoff, keyring storage and `storage_unavailable`/`sign_in_busy` codes, the OAuth settings table, the static pre-registered client limitation per `APR-MCP-REQ-005`, the decision-A restart rule per `APR-MCP-REQ-006`, and the `auth_provider` interface). `README.md` gains skill row 15 and the count moves to 15; `skills/CATALOG.md` gains the mcp-client row naming the FastMCP client and the OS keyring. The superseded `npx` install note is gone (MCP-R3). Every documented error code was checked against the codes the scripts can raise.

### Testing

Passed: the install smoke check ran the documented commands from a temporary installed copy at `/tmp/bl053-install-smoke` (`list-servers` returned the configured server; an unknown server returned `{"error": "unknown_server"}` with exit 1) using `uv run --offline` and cache `/tmp/bl053-uv-bl053b`. Browser sign-in, the native desktop keyring, and a live harness remain unverified outside this environment; the tests cover them with sample services. Focused pytest passed (**15 passed**) after the batch 3 edits. Ruff lint and format checks passed over the whole `skills/mcp-client` directory; `git diff --check` passed. The main chat ran these checks; they are not independent.

### Code review

Passed with no finding. The eight staged files match the approved scope exactly. The docs describe behavior the code implements: login targets, mode mapping, keyring entry naming, and the blocked-refresh guard. No code changed in batch 3.

### Security review

Passed with no confirmed finding. The guide keeps credential values out of prompts and examples (environment variable names only), forbids copying saved grants, and documents the pre-send refresh block and private terminal handoff. The catalog and README rows change no access.

### Simplification review

Passed with no finding. Batch 3 reuses the existing install guidance and adds only the sign-in section the feature needs.

**Review decision.** The main chat applied the review surrogate and accepted batch 3. All eight approved files are staged in `/tmp/skillsandagents-bl-053-mcp-client` (`git add -A`, intent-to-add for the new files). Remaining: the final delivery checks and the local commit on `codex/bl-053-mcp-client` for manual merge; the doc edits in the main checkout stay separate.

**Delivery · 2026-12-09.** The user said “yes” to the commit. Final checks before the commit: focused pytest **15 passed**, Ruff lint and format checks passed, and `git diff --cached --check` passed. Local commit `cf6fecc` created on `codex/bl-053-mcp-client` from baseline `bf0e1e2` (8 files, +1304/−1) with the approval chain in the message. No push, PR, or merge was performed; the user merges manually. Browser sign-in, the native desktop keyring, and a live harness sign-in remain unverified in this environment, as recorded in the batch 3 testing note. **BL-053 is Done pending the user’s manual merge.**

**Final delivery checks · 2026-12-09.** The user approved the final delivery checks and local commit. The main chat verified the worktree state: `codex/bl-053-mcp-client` at baseline `bf0e1e2`, working tree matching the index, exactly the eight approved files staged. Focused pytest with the approved PEP 723 pins through `uv run --offline` (cache `/tmp/bl053-uv-bl053b`) reported **15 passed**; Ruff lint and format checks passed; `py_compile` passed; `git diff --cached --check` passed. The checks were not independent.

**Local commit blocked · 2026-12-09 (superseded).** An earlier attempt at the `git commit` was denied by the tool permission system; no workaround was attempted at that time. In the session above the permission allowed the commit, and `cf6fecc` was created after the final checks. The superseded entry is kept for the audit trail.

## Fresh discovery revision 1 · 2026-12-08

- **Request:** Start BL-053 from the first stage. Use the earlier record below as history.
- **Baseline:** Local `main` at `a1e7502` in `/home/mayank/PycharmProjects/SkillsandAgents`. Backlog revision 201 has no BL-053 entry. The current approved queue is revision 20. The earlier branch is `codex/mcp-client` at `8433bfa` in `/tmp/skillsandagents-mcp-client`. The coordinator checked that this commit is outside local `main`.
- **Scope approval:** `APR-MCP-BL-003`. On 2026-12-08 the user replied “yes” to scope revision 3 and single-feature planning without a queue rank. Approved implementation files are pending.

| Action | Owner | Status | Evidence or next action |
|---|---|---|---|
| Check the starting state | Coordinator | Done | Read the backlog, lifecycle record, and Git status. |
| Submit the initial discovery plan | Product Owner | Done | Check the current backlog, history, and earlier lifecycle for scope, rank, and related work. |
| Check the records and propose BL-053 scope and rank | Product Owner | Done | Found BL-053 in the earlier lifecycle only. Proposed scope revision 3, no direct dependency, and single-feature planning with no queue rank. |
| Review the proposal and save the backlog draft | Coordinator | Done | Accepted the proposal for user review. Saved it in backlog revision 202 and kept queue revision 20 in effect. |
| Approve the exact scope and priority | User | Done | Approved scope revision 3 and single-feature planning without a queue rank. |

**Discovery handoff.** The Product Owner checked the current backlog, backlog history, earlier lifecycle, and tool catalog. The coordinator checked the backlog and local Git state in a separate pass. Local `main` has no MCP client skill. Its `tools/mcp_client.py` file is empty. BL-052 covers the shared Google credential reader. BL-044 covers actions that use several skills. [Backlog proposal](../product-backlog.md#bl-053-mcp-client-discovery-draft)

**Existing implementation.** The user identified `mcp-client` as the branch to check. The coordinator verified that local `codex/mcp-client` at `8433bfa` contains the skill instructions, client, setup guide, and tests. The feature diff also updates both skill catalogs. The branch contains no BL-053 backlog or lifecycle entry. Use the branch as evidence for the fresh review. The local `main` baseline remains `a1e7502`.

## Fresh requirements revision 1

**Status:** Done. The Product Owner proposed six requirements for approved scope revision 3. The coordinator reviewed them against approval `APR-MCP-BL-003` and accepted this revision. The local `main` baseline is `a1e7502`. The Product Owner and coordinator used `codex/mcp-client` at `8433bfa` as evidence.

| Action | Owner | Status | Evidence or next action |
|---|---|---|---|
| Submit the initial requirements plan | Product Owner | Done | Review the scope and inspect the skill, setup guide, client interfaces, and tests. Keep the sign-in ownership decision for architecture. |
| Propose requirements MCP-01 to MCP-06 | Product Owner | Done | Supplied success and failure checks for all six requirements. |
| Review the proposal against scope revision 3 | Coordinator | Done | Accepted in-scope requirements in a separate pass. No material requirements choice remains. |

| ID | Requirement | Acceptance check |
|---|---|---|
| MCP-01 | Use a suitable app tool under the approved account first. Use the fallback when the app has no suitable tool. | Check the instructions for both cases. When the outcome is uncertain, check the affected service before changing how the tool is called. |
| MCP-02 | List configured servers without connecting. List tools and required inputs from one selected server. Call one selected tool. | Confirm that server listing starts no process and sends no requests. Find a tool on a later page. Check its inputs and result. Confirm that an unknown server or tool causes no tool call. |
| MCP-03 | Use the official Python MCP SDK for Streamable HTTP and local processes that use standard input and output. | Call a tool through a local HTTP server and through a local process. Verify that an unapproved connection does not start. |
| MCP-04 | Use approved sign-in or credentials for Google and other providers. Send each credential only to its selected server. | Simulate non-Google sign-in. Use a sample bearer token, API key, and local process credential. Check isolation with two servers. Check the documented Google credential interface with sample data. |
| MCP-05 | Keep credentials out of configuration values, output, and logs. Report missing or denied access, tool errors, and uncertain results. | Check missing and denied access. Check that a sample credential stays private even when a server sends it back. Confirm that the client sends one call if the reply is lost or sign-in attempts a retry. Report an uncertain result so the user can check it. |
| MCP-06 | Include setup examples and repeatable local checks for both connections. Install the skill on its own. | Run the documented commands from a temporary installed copy with local test servers and sample credentials. |

Changes to provider skills, a separate email skill, and required live-account tests are outside scope. The Product Owner read the skill instructions, setup guide, client, and tests. The coordinator reviewed the same interfaces and test list. This check covered the requirements and the available evidence. Tests did not run in this stage.

## Fresh architecture decision

**Status:** Done. Architecture revision 1. Under `APR-MCP-ARCH-003`, the user replied “A” on 2026-12-08. An approved app handles consent, credential renewal, and secure storage. The MCP client uses the credential or sign-in handler that the app supplies.

| Choice | Terminal sign-in |
|---|---|
| A. Use another app for sign-in | An approved app handles consent, credential renewal, and storage. The MCP client uses the supplied credential. A Python app can also supply its sign-in handler. |
| B. Add sign-in to the MCP skill | The MCP skill starts the browser sign-in and handles renewal and secure storage for each server. This adds account and credential checks to the skill. |

**Decision:** A. The setup guide and client at `8433bfa` already support this approach. The Architecture specialist will check ownership, reuse, and the effects on other backlog items.

| Action | Owner | Status | Evidence or next action |
|---|---|---|---|
| Approve terminal sign-in ownership | User | Done | Option A, `APR-MCP-ARCH-003`. |
| Submit the initial architecture plan | Architecture specialist | Done | Check the six requirements against actual files. Compare ownership and file changes for options A and B, including related backlog items. |
| Check and report the architecture | Architecture specialist | Done | The first attempt stopped at the agent usage limit after the initial plan. The user requested a resume. The specialist completed the review on retry. |
| Review the specialist report | Coordinator | Done | Verified client and credential-reader boundaries, file counts, and the test gap. Accepted architecture revision 1 under option A. |

**Review checkpoint.** The Architecture specialist found a test gap for MCP-04 and MCP-05. The request check at `skills/mcp-client/scripts/mcp_client.py:210` permits HTTPS requests to other endpoints so sign-in can work. The test at `skills/mcp-client/tests/test_mcp_client.py:384` uses separate operations. Later design and testing must check that a tool endpoint and a separate sign-in endpoint each receive only the intended credentials in one operation. The specialist found this gap by reading the files.

**Baseline check.** The feature diff passes `git diff --check` against its earlier base `ea65b26`. A read-only `git apply --check` on current `main` reports that the earlier `README.md` change does not apply. The implementation plan must place the catalog entry in the current README and check both catalog files against current `main`.

**Ownership.** The app selects the tool route and applies permissions. The client selects one configured server, finds tools, and reports results. The Python MCP SDK supplies the two connections. The sign-in app manages credentials. The Google sign-in provider retains its existing work. The empty `tools/mcp_client.py` provides no client to reuse.

```mermaid
flowchart LR
    User --> App
    App -->|Suitable app tool| AppTool[App tool]
    App -->|Fallback| Client[MCP client]
    Settings[Approved settings] --> Client
    SignIn[Approved sign-in app] -->|Credential or handler| Client
    Client --> SDK[Python MCP SDK]
    SDK -->|HTTPS or local process| Server[Selected server]
```

| Choice | Files and interfaces now | Later work under backlog revision 205 |
|---|---|---|
| A. External sign-in | Six files. Configuration, terminal commands and results, and the Python client with its sign-in handler. | BL-052 and its Google callers need zero BL-053 changes. BL-044 can use the client interface if chosen. |
| B. Sign-in in the skill | Eight files if consent and its tests each have a separate file. Adds browser consent and secure storage interfaces. Putting both in existing files removes no responsibilities. | No required BL-053 changes for BL-052 or BL-044 as currently scoped. A future BL-044 sign-in action would also use the consent interface. |

The current scopes for BL-039, BL-042, BL-048, BL-049, and BL-051 require zero BL-053 file changes. No approved design defines their future integration files. The existing branch pins `mcp==2.3.0` and `httpx2==2.18.0`. The Architecture specialist retained them for evaluation and ran no tests. Package license and release details were outside that check.

## Fresh solution design revision 1

**Status:** Done. The coordinator accepted solution design revision 1 against scope revision 3 and option A. Requirements MCP-01 through MCP-06 apply. The CLI and Python client have no separate screen design.

| Action | Owner | Status | Evidence or next action |
|---|---|---|---|
| Submit the initial design plan | Solution Design specialist | Done | Inspect all six feature files and current catalog entries. Compare options for keeping each credential with its intended service. |
| Specify contracts and checks | Solution Design specialist | Done | Covered all six requirements and inspected the six feature files at `8433bfa` and the two current catalogs. |
| Review the design | Coordinator | Done | Reviewed the client interfaces, the request check, the setup guide, and the current catalog counts. Accepted without a further product design decision. |

**Design checkpoint.** The specialist confirmed that configured headers apply to the shared HTTP client in the existing branch. The proposed design supplies those headers only to the selected tool endpoint and lets the approved sign-in handler own its separate requests. Check both destinations during one test operation. The specialist ran no tests at this checkpoint.

| Requirement | Contract |
|---|---|
| MCP-01 | The app applies permissions and uses a suitable app tool first. The skill describes when to use the fallback and how to check an uncertain result. |
| MCP-02 | `MCPClient` reads trusted settings. `list_servers` returns names without making requests. `list_tools` returns tool names and input rules using bounded discovery. `call_tool` checks the selected name and JSON inputs before sending one request. |
| MCP-03 | `_transport` uses the SDK for the selected server. Remote HTTP uses HTTPS. Plain HTTP is for local tests without credentials. A local process uses an approved absolute executable and the selected server's declared credential bindings. |
| MCP-04 | The client adds configured HTTP credentials only to the exact selected tool address. The approved sign-in handler owns issuer requests and issuer credentials. The client rejects redirects and blocks other addresses when there is no sign-in handler. |
| MCP-05 | `_run` returns safe results and errors. Keep credentials out of output and logs. Keep app logging available. Distinguish a tool-reported error, a request for further input, denied access, and an uncertain outcome. Prevent automatic repetition. |
| MCP-06 | `main` uses the same client methods and prints JSON. Keep the documented exit codes and standard input for private arguments. Verify installation from a temporary copy of the skill. |

**Reuse and cost.** Use the existing request check in `_transport`. It can apply configured headers to the selected address without a new request interface. A separate transport or sign-in interface needs extra code and does not reduce later work. Backlog revision 206 requires zero client changes for BL-052 and its Google callers. BL-044 can use the current interface if it selects this client. The Memory and Scheduling items need zero client changes in their current scopes. See the file counts in the [architecture decision](#fresh-architecture-decision).

## Fresh implementation plan revision 1

**Status:** Awaiting Approval. The coordinator prepared this plan for requirements MCP-01 through MCP-06 and the accepted solution design. Scope approval `APR-MCP-BL-003` and architecture approval `APR-MCP-ARCH-003` apply. No implementation files have approval yet.

**Baseline and delivery.** Start from local `main` at `a1e7502` on branch `codex/bl-053-mcp-client` in `/tmp/skillsandagents-bl-053-mcp-client`. The existing branch `codex/mcp-client` at `8433bfa` supplies the six-file feature changes. Check the target commit again before creating the worktree. Use only the feature changes. The earlier README patch does not apply directly, so add the entry to the current README and check both catalogs. Deliver a verified local commit for manual merge into `main`.

| Step | Files and work | Checks |
|---|---|---|
| 1. Carry forward the skill | Add `skills/mcp-client/SKILL.md`, `skills/mcp-client/scripts/mcp_client.py`, `skills/mcp-client/references/configuration.md`, and `skills/mcp-client/tests/test_mcp_client.py` from the existing feature. Apply the skill entry to `README.md` and `skills/CATALOG.md`. Set the README count and row to 14. | Check the six-file list against current `main`. Run the existing focused tests and check the documented setup from a temporary installed copy. |
| 2. Verify credential separation and failure handling | Change the request check in `skills/mcp-client/scripts/mcp_client.py` to limit configured headers to the selected tool address. Extend `skills/mcp-client/tests/test_mcp_client.py` for the specific credential gap and any uncovered acceptance check. Match `skills/mcp-client/references/configuration.md` to the verified credential rule. | Use sample data to check the tool address and distinct issuer in one operation, local process credential isolation, permission and access failures, no repeat after an uncertain result, and safe output and logs. Repeat the focused tests and install smoke check. Run Ruff lint and formatting checks and `git diff --check`. |
| 3. Complete independent checks | Give the tester and the code, security, and simplification reviewers the same stable change set. | Report each result. Resolve any approved fixes and repeat affected checks. Verify that the local commit matches the reviewed change set. |

**Dependency approval in this plan.** Keep the skill's Python 3.12 minimum and script-local `mcp==2.3.0` and `httpx2==2.18.0` pins. Keep `pytest==9.0.2` for the test script. The cached package metadata confirms that the MCP SDK already requires `httpx2`, the client imports it directly, and all three versions support Python 3.12. The metadata lists MIT for the SDK and pytest, and BSD-3-Clause for `httpx2`. The plan adds no repository-wide dependency or extra transport. Use offline local checks where the cache permits.

**Limits and risks.** The six feature files are the proposed edit boundary. Provider skills and installers are outside it. No live account check is required. The credential isolation check, fresh tests, and all three independent reviews are pending. The coordinator checked the file inventory, current baseline, catalog counts, and dependency metadata. The next action is the user's decision on this exact plan and local implementation.

## Revised architecture decision

**Status:** Done. The user chose option B on 2026-12-08. Approval `APR-MCP-ARCH-004` replaces option A for this run. The coordinator accepted architecture revision 2 after reviewing the specialist report and pinned SDK source. The option A solution design and implementation plan require revision. No code changed.

**Architecture revision 2 decision.** The skill provides its own terminal sign-in command for remote MCP servers that support compatible OAuth. The skill starts browser sign-in, verifies the response, stores tokens securely for that server, and renews them when the server permits renewal. Reuse the Python MCP SDK for the OAuth protocol. Keep approved supplied credentials and the existing local process route available.

**Portability.** Give OpenCode, Claude Code, Codex, and other harnesses the same command. The harness must be able to run the installed skill and reach the selected server. The first sign-in needs a browser and user consent. Later calls need access to the same secure store. For a terminal on a different machine, include a manual browser handoff if the environment supports it. A server that requires client approval or registration must allow this skill to sign in.

**Evidence.** The SDK supports browser authorization, client registration, token renewal, and a caller-supplied secure store. The test at `8433bfa` uses machine credentials. It does not verify browser consent, storage between invocations, or renewal. [Python MCP SDK OAuth guide](https://py.sdk.modelcontextprotocol.io/client/oauth-clients/)

**Initial specialist plan.** The Architecture specialist will check the pinned SDK, compare sign-in layouts and secure storage, and report file counts and browser callback limits. The review uses MCP-01 through MCP-06 at requirements revision 2. No live sign-in, tests, or feature edits.

**Architecture evidence checkpoint.** The specialist and coordinator read the installed SDK source. Its storage interface restores tokens and client details after a restart. Its renewal path also needs the expiry and the verified token endpoint. The current SDK does not restore those two values in the same step. The design must verify renewal across separate runs and keep renewal credentials with the correct sign-in service. No tests ran at this checkpoint.

**Architecture result.** Use the SDK for OAuth and a native OS keyring entry per selected server. A small adapter for the pinned SDK must restore verified issuer details and absolute expiry before renewal. The SDK provides no supported interface for that restoration. The upstream fix was still open at this review. If safe renewal fails, report that the user must sign in again. The solution design must check the adapter, interrupted sign-in, separate issuer requests, and rotation of refresh tokens across CLI runs. [SDK migration guide](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/migration.md#unchanged-auth-surfaces) · [Upstream renewal fix](https://github.com/modelcontextprotocol/python-sdk/pull/3263)

**File estimate.** The Architecture specialist recommends eight files against `main`. Reuse the six earlier feature files and add `scripts/mcp_oauth.py` and `tests/test_mcp_oauth.py` under `skills/mcp-client`. Putting all logic in the existing client and tests uses six files but mixes browser, storage, and connection work. The existing Google provider owns Google Workspace sign-in and its own keyring entry. Reuse the repository's `keyring==25.7.0` dependency version in the independent skill, subject to plan approval. No current scope for BL-033, BL-044, BL-052, Memory, or Scheduling requires later changes to this client. Evidence is from backlog revision 210 and the source review. The specialist ran no tests.

## Option B requirements review

**Status:** Done. The Product Owner reviewed the requirements against `APR-MCP-ARCH-004`. The coordinator accepted requirements revision 2 within scope revision 3 and `APR-MCP-BL-003`. MCP-02 and MCP-03 retain the requirements from revision 1.

**Initial plan.** The Product Owner will review backlog revision 209 and the existing skill at `8433bfa`. Check direct use, browser consent, secure storage, and renewal. Check that supplied credentials and local processes remain available. No tests or feature edits in this stage.

| ID | Requirement and acceptance check |
|---|---|
| MCP-01 | Let the user run the skill directly, even when the harness offers a suitable tool. Verify that a direct call stays in the skill. Use an app tool when the user permits it. Check an uncertain result before changing routes or trying again. |
| MCP-04 | Use SDK browser sign-in for compatible remote servers. Verify consent, save tokens securely for the selected server, and renew them when permitted. With a local OAuth test server, start with an empty store, complete consent, use a second CLI invocation, and renew an expired token without new consent. Check consent denial, a response for a different attempt, and isolation between two servers. Retain supplied credentials and local process access. |
| MCP-05 | Keep tokens and sign-in data out of configuration, results, and logs. Report when the secure store is unavailable or when the server requires sign-in again. Verify that failures before invocation send no tool call, and that losing a tool result or attempting renewal cannot repeat a possible tool call. |
| MCP-06 | Verify the same CLI from an installed copy without harness sign-in. Document browser, network, execution, and secure-store needs. Check a supported manual browser handoff and clear errors if browser or secure-store access is unavailable. Keep local tests for both connection types. |

**Review:** The coordinator checked the approved sign-in choice, the earlier skill instructions, and the existing sign-in test. The older branch provides evidence for existing connections and supplied credentials. The user sign-in checks are pending. No tests ran. Proceed to the Architecture specialist.

## Option B solution and interaction design

**Status:** Done. The coordinator accepted solution design revision 2 and interaction design revision 1 under architecture revision 2 and requirements revision 2. The coordinator checked the proposed contracts against the pinned SDK and the existing client. No feature edits have approval.

**Initial solution design plan.** Inspect the existing client files and pinned SDK. Define callback, storage, restart, renewal, and failure contracts. Compare the proposed eight-file layout with direct reuse. Align terminal behavior with the Interaction Design specialist.

**Initial interaction design plan.** Check terminal commands, browser consent, keyboard use, and the manual return. Specify progress, output privacy, and clear recovery for consent and storage failures. No separate app screen is planned.

**Design checkpoint.** The Solution Design specialist proposed one adapter for the pinned SDK. It saves and restores tokens, absolute expiry, client registration, and verified issuer and token addresses as one record for the exact selected tool address. A bounded lock for that record prevents simultaneous commands from trying to renew the same token. The proposal uses the existing `filelock` version from the settings skill as a direct dependency, subject to approval.

**Interaction review.** The Interaction Design specialist completed revision 1. The coordinator accepted the terminal flow under option B. `login SERVER` starts browser consent and uses only a read-only connection check. `login SERVER --no-browser` uses the controlling terminal for the authorization address and hidden input for the full return address. A local browser uses a temporary loopback listener. It shows a fixed message and sends the user back to the terminal. The terminal reports success after verification and secure storage. Keep URLs, callback data, and prompts out of captured output and logs. List and call commands can renew a verified sign-in and report when sign-in is needed. They do not start browser consent. Report missing secure storage, unsupported terminal input, timeout, cancellation, and denied consent with a clear next action. The specialist ran no tests.

**Solution review.** Keep browser and secure storage code in one OAuth module. The existing CLI and connection code use it to sign in and renew. Validate the return address before the SDK checks the sign-in response. The SDK owns the exchange and renewal. The adapter restores only a complete record for the same tool address and verified issuer. Store the replacement as one record and preserve the prior record if new consent fails. Keep lock files free of credentials. Keep tool credentials on the exact tool address and sign-in credentials at verified sign-in addresses. If access fails before invocation, send no tool call. If a call may have run, report the uncertain outcome and prevent repetition. No additional product decision remains. The specialist ran no tests.

## Option B implementation plan revision 2

**Status:** In Progress. Under `APR-MCP-IMPL-004`, the user replied “yes” to implementation plan revision 2, its eight-file scope and package versions, and local implementation. Scope 3 (`APR-MCP-BL-003`), requirements revision 2, option B (`APR-MCP-ARCH-004`), and the accepted solution and interaction designs apply. This plan replaces the option A proposal.

**Baseline and delivery.** The coordinator created and verified local branch `codex/bl-053-mcp-client` from `main` at `a1e7502` in `/tmp/skillsandagents-bl-053-mcp-client`. Use `codex/mcp-client` at `8433bfa` for the six existing feature changes. Add the skill entry to the current README and catalog because the earlier README patch does not apply directly. Deliver the verified local commit for manual merge.

| Step | Files and work | Acceptance checks |
|---|---|---|
| 1. Keep the current client operations | Use `skills/mcp-client/scripts/mcp_client.py` and `skills/mcp-client/tests/test_mcp_client.py` from the earlier branch. Limit configured headers to the exact tool address. Keep supplied credentials and the local process route. | Check local listing, paginated discovery, approved destinations, existing connections, separate server credentials, redirects, and no tool call for an unknown tool. |
| 2. Add direct sign-in and renewal | Add `skills/mcp-client/scripts/mcp_oauth.py` and `skills/mcp-client/tests/test_mcp_oauth.py`. Update the two client files from step 1 for explicit sign-in and saved credentials. Use the pinned SDK, a native keyring, and a bounded lock per record. | Start with an empty store. Check consent and manual handoff, use the saved grant in a separate command, renew with a distinct issuer, and verify the rotated credential in a third command. Check simultaneous renewal, bad or canceled consent, changed issuer, storage failure, lock timeout, private output, and one possible tool invocation after a lost result. |
| 3. Document and verify installation | Update `skills/mcp-client/SKILL.md` and `skills/mcp-client/references/configuration.md`. Add the skill entry to `README.md` and `skills/CATALOG.md`. | Follow the documented commands from a temporary installed copy without harness sign-in. Check browser and secure-store limits. Report harness checks that the available environment permits. Run the focused tests, Ruff, and `git diff --check`. |
| 4. Verify the local delivery | Send the same feature change set to the tester and the code, security, and simplification reviewers. | Report each result separately. Get approval for proposed review fixes and repeat affected checks. Compare the reviewed files with the final local commit. |

**Proposed dependencies.** Retain the script-local pins `mcp==2.3.0`, `httpx2==2.18.0`, and test-only `pytest==9.0.2`. Add `keyring==25.7.0` and `filelock==4.2.12` to the skill. The Google sign-in and settings skills use these versions. Cached metadata lists MIT for both packages and confirms support for Python 3.12. The OAuth module uses the Keyring package for native storage and FileLock for concurrent renewal. Its SDK adapter uses internal state that has no stable restore interface. Keep that use confined to the pinned SDK and verify it with restart and renewal tests. See the [architecture evidence](#revised-architecture-decision).

**Limits.** The plan covers eight files. It uses local test servers and sample credentials. Real account access, a live harness sign-in, and a native keyring in the execution environment are unverified. The next action is the Coding specialist's initial checkpoint.

**Coding checkpoint 1.** The Coding specialist submitted a two-batch plan. Batch 1 carries forward the earlier skill and catalog entries, limits credential headers to the chosen endpoint, and runs focused checks. Batch 2 adds explicit sign-in, private browser return, secure storage and renewal, local tests, and the setup guide. The coordinator accepted batch 1 and verified the clean feature baseline `a1e7502`.

**Coding checkpoint 2.** The Coding specialist completed the batch 1 edits in six approved files. Configured headers now apply only to the selected tool address. The sample machine sign-in fixture checks separate tool and issuer requests. The coordinator verified the six paths and `git diff --check`. The default cache is read-only, so the specialist used cached archives in a writable temporary cache. The installed-copy test run is in progress. The coordinator accepted the edit checkpoint and authorized batch 2 while the test run continues. The Coding specialist owns batch 2.

**Batch 1 test result.** The Coding specialist ran the installed-copy suite with `UV_CACHE_DIR=/tmp/bl053-uv.Jh4cnt UV_LINK_MODE=copy uv run --offline --no-project --with mcp==2.3.0 --with httpx2==2.18.0 --with pytest==9.0.2 pytest -q /tmp/bl053-batch1.4XvRdn/mcp-client/tests/test_mcp_client.py`. Twelve tests passed. The real loopback test failed with `PermissionError [Errno 1] Operation not permitted` before binding a socket. The local process test failed after a timeout. The cause of that timeout is unverified. Repeat these checks in a permitted local-only environment.

**Resume checkpoint.** On 2026-12-08 the coordinator asked the user whether to resume the paused run. The user answered “Resume batch 2 now” in this session. That answer authorises the batch 2 coding handoff only; it grants no Git write, merge, or push authority. The coordinator verified the worktree is unchanged: branch `codex/bl-053-mcp-client` at `a1e7502`, the batch 1 edits uncommitted and intact, and no feature commit. The coordinator handed batch 2 to the Coding specialist with the approved designs, pins, and acceptance checks. The two failed batch 1 checks are part of this handoff. If the environment still blocks them, the specialist reports blocked with evidence instead of a pass. When the coordinator asked about the branch name, the user confirmed the working branch stays `codex/bl-053-mcp-client` and `codex/mcp-client` remains untouched as superseded evidence.

**Design objection.** On 2026-12-08, before `mcp_oauth.py` existed in the worktree, the user asked what the adapter was and directed: “I dont want adaptors ever. When refactoring code, always design the new one without adaptor.” The adapter is part of the approved architecture revision 2 and solution design revision 2: a bridge that saves and restores token, absolute expiry, client registration, and verified issuer and token addresses as one keyring record, because the pinned SDK provides no supported interface to restore expiry and the verified token endpoint across runs and the upstream fix (PR #3263) was open at review. The coordinator placed the OAuth-module work on hold, recorded this standing preference in the iteration record, and asked the user to choose between a no-adapter redesign and keeping the approved design. The affected approvals — the adapter part of solution design revision 2, implementation plan revision 2 step 2, and the batch 2 assignment — need renewed approval once the decision is made.

**Batch 1 re-run result.** On 2026-12-08 the Coding specialist repeated the two failed batch 1 checks under the adapter hold. The loopback bind test passed after the sandbox socket restriction lifted. The stdio process test passed once a one-line test fix added `-q` to the inner `uv run` call, because uv's own installer notice had leaked into stderr and tripped the silence assertion; the client itself writes nothing to stderr. The suite reached 14 passed on three consecutive runs. The uncommitted OAuth draft stays untouched as evidence. No Git operations were performed.

**Framework question.** On 2026-12-08, before the adapter-free design revision was presented, the user asked why the run does not use FastMCP. The coordinator checked current FastMCP documentation and reported three grounds for the official SDK: requirement MCP-03 and architecture option B name the official Python SDK with approved pins; this skill is a thin client and FastMCP is a much larger server and app framework; and FastMCP client token persistence is file-based (`FileTreeStore`, optionally Fernet-encrypted with an environment key) while the approved design requires a native OS keyring entry. The coordinator also reported the counterpoint: FastMCP client `token_storage` persists tokens across restarts natively, which is exactly the gap the official SDK 2.3.0 leaves open (PR #3248 closed unmerged, PR #3263 still open). The user chose “Evaluate FastMCP first”: pause the design revision, run an architecture revision comparing FastMCP's client against the official SDK, including pin verification and the keyring-versus-file storage trade-off, then decide.

**Evaluation handoff.** The coordinator handed the comparison to the Architecture specialist. Scope: at least two credible alternatives (official SDK 2.3.0 adapter-free design versus FastMCP client), version and pin verification, dependency footprint, transport and OAuth flow coverage, cross-run token persistence and renewal, secure-storage posture, credential isolation, file-scope impact, and the requirement and approval consequences of switching. No feature edits, no Git operations, and no change to approved pins. The standing no-adapter preference applies to every alternative. Investigation downloads may use the writable temporary cache only. The batch 2 coding hold remains in effect.

**Evaluation result.** The Architecture specialist completed the read-only comparison on 2026-12-08. Alternative A (official SDK 2.3.0, adapter-free) passes MCP-01, 02, 05, 06 but cannot satisfy MCP-04 cross-run renewal without a private-state hook, which the no-adapter directive disqualifies; the only escape would be weakening MCP-04 acceptance wording. Alternative B (`fastmcp-slim[client]==4.2.7`) passes all six checks: it persists absolute expiry and renews expired tokens without new consent for dynamic-registration clients, exposes a documented `keyring` storage backend, overrides `redirect_handler` publicly for manual handoff, and is built on the official SDK (so MCP-03 wording needs revision). Caveat: issuer-bound static pre-registered clients drop the refresh token on reload under FastMCP, so silent cross-run refresh is server-dependent for them. The specialist recommended B. The coordinator independently re-verified the consequential pins on PyPI: `fastmcp==4.2.7` wraps `fastmcp-slim[client,server]==4.2.7`; the client extra requires `mcp>=2.3.0,<3.0.0` and `httpx2>=2.5.0` (approved pins compatible); `py-key-value-aio==0.5.0` documents a `keyring` extra requiring `keyring>=25.6.0` (approved pin compatible). New pins proposed under B: `fastmcp-slim==4.2.7`, `py-key-value-aio[keyring]==0.5.0`. Approvals invalidated under B: MCP-03 wording (requirements revision 3), architecture framework choice, solution design revision 3, implementation plan revision 3. Under A instead: MCP-04 acceptance wording revision plus solution design revision 3. The decision was relayed to the user; batch 2 remains on hold.

**User framework decision.** On 2026-12-08 the user answered four questions: (1) framework — adopt the FastMCP client (`fastmcp-slim[client]==4.2.7`), accepting the MCP-03 wording revision; (2) token storage — the OS keyring via `py-key-value-aio[keyring]==0.5.0`, not the file-based default; (3) static pre-registered clients losing silent cross-run refresh under FastMCP — accept and document the limitation; (4) batch ordering — proceed in parallel: design batch 2 while the verified batch 1 work stays uncommitted in the worktree. These answers are the direction for requirements revision 3, architecture revision 3 (option C), solution design revision 3, and implementation plan revision 3. The formal revisions below still need approval before any code changes.

**Requirements revision 3 proposal (for approval `APR-MCP-REQ-005`).** Scope: eight files, unchanged. Changes to requirements revision 2: MCP-03 becomes “Use the official Python MCP SDK via the FastMCP client layer for Streamable HTTP and local processes that use standard input and output,” retaining the revision 1 acceptance check (call a tool through a local HTTP server and through a local process; verify an unapproved connection does not start). MCP-04 retains the revision 2 text and adds the documented limitation: for statically pre-registered clients with a supplied client id and secret, silent cross-run renewal is server-dependent; the acceptance check keeps the local dynamic-registration OAuth test server path (empty store, consent, second CLI invocation, expired-token renewal without new consent). MCP-01, MCP-02, MCP-05, MCP-06 are unchanged. Proposed pins: retain `mcp==2.3.0`, `httpx2==2.18.0`, test-only `pytest==9.0.2`, `keyring==25.7.0`, `filelock==4.2.12`; add `fastmcp-slim==4.2.7` and `py-key-value-aio[keyring]==0.5.0`. Consequences: architecture, solution design, and implementation plan revisions below; batch 1 client code is refactored onto the FastMCP client (see below).

**Architecture revision 3 proposal (for approval `APR-MCP-ARCH-005`).** Option C replaces option B’s direct-SDK framework choice: the skill uses the FastMCP client layer (`fastmcp-slim[client]==4.2.7`), which is built on the official SDK (client extra requires `mcp>=2.3.0,<3.0.0` and `httpx2>=2.5.0`; approved pins fit). OAuth sign-in uses FastMCP’s documented `OAuth` provider with a keyring-backed `token_storage` (`py-key-value-aio[keyring]==0.5.0`, `KeyringKeyValue`); manual handoff overrides the public `redirect_handler`; no SDK private state is touched, honoring the standing no-adapter directive. Because FastMCP’s cross-run expiry persistence lives in its OAuth provider, the client command path must go through FastMCP’s `Client` for every server, not only OAuth servers: one code path, no bare-SDK/FastMCP split. Consequence: the verified batch 1 `mcp_client.py` and `test_mcp_client.py` are refactored onto the FastMCP client while keeping the same CLI surface, supplied-credential and local-process routes, address-scoped headers, log suppression, and safe errors; the batch 1 tests are updated accordingly and re-run. The uncommitted `mcp_oauth.py` adapter draft is superseded evidence and is replaced under the new design.

**Solution design revision 3 proposal (for approval `APR-MCP-DES-005`).** `scripts/mcp_oauth.py` builds FastMCP `OAuth(mcp_url=..., scopes=..., token_storage=KeyringKeyValue(...))` for the exact selected tool address, with a per-server keyring entry; `login SERVER --no-browser` subclasses the provider and overrides the public `redirect_handler` (show the authorization URL, read the full return URL from hidden terminal input); callback port and timeout come from FastMCP’s public parameters; FastMCP’s fail-closed issuer check enforces credential isolation. `scripts/mcp_client.py` uses FastMCP `Client` with `StreamableHttpTransport` or `StdioTransport(command, args, env=...)`; `list` and `call` reuse a stored verified sign-in and report “sign in again” when the server requires consent, never starting browser consent. Interaction design revision 1 is unchanged (commands, prompts, output privacy, recovery codes). `filelock==4.2.12` is retained to bound concurrent cross-process renewal of the same server record; lock files carry no credentials. Documented limitation: statically pre-registered clients may re-prompt consent after a restart. No adapter, no SDK private state.

**Implementation plan revision 3 proposal (for approval `APR-MCP-IMPL-005`).** Eight-file scope unchanged. Batch 1 stays verified-but-uncommitted per the user’s parallel decision. Revised batch 2: refactor `mcp_client.py` and `test_mcp_client.py` onto the FastMCP client, keeping the batch 1 acceptance checks passing; add `mcp_oauth.py` and `test_mcp_oauth.py` per solution design revision 3. Acceptance checks: consent and manual handoff from an empty store; saved grant reused in a separate command; expired token renewed without new consent on the local dynamic-registration test server; rotated credential verified in a third command; isolation between two servers; consent denial, foreign-attempt response, changed issuer, storage failure, lock timeout, private output, and one possible tool invocation after a lost result; static-client limitation documented. Batch 3 (docs: `SKILL.md`, `references/configuration.md`, `README.md`, `skills/CATALOG.md`) is unchanged except documenting the FastMCP dependency and the static-client limitation. Testing, code review, simplification review, and security review follow plan revision 2 step 4. Delivery remains a verified local commit on `codex/bl-053-mcp-client` for manual merge; no push, PR, or merge.

**Approvals recorded.** On 2026-12-08 the user answered “Approve all four” after the coordinator clarified that FastMCP's client sits on top of the official SDK rather than replacing it. `APR-MCP-REQ-005` accepts requirements revision 3 (MCP-03 wording, MCP-04 static-client limitation, new pins). `APR-MCP-ARCH-005` accepts architecture revision 3, option C. `APR-MCP-DES-005` accepts solution design revision 3; interaction design revision 1 is unchanged. `APR-MCP-IMPL-005` accepts implementation plan revision 3. The batch 2 coding hold is lifted. The batch 1 client and tests are refactored onto the FastMCP client within the approved eight-file scope; the batch 1 work stays uncommitted until the post-review commit. The superseded `mcp_oauth.py` adapter draft is replaced by the new design during batch 2. The earlier open docs question about batch membership is resolved by plan revision 3: documentation changes (`SKILL.md`, `references/configuration.md`, `README.md`, `skills/CATALOG.md`) belong to batch 3. Next action: the Coding specialist's batch 2 handoff.

**Resume checkpoint 2.** On 2026-12-08 at 21:19 local time the user requested a resume. The coordinator inspected the worktree: branch `codex/bl-053-mcp-client` at `a1e7502`, the batch 1 edits uncommitted and intact, `mcp_oauth.py` still the superseded SDK-based draft, and no FastMCP batch 2 files yet. No background completion report from the Coding specialist session had arrived. The coordinator sent the specialist a status-check and resume follow-up with the full batch 2 constraints restated. No Git operations were performed by the coordinator. The first Coding specialist session was then cancelled before responding. The coordinator relaunched batch 2 in a new Coding specialist session with the full assignment; the worktree state above is unchanged by the relaunch. That session ended with an error: “Compaction summary reached the output token limit”, before producing any batch 2 edits. The worktree was verified unchanged again.

**Batch 2 API pre-verification.** To reduce context load on the relaunch, the coordinator verified the FastMCP and storage APIs directly on 2026-12-08 with `uv run --no-project` into a fresh writable cache `/tmp/bl053-uv-bl053b` (the older cache `/tmp/bl053-uv.Jh4cnt` has a corrupted archive entry and fails to install new packages). Verified facts: the `fastmcp-slim==4.2.7` package installs the top-level module `fastmcp` (NOT `fastmcp_slim`); `fastmcp.client.Client`, `fastmcp.client.auth.OAuth`, and `fastmcp.client.transports.{StreamableHttpTransport,StdioTransport}` all import cleanly with `mcp==2.3.0` and `httpx2==2.18.0`. `OAuth.__init__` public parameters: `mcp_url, scopes, client_name, token_storage, additional_client_metadata, callback_port, callback_host, callback_timeout, httpx_client_factory, client_metadata_url, client_id, client_secret, issuer`; `redirect_handler` exists as an overridable method. `StdioTransport(command, args, env, cwd, keep_alive, log_file)`; `StreamableHttpTransport(url, headers, auth, httpx_client_factory, verify, max_sse_event_size)`. The `py-key-value-aio==0.5.0` package installs top-level module `key_value`; the keyring backend class is `key_value.aio.stores.keyring.KeyringStore` (NOT `KeyringKeyValue`) with parameters `service_name, default_collection, key_sanitization_strategy, collection_sanitization_strategy`; `MemoryStore` requires the `[memory]` extra. The design proposal's import names (`fastmcp_slim.client`, `KeyringKeyValue`) are corrected to these verified names; the coordinator will record the correction in the lifecycle record and pass the verified facts to the specialist.

**Batch 2 relaunch 3.** On 2026-12-08 the coordinator relaunched batch 2 in a fresh Coding specialist session after the second session's context-limit error. The handoff carries the verified API facts (module names `fastmcp` and `key_value`, class `KeyringStore`, exact OAuth and transport signatures), the corrected pins including `py-key-value-aio[memory]` for the test double, the fresh writable cache `/tmp/bl053-uv-bl053b`, and a context-efficiency instruction so the specialist does not repeat broad API exploration. The worktree remains at the pre-batch-2 state; no Git operations were performed. That session also failed before producing edits, with an infrastructure error (`ECONNREFUSED: Unable to connect`). The worktree was verified unchanged again at 21:39 local time. Three Coding specialist sessions have now failed in a row (cancelled, context limit, network error) without any batch 2 edits. The coordinator stopped relaunching and asked the user how to proceed: retry the specialist, or implement batch 2 inline in the coordinator session. The user chose “Retry the specialist once more”. The coordinator relaunched the Coding specialist with the same context-efficient handoff and verified API facts. No Git operations were performed; the worktree remains at the pre-batch-2 state. That fourth session was also cancelled before producing edits.

**Abandonment and deletion.** On 2026-12-08 the user directed: “delete mcp client related all git branches and code”. The user chose to keep this lifecycle record and the backlog entries as an audit trail, and to delete everything else. Completed deletions, authorised by that directive: both worktrees removed (`/tmp/skillsandagents-mcp-client` at `8433bfa` and `/tmp/skillsandagents-bl-053-mcp-client` at `a1e7502`, including all batch 1 code and the superseded OAuth draft); both local branches deleted (`codex/mcp-client` at `8433bfa`, `codex/bl-053-mcp-client` at `a1e7502`, which carried no feature commit). Not deleted: the remote branch `origin/codex/mcp-client` — the `git push origin --delete` command was rejected by the permission system, so it remained on the remote pending the user's action. The user then deleted it manually and confirmed; the coordinator verified with `git fetch --prune` that no MCP-related branch remains locally or on the remote. The BL-053 backlog entries in `docs/product-backlog.md` are retained per the user's choice. This iteration is abandoned; no further BL-053 work is authorised unless the user restarts it.

## Earlier run

- **Scope:** Revision 2. The user approved it at rank 38 in queue revision 21.
- **Selection:** The user selected BL-053 for a staged build.
- **Current stage:** Local verification is complete. The branch is ready for the user to merge into local `main`.
- **Baseline:** GitHub `main` at `ea65b26`, which includes the Calendar merge.
- **Earlier build:** `f6fdc96` on `codex/mcp-client`. The assistant pushed this commit before it completed the design stages. The feature checkout at `/tmp/skillsandagents-mcp-client` is clean and tracks that branch. The earlier tests and diff are evidence for review. Pull request creation stopped at GitHub sign-in.
- **Verified local head:** `8433bfa`. The feature branch is one commit ahead of its tracked remote branch.

## Stage record

| Stage | Status | Result or next action |
|---|---|---|
| Backlog and scope | Done | User approved BL-053 scope revision 2. |
| Requirements revision 1 | Done | The review surrogate confirmed the requirements below against approved scope revision 2. |
| Architecture revision 1 | Done | User selected option A. |
| Solution design revision 1 | Done | The review surrogate confirmed the design follows option A and requirements MCP-01 to MCP-06. |
| Iteration and coding plan revision 1 | Done | The review surrogate accepted reuse and verification of the existing branch within the approved file boundaries. |
| Testing and reviews | Done | Ten existing tests passed. Two targeted checks found defects on the earlier commit. |
| Follow-up fixes | Done | All three fixes passed checks on the local feature branch. |
| Local handoff | Done | The verified branch is available for the user to merge into local `main`. |

## Requirements revision 1

| ID | Requirement | Acceptance check |
|---|---|---|
| MCP-01 | Prefer tools the app already provides. Use the installed skill when the app has no suitable tool. | The skill instructions describe selection and require a result check before changing routes after an uncertain call. |
| MCP-02 | List configured servers without a connection. List tools and input requirements on the selected server. Call one selected tool. | Check that listing server names starts no process and makes no requests. Check tool discovery across pages, success on the named server, and rejection of an unknown tool. |
| MCP-03 | Use the official Python MCP SDK for Streamable HTTP and stdio. | Verify a tool call over local HTTP and through a local stdio process. |
| MCP-04 | Support Google and non-Google providers through standard MCP OAuth or approved external credentials. Support bearer tokens, API keys, and credentials supplied to a local process. | Verify standard OAuth with a non-Google test identity service, an HTTP request with a supplied credential, and a local stdio credential. Check that each configured server receives only its own credential. |
| MCP-05 | Keep credentials out of configuration values, command output, and logs. Report access errors and uncertain results. | Check that missing credentials stop the request, errors omit secrets, and a lost response or sign-in retry sends no second tool call. |
| MCP-06 | Make the skill independently installable. Include setup examples and tests. Hand off a verified local branch for the user to merge. | Start an installed copy successfully. Check instructions against the shipped command and verify the branch contains only feature changes. |

Existing provider skills keep their behavior. A provider-independent email skill needs its own scope. The live read-only Gmail check requires approved Google access and stays separate from the required local tests. [Approved backlog scope](../product-backlog.md#bl-053-mcp-client-discovery-draft)

**Requirements decision.** The main chat applied the review surrogate. Each check above follows the approved scope. MCP-02 records progressive discovery. MCP-03 and MCP-04 record the approved SDK, connections, and broad sign-in support. MCP-05 and MCP-06 record the approved privacy, verification, and delivery limits. The surrogate decision does not settle architecture.

## Architecture revision 1

The material decision is who owns OAuth consent, refresh, and saved credentials when a user invokes the fallback from a terminal.

| Option | Responsibilities and changes | Effect on a future email skill |
|---|---|---|
| A. Reuse app and external sign-in, recommended | The app uses its own tools and sign-in when available. For the fallback, a trusted application supplies credentials or the official SDK's OAuth handler. Terminal callers use a credential supplied by an approved external sign-in app. The generic skill owns only connection setup, discovery, tool calls, and safe results. This changes the client skill, its tests, and its catalog entries. | The email skill calls the same client or uses app tools. It can use another provider without changes to discovery or tool execution. Terminal use requires a source that can supply the credential. |
| B. Add OAuth sign-in and storage to the fallback | The terminal client starts browser consent, handles the browser return, and saves and refreshes tokens in a secure store. The SDK still runs the protocol. This adds a local sign-in flow, token storage and isolation rules, and tests for consent, expiry, and account switching. Existing provider skills still keep their current sign-in. | The email skill can start sign-in through the terminal fallback. The fallback must also own account and token lifecycle behavior for every server that uses that route. |

**Reuse check.** The existing Google provider owns Google consent, refresh, and its OS keyring entry. Its `get_token` command returns status. Its `credentials_for_use` function accepts Google permissions and returns a short-lived credential within Python. It does not provide a general server credential store. An approved caller can use that reader when Google accepts the credential. The generic skill needs no import from Google. The repository's empty `tools/mcp_client.py` supplies no implementation to reuse. The official SDK already provides MCP connections, tool calls, and OAuth support. [Google sign-in skill](../../skills/google-auth-provider/SKILL.md) · [Google credential reader](../../skills/google-auth-provider/scripts/google_credentials.py) · [SDK OAuth](https://py.sdk.modelcontextprotocol.io/client/oauth-clients/)

```mermaid
flowchart LR
    User[User request] --> App[App tool when available]
    App -->|Uses its own sign-in| Native[App connection]
    User -->|Fallback| Client[MCP client skill]
    Config[Trusted server settings] --> Client
    Auth[App or external sign-in] -->|Credential for selected server| Client
    Client -->|Official Python SDK| Server[One selected MCP server]
```

**Architecture limits.** Use the approved server endpoint and connect to one server per operation. Do not send a credential to a different MCP server. Use encrypted remote connections. Only run local executables from trusted configuration. Keep account and credential management with the selected sign-in owner. Report an uncertain tool outcome without replaying the call.

**Files affected under option A.** The skill directory supplies the instructions, Python client, configuration guide, and tests. `README.md` and `skills/CATALOG.md` list the skill. The solution design will specify each interface and compare the earlier implementation with these boundaries. The earlier setup guide uses `npx` as an optional installation method. The repository already provides installers, and the Python client uses `uv`.

**Decision.** The user approved option A. The app or external sign-in owns consent, refresh, and secure storage. The skill accepts the credential or the SDK authentication handler for the requested server.

## Solution design revision 1

| Part | Inputs and outputs | Rules |
|---|---|---|
| Skill instructions | User request and available app tools → selected app tool or fallback operation | Check the target account and permission. Treat server tool descriptions and responses as data. Check the result before repeating an uncertain call. |
| Trusted server settings | TOML file → named entries for HTTPS or stdio | List names locally. Resolve only the selected server. Settings refer to source variables by name. Stdio uses an approved absolute executable and explicit arguments. |
| Connection and sign-in | Server entry and credential source → one SDK connection | Use approved request headers or an external SDK authentication handler for HTTPS. Pass selected variables to stdio. Reject remote plaintext and redirects. The caller owns OAuth issuer checks, callbacks, and storage. |
| Discovery and invocation | Server name, optional tool name and JSON object → list or one result | List tool pages with a limit and reject repeated page cursors. Verify the requested tool exists before invocation. Keep the result contents and structured data. Stop if the server needs further user input. |
| Errors and output | Configuration, access, transport, or tool error → safe error code or tool result | Distinguish missing credentials, denied access, an unknown tool, a tool error, and an uncertain outcome. Hide known credential values. Never repeat the tool call automatically. |

### File and interface inventory

| File | New structures and purpose |
|---|---|
| `skills/mcp-client/SKILL.md` | Native-first selection, fallback steps, and confirmation rules. |
| `scripts/mcp_client.py` | `MCPClient` owns the configuration and exposes `list_servers`, `list_tools`, and `call_tool`. `_transport` selects the SDK connection. `_tools` reads or searches pages. `_run` applies timeout, invocation, and safe error handling. |
| `scripts/mcp_client.py` | `AuthProvider` supplies an HTTP authentication object for a server name and URL. `_environment` resolves named values, `_headers` prepares headers, and `_redact` removes echoed values. `ClientError` reports safe diagnostics. `main` parses commands and writes JSON results. |
| `references/configuration.md` | Installation choice, example settings, terminal commands, sign-in ownership, and recovery guidance. |
| `tests/test_mcp_client.py` | Local HTTP and stdio checks, sample OAuth service, and tests for discovery, credential handling, and no replay. |
| `README.md` and `skills/CATALOG.md` | Existing skill lists gain the client entry. |

The Python SDK owns protocol messages, subprocess handling, and OAuth negotiation. The existing Google credential reader remains the Google integration point. A separate connector or token store is unnecessary under option A. The skill uses `httpx2`, which the SDK already depends on, for the request and response checks that prevent replay and redirect. The application and terminal use the same discovery and invocation methods. A separate screen design does not apply to these commands.

**Design decision.** The main chat applied the review surrogate. The contract keeps provider logic with its approved owner and uses one set of operations from the terminal and Python. No new material choice remained within option A.

### Review-surrogate check of architecture and design

The main chat checked the approved architecture and design in a separate pass against the existing code and scope revision 2. This check was not independent.

- **Architecture revision 1 accepted.** The user's option A decision sets ownership. The existing Google `get_token` command reports readiness, and `credentials_for_use` supplies a short-lived credential inside Python after checking permission and expiry. The generic client's `AuthProvider` can use an SDK authentication handler for a different provider. The existing empty LangChain tool supplies no reusable client. Option A reuses the SDK and current sign-in owners without adding another credential store.
- **Solution design revision 1 accepted.** The CLI uses the same three client operations as Python callers. One connection routine selects the server, and one page reader supports both tool listing and selection. Tests on the earlier commit cover both connections, non-Google OAuth, and isolation between server credentials. The design requires safe access errors and credential handling in both entry points. MCP-R1 and MCP-R2 show where the earlier code fails that contract.
- **Build acceptance pending.** The surrogate decision covers the architecture and design. The known defects still block acceptance of the current commit. The proposed fixes remain within the approved file boundaries and await the user's decision.

## Iteration and coding plan revision 1

| Increment | Scope | Checks |
|---|---|---|
| 1. Validate dependencies and core operations | MCP-01 to MCP-04. Reuse the existing client and its two connections if they match the contract. Check pagination, selection, callable interfaces, and the SDK's OAuth boundary. | Local HTTP, installed stdio, no connection during server listing, paginated tools, rejection of unlisted tools, OAuth with a test service, and separate credentials per server. |
| 2. Validate failures and installation | MCP-05 and MCP-06. Check error codes, result handling, credential protection, and the setup guide. Keep provider code and installer scripts outside the diff. Prefer the repository installer documentation for standard installs. | Missing and rejected credentials, redirects, unknown outcomes without replay, install smoke test, code style, diff check, and per-file code, security, and simplification reviews. |

**Coding plan decision.** The main chat applied the review surrogate. The file inventory is the six-file diff from `ea65b26` to `f6fdc96`. Review and test the earlier build without changing feature files at this checkpoint. Save any proposed fixes and their file boundaries before editing. The live Gmail check remains separate. The original delivery decision called for a pull request. The latest decision calls for manual local merge.

## Review of commit f6fdc96

The main chat performed these checks against `ea65b26`. They were not independent. The feature checkout remains clean.

### Testing

- The ten existing tests passed, including local HTTP and stdio, a simulated non-Google OAuth flow, and a lost-response test. Ruff checks and formatting passed. `git diff --check origin/main...HEAD` passed.
- The focused test command was `uv run --offline --no-project --with 'mcp==2.3.0' --with 'httpx2==2.18.0' --with 'pytest==9.0.2' --with ruff python -m pytest -q -p no:cacheprovider skills/mcp-client/tests`. Two added probes ran outside the feature checkout with the same packages. Both failed as described below.
- Add regression tests for the two findings and a direct check that an unknown tool cannot cause an invocation. The live Gmail compatibility check did not run.

### Code review

**MCP-R1 · Medium · Open.** The HTTP transport and `MCPClient._run` return the generic `server_request_failed` code for a rejected credential. A simulated HTTP 401 during tool discovery reproduced the issue. This fails MCP-05. Report final HTTP 401 or 403 during connection or discovery as `access_denied`. Preserve SDK OAuth negotiation on an initial challenge. Preserve the uncertain outcome when a tool call may have run.

### Security review

**MCP-R2 · High · Open.** `MCPClient._transport` and `MCPClient._run` leave SDK diagnostics active when a Python application imports the client. A malformed HTTP response that echoed a sample key caused the SDK to include that key in the application log. The terminal command suppresses those logs, but the Python interface did not pass the same privacy check. This blocks MCP-05 and branch acceptance. Keep raw SDK diagnostics out of the logs while an operation runs and preserve unrelated application logging. Add a regression with a sample secret in a malformed reply.

| Changed file | Result |
|---|---|
| `README.md` | Pass. The catalog entry changes no access. |
| `skills/CATALOG.md` | Pass. The entry describes external sign-in. |
| `skills/mcp-client/SKILL.md` | Pass. Uses trusted settings and existing user permission rules. |
| `skills/mcp-client/references/configuration.md` | Pass. The examples contain credential source names and no real values. Update the guide to match the corrected log behavior. |
| `skills/mcp-client/scripts/mcp_client.py` | Fail. MCP-R2 leaks sample credential data through an SDK diagnostic in embedded use. |
| `skills/mcp-client/tests/test_mcp_client.py` | Pass for sample data and current isolation checks. Add the missing diagnostic and access error regressions. |

### Simplification review

The three client operations use the same connection code and the approved SDK. The existing Google reader remains unchanged. There is no duplicate sign-in implementation or token store. The proposed changes belong in the existing client and tests. A new dependency is unnecessary for these fixes.

**MCP-R3 · Low · Open.** The first review missed that `references/configuration.md` presents `npx` as the only documented install method. The repository already provides install scripts and documents where each app looks for skills. The guide can point to those scripts and explain how to copy only `skills/mcp-client` when a user wants one skill. Remove the `npx` example. Keep `uv` for running the Python client. [Repository installation](../../README.md#installation) · [App skill directories](../PLATFORMS.md)

### Follow-up proposal

Approve fixes MCP-R1 and MCP-R2 in `scripts/mcp_client.py` with matching tests in `tests/test_mcp_client.py`. For MCP-R3, revise `references/configuration.md` and verify the single-skill copy in a temporary install directory. No change to the approved architecture or installer scripts is required. Repeat the required checks and review the final local commit before delivery. The earlier branch remains on GitHub at `f6fdc96`. No pull request has been verified.

**User approval and coding plan.** The user approved these three changes. Track final access rejection on the selected HTTP endpoint and keep the uncertain-result rule after a call. Limit SDK diagnostic suppression to active operations and preserve other application logs. Document the repository installers and a direct single-skill copy. Add checks for 401 and 403 rejection, successful OAuth after an initial challenge, a malformed reply containing a sample credential, continued application logging, and rejection of an unknown tool. Verify an installed copy and repeat lint, formatting, and diff checks. The main chat confirmed this plan with the review surrogate against the approved three-file change.

## Follow-up verification of commit 8433bfa

The main chat performed the checks and reviews below. They were not independent.

### Testing

**Passed.** The focused pytest command above passed 14 tests. New cases cover 401 and 403 errors, a malformed response with a sample key, logging from the host application, and rejection of an unknown tool before sending a call. The existing OAuth, replay, HTTP, and stdio checks also passed. The first attempt at diagnostic suppression still let some SDK loggers through. The corrected implementation passed the regression that reproduced the leak. Ruff lint and formatting checks passed. Git diff checks passed on the staged changes and on the committed feature diff. The live Gmail check did not run.

### Code review

**MCP-R1 · Fixed and verified.** The HTTP response hook records rejection for the matching request ID and clears it when authentication succeeds. The client reports `access_denied` before a call and preserves `tool_outcome_unknown` after a possible call. The 401, 403, OAuth, and replay tests verify these paths.

### Security review

**MCP-R2 · Fixed and verified.** `_suppress_sdk_logs` filters diagnostics from the SDK loggers loaded for the active operation. It removes its filters after the operation. The regression confirms that a sample credential stays out of logs while the app can still log during the call and the SDK can log outside it. The three-file follow-up includes the client, sample-data tests, and the installation guide. The provider skills and installer scripts are outside the feature diff.

### Simplification review

**MCP-R3 · Fixed and verified.** The guide points to the repository installer and describes copying only the skill directory. A copy to a temporary skills directory passed the documented `uv run --offline` command. No installer or dependency changes were required. The client uses the existing HTTP hooks for access errors and one logging guard for both connections.

### Delivery

The review surrogate accepted local verification of `8433bfa` against `ea65b26`. The feature checkout is clean. The earlier remote head remains `f6fdc96`. The user changed delivery to manual local merge and will handle any push. The local branch `codex/mcp-client` is ready for the user to merge into local `main`.

**Merged into local `main` — 2026-12-11:** The main chat verified that the user merged `codex/bl-053-mcp-client` (tip `6310e1f`, the keyring read-failure fix) into local `main` at merge commit `f710d5b`; `git merge-base --is-ancestor 6310e1f main` confirms the commit is in `main`. `origin/main` was still at `a1e7502` at the last fetch, so the push to the remote remains the user’s task. BL-053 is Done in the backlog at revision 246.

### Completion summary and inventory

The feature adds a fallback that lists configured MCP servers, finds tools on one server, and calls one selected tool. It prefers tools the app provides. The fallback supports Streamable HTTP and stdio and obtains credentials from the app or an approved external sign-in provider.

| File | Change |
|---|---|
| `skills/mcp-client/SKILL.md` | Adds the app-tool preference, discovery steps, and permission rules. |
| `skills/mcp-client/scripts/mcp_client.py` | Adds server configuration, discovery, invocation, and safe errors. |
| `skills/mcp-client/references/configuration.md` | Adds installation, server settings, external sign-in, and recovery examples. |
| `skills/mcp-client/tests/test_mcp_client.py` | Adds local transport, non-Google OAuth, and failure tests. |
| `README.md` and `skills/CATALOG.md` | Add the skill to the repository lists. |

In `mcp_client.py`, `main` handles terminal commands. `MCPClient.__init__` reads the trusted settings. `list_servers`, `list_tools`, and `call_tool` expose the three operations. `_transport` selects the connection and checks HTTP requests and responses. `_tools` reads discovery pages. `_run` handles invocation, timeouts, and errors. `_environment` and `_headers` supply credentials, `_redact` removes echoed values, and `_suppress_sdk_logs` filters raw diagnostics during each operation.

In `test_mcp_client.py`, `config`, `http_config`, `run`, `mcp_reply`, and `use_http` prepare local settings, run calls, and supply sample responses. `MemoryStorage` implements the SDK token and client-information callbacks for the non-Google identity test. The test cases cover server discovery, local transports, pagination, credentials, access errors, logging, redirects, unknown tools, and replay.

All required local checks passed and all three findings were fixed and verified. The live Gmail compatibility check was outside the required local checks. The user owns the pending local merge.
