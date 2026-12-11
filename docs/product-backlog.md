# Product backlog

**Revision 247 · 2026-12-11.** BL-039 is in review after approved plan revision 4 and the user-approved review fixes. Local tests and static checks cover the corrected independent skill. Live Neo4j, native OS setup, and cross-harness acceptance remain unverified. Queue revision 26 and the Memory feature order remain unchanged. BL-053 remains Done after its local merge; the user owns pushes.

**Current work:** BL-039 scope 10, review. Requirements revision 10 and solution design revision 12 were approved as APR-MEM-SD-009. Plan revision 4 records coding approval. The user approved fixes from the review on 2026-12-11. The feature branch is `codex/bl-039-memory` in `/tmp/skillsandagents-bl-039-memory`, based on `f710d5b`. No Neo4j installation or live app access ran. BL-049 remains dependent on BL-039; the full search-before-reply flow is not delivered yet.

## Epics and features

| Epic | Feature | Description | Status | Stage | Scope rev. | Queue rank | Depends on |
|---|---|---|---|---|---:|---:|---|
| EP-06 Tasks | BL-027 Read Google Tasks | Find task lists and read their tasks. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 31 | BL-052 |
| EP-06 Tasks | BL-028 Create and update Google Tasks | Save a task or change its title, notes, due date, or position. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 32 | BL-027 |
| EP-06 Tasks | BL-041 Capture tasks from several sources | Accept tasks from the user or find actions and dates in source material, starting with Gmail. Keep source references and decide when inferred tasks need review. | Proposed | Discovery | 3 | — | BL-028 for saving |
| EP-06 Tasks | BL-029 Complete and remove Google Tasks | Mark a task complete or remove a selected task. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 33 | BL-027 |
| EP-05 Memory | BL-039 Store memory as nodes and connections | Store selected facts as graph nodes with vectors, source references, time, and six typed links. Capture messages when a harness calls the independent Memory skill. Install and set up Neo4j after the user approves the exact setup plan. Let the user find, correct, and delete facts from either harness. | In Progress | Reviews | 10 | 1 | — |
| EP-05 Memory | BL-048 Capture connected sources in full | Record past and new emails, chats, bills, financial records, tasks, documents, and changes from connected sources. Link facts to source records and show coverage and gaps. | Ready | Requirements | 3 | 5 | BL-039 |
| EP-05 Memory | BL-049 Use relevant memory for requests and actions | Search memory before each supported reply. Find close nodes, expand through all links to the configured depth, compact context when needed, and keep source details. | Ready | Requirements | 3 | 2 | BL-039 |
| EP-05 Memory | BL-050 Track changes and relationships | Link records that update, support, or contradict each other. Keep current and past states and show the evidence for changes and inferences. | Ready | Requirements | 2 | 4 | BL-039 |
| EP-05 Memory | BL-051 Record assistant actions | Record successful, failed, and skipped actions. Link actions to their requests, affected records, and results. | Ready | Requirements | 1 | 3 | BL-039 |
| EP-04 Calendar | BL-020 Read Calendar | Find events and availability in a date range, including recurring occurrences. Use the approved shared Google sign-in. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 24 | BL-052 |
| EP-04 Calendar | BL-021 Create and change events | Create or edit one non-recurring event. Show the target and guest notices before confirmation. | Canceled | [Cancellation](#google-skill-work-canceled) | 2 | 25 | BL-020 |
| EP-04 Calendar | BL-022 Cancel events and manage invitations | Cancel one non-recurring event or reply to one non-recurring invitation. Show the event and action before confirmation. | Canceled | [Cancellation](#google-skill-work-canceled) | 2 | 26 | BL-020 |
| EP-07 Scheduling | BL-042 Decide how scheduled work runs | Compare reminders, recurring actions, and actions that start after an event. Decide where runs happen, what access they need, and how to pause or retry them. | Proposed | Discovery | 3 | — | — |
| EP-08 Drive | BL-023 Find Drive files | Search Drive and inspect matching files. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 27 | — |
| EP-08 Drive | BL-024 Download and export Drive files | Retrieve files in a suitable format for another skill. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 28 | BL-023 |
| EP-08 Drive | BL-025 Add Drive files | Upload a supplied file to Drive. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 29 | BL-023 |
| EP-08 Drive | BL-026 Organize and share Drive files | Organize files and change access when the user requests it. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 30 | BL-023 |
| EP-09 Contacts | BL-030 Read Contacts | Find contacts and read their details. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 34 | — |
| EP-09 Contacts | BL-031 Add and update Contacts | Add a contact or update the selected record. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 35 | BL-030 |
| EP-09 Contacts | BL-032 Remove Contacts | Remove a selected contact. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 36 | BL-030 |
| EP-03 Gmail | BL-037 Manage automatic Gmail label rules | Manage rules that apply labels to matching email. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | 23 | — |
| EP-03 Gmail | BL-038 Classify Gmail messages for review | Suggest the user’s reading, message type, and retention labels for selected messages. Confirm the group before applying labels. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | — | BL-018 |
| EP-03 Gmail | BL-016 Name the existing skill Gmail | Rename the Gmail skill and preserve access to the saved Google sign-in. | Done | [Complete](iterations/gmail-skill-rename-lifecycle.md) | 3 | 16 | — |
| EP-03 Gmail | BL-017 Retrieve Gmail attachments | List and save selected message attachments. | Done | [Complete](iterations/gmail-attachments-lifecycle.md) | 2 | 18 | BL-034 |
| EP-03 Gmail | BL-018 Organize Gmail messages | Search and read selected messages, then apply labels, archive, or star with confirmation. | Done | [Complete](iterations/gmail-organize-lifecycle.md) | 1 | 19 | — |
| EP-03 Gmail | BL-019 Write Gmail messages | Draft and send plain-text Gmail messages with confirmation. | Done | [Complete](iterations/gmail-compose-lifecycle.md) | 1 | 20 | — |
| EP-03 Gmail | BL-036 Manage custom Gmail labels | List, create, update, or delete custom labels within the approved confirmation flow. | Done | [Complete](iterations/gmail-labels-lifecycle.md) | 1 | 22 | — |
| EP-02 Banking | BL-001 Import statements and track coverage | Import statements, check saved transactions against the source, and track accounts, cards, and date coverage. | Done | Complete | 9 | 1 | — |
| EP-02 Banking | BL-009 Tag transactions and identify merchants | Apply vendor names, categories, and user tags with reusable rules. | Done | [Complete](iterations/bank-tagging-lifecycle.md) | 2 | 2 | BL-001 |
| EP-02 Banking | BL-015 Expose financial database operations | Let the assistant read and manage financial records through the approved database functions. | Done | Complete | 5 | 15 | BL-001 |
| Shared skills | BL-033 Provide shared Google sign-in | Manage one Google authorization for supported skills through the operating system keyring. | Done | [Complete](iterations/google-auth-provider-lifecycle.md) | 3 | 37 | — |
| Shared skills | BL-052 Share the Google credential reader | Keep keyring validation and access-token preparation in the Google sign-in provider. Use that reader from Gmail and make it available to other Google skills. | Canceled | [Cancellation](#google-skill-work-canceled) | 1 | — | BL-033 |
| Shared skills | BL-053 Add a general MCP client | Sign in from the installed skill, list configured servers, find tools on one server, and call one selected tool. | Done | [Delivery](iterations/mcp-client-lifecycle.md#delivery) | 3 | — | — |
| Shared skills | BL-034 Provide shared settings | Save and retrieve non-secret settings for skills. | Done | [Complete](iterations/skill-settings-provider-lifecycle.md) | 1 | 17 | — |
| Shared skills | BL-035 Correct the README skill list | Align the README skill list with the repository. | Done | Complete | 1 | 21 | — |
| EP-01 Connect skills | BL-044 Call skills together | Let skills pass results to each other. Run dependent calls in order and independent calls at the same time. Show results and retry without repeating completed changes. | Proposed | Discovery | 2 | — | — |
| EP-01 Connect skills | BL-040 Send Gmail statements to Banking | Find statement attachments from an approved source, pass saved files to the existing importer, and report imports, duplicates, and files that need review. | Canceled | [Cancellation](#google-skill-work-canceled) | 3 | — | BL-017, BL-001 |

The earlier proposed delivery order is retained below as history. Future work needs a new order. BL-041 still covers tasks from several sources, but its saving step depends on canceled BL-028 and needs a new plan before approval. BL-048's proposed Gmail pilot also needs review before approval.

## Google skill work canceled

On 2026-12-09, the user directed cancellation of Google-specific skill work because they plan to configure and use Google MCP servers. They confirmed that this means **backlog work only**. Queue revision 21 removes BL-020 through BL-032, BL-037, BL-038, BL-040, and BL-052 from active delivery. The listed former ranks remain for history. Completed BL-016 through BL-019, BL-033, and BL-036 keep their Done status. Existing skill files, local branches, the BL-052 remote branch, and past records remain; this decision does not delete code or change accounts. BL-041 and BL-048 remain proposed and need revised plans for any Google-related source or saving step. No Google MCP connection was tested as part of this backlog change.

## BL-053 MCP client discovery draft

**Approved scope revision 3.** Add one installable skill that can sign in and connect directly. It lists configured servers without connecting, lists tools on one selected server, and calls one selected tool. The user can also use an app's own tool when it is suitable.

- Use the official Python MCP SDK to connect to a local process or a remote server over HTTP.
- Support approved sign-in or credentials for Google and other providers. Keep credentials private. Report access failures and uncertain results. If a tool may have run, verify the result before repeating the call.
- Include setup examples and local tests for both connection types. Leave changes to provider skills, a separate email skill, and mandatory tests with live accounts outside this scope.

**Priority.** BL-053 was planned as a single feature with no queue rank. Queue revision 20 stayed in effect at that approval. This scope has no direct backlog dependency because it can use local test servers and does not require changes to the shared Google credential reader in BL-052. BL-044 covers actions that use several skills.

**Approval APR-MCP-BL-003.** On 2026-12-08 the user replied “yes” to scope revision 3 and single-feature planning without a queue rank. Scope revision 2 and its earlier build are in the [BL-053 lifecycle record](iterations/mcp-client-lifecycle.md#earlier-run).

**Sign-in decision APR-MCP-ARCH-004.** The user selected option B. The installed skill owns browser sign-in, secure storage, and renewal for compatible remote MCP servers. It can sign in independently of the harness. [Architecture decision](iterations/mcp-client-lifecycle.md#revised-architecture-decision)

**Earlier reset to Not Started.** On 2026-12-08 the user directed the assistant to delete all mcp-client branches and code and to mark BL-053 as not started, intending a fresh start. The earlier run is abandoned; its branches and worktrees were deleted and the remote branch was removed by the user. Only the [lifecycle record](iterations/mcp-client-lifecycle.md) is kept as an audit trail. The user later approved a restart and chose to reuse the approved revisions, as recorded in the lifecycle record.

## Google Tasks delivery plan and BL-027 requirements

1. **BL-027:** Read Google task lists and tasks through shared Google sign-in.
2. **BL-028:** Create and update tasks the user enters. Read the task back to confirm the result.
3. **BL-041:** Extract suggestions from supplied material, starting with Gmail. Decide how to prevent duplicates and when to ask before saving.
4. **BL-029:** Mark tasks complete and remove a selected task.

### BL-027 requirements revision 1

- **GT-READ-01 — List task lists.** Read all pages. Return each list ID once and report an empty result clearly.
- **GT-READ-02 — Select lists.** Read the list the user names. Ask if multiple lists match or the choice is unclear. Read multiple lists when asked and identify each failed read if others succeed.
- **GT-READ-03 — Show task details.** Show title, status, and due date when present. Preserve the due date as a date. Show notes when asked.
- **GT-READ-04 — Show open tasks by default.** Read every page. Include completed tasks when asked, including hidden completed tasks when Google returns them.
- **GT-READ-05 — Use shared Google sign-in.** Make read calls. Report missing consent, missing lists, or failed reads clearly. Keep credentials out of the output.

**Approved:** The user approved BL-027 requirements revision 1 on 2026-12-06. Baseline `7ce4f9a`. The shared sign-in currently declares Gmail permissions only. [Google sign-in skill](../skills/google-auth-provider/SKILL.md), [Google task lists](https://developers.google.com/workspace/tasks/reference/rest/v1/tasklists/list), [Google Tasks list method](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks/list).

### BL-027 architecture revision 1

**Permission decision:** The user chose to request read and write access together on 2026-12-06. Google uses one permission, `https://www.googleapis.com/auth/tasks`, to cover both. A read-only grant would limit what the saved sign-in could do and require another consent request for the first Tasks write feature. The selected grant avoids that extra request. BL-027 still uses only the `tasklists.list` and `tasks.list` methods. The later write features retain their own approvals. [Google task lists permissions](https://developers.google.com/workspace/tasks/reference/rest/v1/tasklists/list), [Create a Google Task](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks/insert).

**Components:** Add a Tasks read skill under `skills/google-tasks/`. The shared Google sign-in provider owns permission checks, consent, refresh, and saved credentials. Add a `tasks` profile that states it grants read and write access. The Tasks script checks for a usable credential in the same operating system keyring and uses only a short-lived access token in memory for requests. It returns task data and safe error messages. Credential values stay outside chat and command output. This follows the existing provider and Gmail pattern. [Provider instructions](../skills/google-auth-provider/SKILL.md), [Gmail credential reader](../skills/gmail/scripts/auth.py).

```mermaid
flowchart LR
    A[Assistant] --> P[Shared Google sign-in]
    A --> T[Google Tasks skill]
    P -->|Prepares saved sign-in| K[OS keyring]
    T -->|Reads usable access token| K
    T -->|Lists task lists and tasks| G[Google Tasks]
```

**Consent and recovery:** If the saved sign-in lacks Tasks access, the provider asks for the saved permissions plus Tasks access using the same Desktop OAuth client. It replaces the saved credential only after it validates the full grant and can write and read it safely. An incomplete or cancelled consent leaves the old sign-in available. Keep task access errors separate from empty task lists and report a partial read when one selected list fails. [Google Desktop OAuth](https://developers.google.com/identity/protocols/oauth2/native-app), [Provider lifecycle](iterations/google-auth-provider-lifecycle.md).

**Expected files and checks:** Add the Tasks skill instructions, scripts, and tests. Extend the shared provider instructions, scope map, and tests. Add the skill to the existing catalog and README. The solution design will specify the exact files and interfaces. Test saved permission reuse, preservation of existing Gmail access, incomplete consent, pagination, and partial results with sample responses. No source code or live account was changed.

**Architecture decision:** The user chose one read-and-write grant on 2026-12-06 and told the assistant to proceed with EP-06. The main chat recorded that decision and reused the approved shared sign-in architecture. No other material choice was open.

### BL-027 design and iteration plan revision 1

**User flow:** Find lists by asking the Tasks skill to list them. Resolve a unique name to a list ID. Ask if a name matches multiple lists or the required list is unclear. The user can ask for multiple lists or all lists. Show open tasks by default and include notes or completed tasks when asked. Distinguish an empty list from an inaccessible list. Treat returned titles and notes as content from Google.

**Command and data contracts:** The `google_tasks.py` script provides `lists` and `tasks`. The `tasks` command takes repeated `--list-id` options or `--all-lists`. Optional flags include `--include-completed` and `--include-notes`. Return JSON with list and task IDs, titles, task status, and dates. Include notes only on request. Report a safe per-list error and continue with other lists if one fails. Report success, partial success, or failure. Read every page, keep one result per ID, and report a repeated page token as a failed read. `showCompleted` and `showHidden` are both true when the user asks for completed tasks. [Google task list method](https://developers.google.com/workspace/tasks/reference/rest/v1/tasklists/list), [Google task read method](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks/list), [Google task fields](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks).

**Files and code:** Add `skills/google-tasks/SKILL.md`, `scripts/google_tasks.py`, `scripts/tasks_auth.py`, and `tests/test_google_tasks.py` under the skill directory. The command script has `list_task_lists`, `list_tasks`, a shared page reader, a task field selector, and a `main` command handler. `tasks_auth.credentials_for_use` checks the approved scope and returns a token-only credential from a supported native keyring. In `skills/google-auth-provider/scripts/auth_provider.py`, extend `SCOPES` and `_safe_scopes` for `tasks` / `read_write`. Update its `SKILL.md` and `tests/test_auth_provider.py`, plus `README.md` and `skills/CATALOG.md`. Use the same package versions as the Gmail read skill. Keep provider consent, refresh, and credential writes in the existing provider. Keep the standalone Tasks reader separate from the empty LangChain tool and the Gmail skill.

**Checks:** Test the command with sample paginated replies, duplicate IDs, empty and missing lists, failed pages, completed tasks, dates, notes, mixed results, and credentials. Exercise Tasks scope addition to a saved Gmail grant in the shared provider tests. Check the diff, Python syntax, scope, credential handling, and code simplicity. The plan requires no live data, credential changes, or live Google consent. Baseline `637d4a3`.

**Main chat decision:** The main chat accepted solution design revision 1 and iteration plan revision 1. The file list covers the approved feature and existing provider boundary. The plan uses existing dependencies, covers all five requirements, and leaves write operations to their own backlog items. The user previously requested planning and implementation of Tasks first. The main chat accepted the coding plan for BL-027 only.

### BL-027 verification and completion

- **Testing:** Passed 155 tests across Google Tasks, shared Google sign-in, and the Gmail read and auth tests. The successful invocation was `uv run --offline --no-project --python 3.13 python -m pytest -q -p no:cacheprovider skills/google-tasks/tests skills/google-auth-provider/tests skills/gmail/tests/test_auth.py skills/gmail/tests/test_gmail.py`. It used the pinned direct packages from the read-only local cache on `PYTHONPATH`. The initial install attempt hit a cache error. The first run that reached test execution found two over-permissive test doubles, which were corrected before the passing run. The check covered all five requirements using samples. The bundled Google client also constructed both expected read requests without sending them.
- **Code review:** The main chat checked list and task pagination, duplicate IDs, completed task flags, date output, and partial results. The skill asks about ambiguous list names and sends exact list IDs to the script. Changed Python files passed syntax checks and `git diff --check` passed.
- **Security review:** The Tasks script makes only list calls and returns safe errors. Its credential reader uses the supported native keyring and builds an access-token-only credential. The provider change registers and reports the approved scope and has a test for preserving the Gmail grant. Test files use sample values. The skill instructions treat task content as data and require the provider's consent process. The catalog, README, and backlog list the feature without adding account access.
- **Simplification review:** The page reader serves both list methods. The skill follows the existing provider design and uses a small task-specific credential reader to keep installed skill directories independent. The CLI accepts list IDs and leaves name selection in the skill instructions.
- **Completion:** The main chat accepted BL-027 and performed the checks. The checks were not independent. The skill was not installed into a user harness, and no live account was accessed. BL-028 is the next Tasks feature and still has its existing requirements stage.

### BL-027 follow-up design finding

**Fixed and verified locally · Simplification and design.** The original Tasks and Gmail readers repeated the native keyring check, token parsing, and expiry handling. The approved Google sign-in requirements assign authentication code to the shared provider. The previous review checked the Tasks reader against its local design and missed that earlier decision. The branch now has one shared credential reader. The main checkout retains the original local changes. [Approved sign-in requirements](iterations/google-auth-provider-lifecycle.md#requirements-and-acceptance-criteria).

**Approved correction:** The user approved adding the Gmail reader and tests to the correction. Put one in-process reader in the provider and use it from Gmail and Tasks. Keep each caller's required permission as an input. Preserve the existing keyring entry, consent and refresh flow, error codes, and token safety. Compare the installation paths and verify that each installed skill can call the reader.

**Design and coding plan:** Reuse the provider's keyring checks and scope comparison in a small provider module used by both clients. The current install scripts place Google skills in sibling directories, so each client can use the module directly. Keeping the local readers would require three edits to change keyring validation. A command that returns a token would expose it to shell output. One provider module keeps the validation in one place and passes a short-lived credential only within the Python process. Keep the provider's command and Tasks and Gmail command contracts. Remove the two former reader files. The main chat accepted this plan within the approved scope.

**Files and checks:** The correction covers the provider's instructions, script, shared credential module and tests, the Gmail reader, caller and tests, and the Tasks reader, caller, instructions and tests. The pull request also carries the locally verified BL-027 skill and its catalog entries. Verify the existing Gmail read and modify scopes, Tasks access, denied or expired grants, the shared keyring, safe error output, and installed sibling skill discovery. Feature branch `codex/bl-027-shared-google-credentials` uses `origin/main` at `ddb0952` in `/tmp/bl-027-shared-google-credentials`. Other work remains outside the feature branch.

**Verification and delivery:** Local commit `99705d5` includes only BL-027 and its approved correction. The main chat ran the following checks. The reviews were not independent.

- **Testing — Passed:** 158 focused offline tests across Tasks, the provider, and Gmail auth, read and setup. The first run found three failures caused by an expiry format the old Gmail reader accepted. The shared reader now accepts it and all 158 tests passed. Tests also ran both scripts from temporary installed sibling skill folders. The separate Gmail network-check test file imports a module absent on the branch baseline. No live account was used.
- **Code review — Passed:** The provider and both service scripts use one keyring entry and the same scope checks. The service commands and error codes are preserved. Syntax and Git diff checks passed.
- **Security review — Passed:** The shared reader validates the native keyring, required permission, and token expiry. It returns an access-token-only credential within Python. The provider retains consent and refresh. No open finding in the reviewed change.
- **Simplification review — Fixed and verified:** Both service scripts call one reader in the provider. The earlier Gmail reader moved to the provider, and the separate Tasks reader is absent from the branch. Changing the saved credential lookup now requires one code change.
- **Delivery — Blocked:** Automatic approval review rejected the branch push. Its reason was that the GitHub destination was not verified as trusted and approval of the code correction did not clearly authorise sending it there. No pull request exists for this feature branch. Next decision is explicit approval to push this commit to `mayankberi1/SkillsandAgents` and open its pull request into `main`.

### Separate credential and Tasks delivery

The user approved delivery to `mayankberi1/SkillsandAgents` and asked to separate the two changes. BL-052 scope 1 covers the approved provider and Gmail work. It gets a separate branch from `origin/main` at `ddb0952`. BL-027 retains the Tasks skill, its Google permission, tests, and catalog entries. It will use the shared reader after BL-052 reaches `main`. The original combined branch and its test record remain available as evidence.

- **BL-052 credentials:** Commit `9397d57` was pushed to `origin/codex/bl-052-google-credentials`. The credentials-only diff changes the provider and Gmail. The main chat ran 149 focused offline tests and confirmed one credential reader and no Tasks scope in this branch. `git diff --check` passed. Git confirmed the remote branch and found no pull request ref for the commit. The terminal has SSH access for Git operations and no GitHub CLI or HTTPS credential to create the pull request. [Pull request form](https://github.com/mayankberi1/SkillsandAgents/pull/new/codex/bl-052-google-credentials).
- **BL-027 Tasks:** The diff between `9397d57` and the already tested combined commit `99705d5` contains the Tasks skill, its scope, tests, and catalog entries. `git apply --check /tmp/bl-027-tasks-only.patch` passed against the credentials branch. The fetched `origin/main` still points to `ddb0952`. Wait until BL-052 reaches `main`, then apply and verify this diff on a fresh branch from the target branch.

## EP-05 Memory discovery draft 4

**Status:** EP-05 scope revision 10 and queue revision 26 approved on 2026-12-11. The user selected Deep Agents and OpenCode as harnesses for the first shared Memory skill, facts and source links, and retention until deletion. The user approved BL-039 scope 10, BL-049 scope 3, BL-051 scope 1, BL-050 scope 2, and BL-048 scope 3 in this order. The user selected Neo4j Community in architecture. Requirements revision 10 and solution design revision 12 are approved. Plan revision 4 and the review fixes are approved; implementation remains under review. The user clarified that the build uses an independent skill and Python scripts, not app plug-ins or LangChain code, and that the skill must work across operating systems. Each full turn searches before the model answers, adds related nodes to context, reuses those nodes for link proposals, then saves supported new or changed facts and links in one `save_nodes` transaction before the harness returns the reply.

**Outcome:** Each connected app can send the events it exposes with permission. Memory selects useful facts from those events, saves their source links, and lets the user find, correct, and delete saved facts. The first trial uses Deep Agents and OpenCode. The user selected all connected chats, including private chats when an app exposes them and the user has connected that app. Memory does not save full messages, full tool results, passwords, tokens, or payment numbers in this trial. Saved facts and links remain until the user deletes them. Deleting a Memory fact does not delete its original source. If source access ends, Memory marks its link unavailable. These limits are part of the proposal for approval.

| Approved Memory rank | Item | First result | Depends on |
|---:|---|---|---|
| 1 | BL-039 · scope 10 | Save selected facts as graph nodes with vectors, source references, time, and six typed links. Capture messages when Deep Agents and OpenCode call the independent skill. Find, correct, and delete facts from either harness. Let the user configure the embedding endpoint and model and rebuild vectors safely when the model changes. Install and set up Neo4j after approval of the exact plan. | None; implementation review and live acceptance remain open. |
| 2 | BL-049 · scope 3 | Before each supported reply, find close nodes, expand through all links in both directions to the chosen depth, and compact context when needed. The harness gives this context to the model. After it prepares its reply, the model saves supported new or changed facts and links before the harness returns the reply. | BL-039. |
| 3 | BL-051 · scope 1 | Record successful, failed, and skipped assistant actions with links to requests and results. | BL-039. |
| 4 | BL-050 · scope 2 | Show later changes, supporting records, and conflicting claims without losing earlier states. | BL-039. |
| 5 | BL-048 · scope 3 | Add past records and new records from connected sources, report coverage and gaps, and choose the first source in its own discovery stage. The former Gmail-only pilot is withdrawn. | BL-039 for the shared record. |

**First check:** Save a selected house-repair fact from a Deep Agents chat, including work by one delegated agent. Find it from OpenCode with a source link. Correct it in OpenCode and check the new value in Deep Agents. Delete it and check that neither app returns it. Repeat one event and check that Memory keeps one fact. Check a failed action and a source link after access ends. Report missing event types instead of claiming full capture.

**Evidence and limits:** [Deep Agents documents event streams for main and delegated agents](https://docs.langchain.com/oss/python/deepagents/subagents#streaming). [OpenCode documents an event stream](https://opencode.ai/docs/build/sdk/#stream-events) and [server plugins](https://opencode.ai/docs/build/plugins/). [MCP documents context exchange](https://modelcontextprotocol.io/docs/learn/architecture); it does not supply automatic chat capture by itself. The repository has a [user-profile skill](../skills/user-profile/SKILL.md) for stated profile facts and an empty `tools/memory.py`; BL-039 must avoid duplicate profile facts. No live event capture, source access, deletion, or two-app test has run. During design, choose where the shared Memory process runs and verify the actual event fields and access rules in both app versions.

**Approval proposal:** Approve candidate EP-05 revision 6 and the five named scope revisions above, with the proposed Memory order, as queue revision 22. This would make BL-039 Ready for requirements; it would not approve architecture, implementation, or live access. Keep all other proposed items out of the queue. The source and retention rules above are part of this approval target.

**Approval APR-MEM-BL-001:** The user replied “Approved. Build the architecture.” The approved list and policy are recorded above. BL-039 moved to requirements; the main chat then checked its requirements against this approved scope. Architecture work is requested, but no architecture choice or implementation has been approved yet.

**Architecture decision update — 2026-12-10:** At the user's request, the architecture review selected a local Neo4j Community database. This decision does not change the approved scope by itself. The user then asked for a Memory build backlog. [Proposal 224](iterations/memory-build-backlog.md) keeps queue revision 22 unchanged and proposes BL-039 scope 7 and BL-049 scope 3. Those scope updates await approval.

**Backlog approval APR-MEM-BL-002 — 2026-12-10:** The user approved BL-039 scope 7, BL-049 scope 3, the delivery slices, and the proposed defaults in [Memory build backlog revision 224](iterations/memory-build-backlog.md). EP-05 moved to scope revision 7 and queue revision 23. The approved order and ranks did not change. BL-039 is active at requirements. This approval does not approve implementation, app access, or Neo4j installation.

**Backlog approval APR-MEM-BL-003 — 2026-12-11:** The user approved BL-039 scope 8 and requirements revision 4. Queue revision 24 keeps the approved Memory ranks and order. BL-039 is active at solution design; BL-049 waits for BL-039. The approved additions let the user configure the embedding endpoint and model, use Ollama on a private IP or host name, use an OpenAI-compatible embedding API, store API keys in the operating-system keyring, limit access to private endpoints, and rebuild vectors safely when the model changes. This approval permits solution design only.

**Backlog approval APR-MEM-BL-004 — 2026-12-11:** The user approved adding `SUPPORTS`, `CONTRADICTS`, and `RELATED_TO` to BL-039. This sets BL-039 and EP-05 to scope revision 9 and queue revision 25. The feature order and ranks do not change. Requirements revision 6 is approved. Broad conflict analysis remains in BL-050. This approval permits solution design only.

**Backlog approval APR-MEM-BL-006 — 2026-12-11:** The user approved Neo4j installation and setup after approval of each exact plan. This sets BL-039 and EP-05 to scope revision 10 and queue revision 26. The feature order and ranks do not change. Requirements revision 7 is approved. This approval permits solution design only.

**Solution design approval APR-MEM-SD-007 — 2026-12-11:** The user approved BL-039 solution design revision 7. This permits iteration planning only; it does not approve implementation, installation, or live app access.

**Iteration plan approval APR-MEM-PLAN-001 — 2026-12-11:** The user approved BL-039 iteration plan revision 2. This permits a coding plan only; it does not approve code changes, tests, installation, or live app access.

**User clarification — 2026-12-11:** The user clarified that the deliverable is an independent Memory skill with accompanying Python scripts. The harness model calls the skill using harness instructions. Do not add LangChain tool code or an OpenCode plug-in. This changes the solution design and invalidates iteration plan revision 2 and coding plan revision 1. No dependency or code change was approved.

**User clarification — 2026-12-11:** For every user prompt, search memory first and add related nodes to the model context. After the model uses that context, save supported new or changed facts before the harness returns its reply. This uses approved BL-049 scope 3 for search and context. It keeps the approved queue order: BL-039 capture first, then BL-049 adds per-message search and context. Both features are needed for the full turn flow.

**User clarification — 2026-12-11:** Use the nodes returned by the first prompt search when the model proposes links for new facts. Do not search for related nodes again during the same turn.

**User direction — 2026-12-11:** The Memory skill must work independently of the operating system. Revise the requirements and design so the skill uses one command interface across operating systems and setup uses platform-specific methods. The Ubuntu-only limit in iteration plan revision 3 was rejected; that plan is superseded.

**Approval — 2026-12-11:** The user approved requirements revision 9 and solution design revision 11. Iteration planning is the next stage. This approval does not permit coding, tests, installation, or live app access.

**Approval APR-MEM-SD-009 — 2026-12-11:** The user approved requirements revision 10 and solution design revision 12. The next stage is a new OS-independent iteration plan for BL-039. This approval permits iteration planning only; it does not approve coding, tests, installation, or live app access.

## EP-05 Memory discovery draft 3

**Status:** Proposed. Backlog revision 195 follows the user’s direction to make Memory a shared record for any AI harness, with explicit support for LangChain Deep Agents. Draft 3 replaces the Codex-only first proposal. Drafts 1 and 2 record earlier options.

**Outcome.** Every connected harness sends the messages, actions, outcomes, and delegated work that it can expose with permission. Memory records the source activity, updates what it knows from that evidence, and returns relevant context to any connected agent before it plans or acts. This gives the user continuity across chats, agents, and apps. A Memory skill can give the user direct controls to inspect, correct, and forget records.

| Part | Proposed job |
|---|---|
| Connection to each harness | Send user and assistant messages, tool requests and outcomes, and subagent activity. Identify the harness, session, agent, parent task when known, and event. Use the harness’s supported event stream, plugin, or hooks. |
| Shared event history | Keep the activity and its source information. Link actions to their requests and results. Handle retries without duplicates and report missing coverage per harness. |
| Shared knowledge | Use evidence to add or correct facts, keep changes over time, and mark inferences. A failed action records an attempt. A confirmed result can also update the state of the affected record. |
| Recall | Give agents relevant facts and prior actions before they plan or act. Show the source and apply the user’s access rules across harnesses. |

**What any harness means.** Use one shared interface for capture and recall. An integration can capture only what the app exposes with permission. Publish which event types each integration captures, which it can import later, and which it cannot see. For example, a tool-only MCP connection can offer recall or explicit writes. Automatic capture requires the app to send its events. [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture), [Agent Client Protocol session updates](https://agentclientprotocol.com/protocol/prompt-turn), [Codex hook coverage](https://learn.chatgpt.com/docs/hooks#tool-coverage).

**First proposed delivery.** Use Deep Agents and one different harness with the same event format and Memory store. Recommend OpenCode as the second harness because this repository already supports it and OpenCode documents server plugins. Deep Agents documents separate streams for its main agent and each subagent, including their messages, tool calls, and output. Check the actual events in the target versions. The Agent Client Protocol could provide a common connection for compatible apps. Check it against the direct integrations before selecting it. [Deep Agents subagent streams](https://docs.langchain.com/oss/python/deepagents/subagents#streaming), [OpenCode plugins](https://opencode.ai/docs/build/plugins/), [supported installation targets](PLATFORMS.md).

**First end-to-end check.** Tell Deep Agents where to file house repairs. Let a subagent create a test task. In the second harness, ask what happened. Memory should return the preference and the task result, with a link to the originating chat and subagent action. Repeat with a failure and a retry. Verify that the failed attempt stays in the history, that it never appears as a completed task, and that event replay creates no duplicates. Report which events each harness could supply. No live integration has been tested.

**Approval proposal.** BL-039 candidate scope 6 covers the shared record and the two-harness proof. Use BL-051 for the full action history, BL-049 for recall across skills, BL-050 for changes and conflicting evidence, and BL-048 for past records and connected data sources. The backlog preserves the existing IDs and queue. Before scope approval, confirm the second harness and the policy for original content, credentials, private chats, and retention. This repository distributes skills and tools. Decide where a shared Memory process belongs during architecture.

## EP-05 Memory discovery draft 2 (history)

**Status:** Proposed. Backlog revision 194 records the user's direction to check every chat message and action for a memory update. Draft 2 replaces the save-on-request proposal for the first release. Draft 1 remains below for reference.

**Proposed approach.** Use automatic event capture and a shared Memory component. Each event goes to Memory, which decides whether to add a fact, update a fact, record an action result, or leave memory as it is. Keep a source reference with each saved update. A skill gives the user commands to inspect, correct, or forget memory.

| Option | What it covers |
|---|---|
| Skill | Gives the user direct control. It runs when called and cannot provide automatic coverage on its own. |
| Hooks | Observe user prompts, the last assistant message at turn end, and supported tool calls and results. Codex documents gaps for hosted tools such as web search. |
| Agent event stream | A client that uses Codex App Server can receive user messages, assistant commentary and replies, and supported action events with results. Access from the current desktop app still needs verification. |

**Evidence.** Codex documents `UserPromptSubmit`, `Stop`, and tool hooks. It also documents which tools bypass these hooks. App Server documents separate items for user messages, assistant messages, and tool actions. These findings come from public documentation. The main chat did not run event capture or inspect live chat data. [Codex hooks](https://learn.chatgpt.com/docs/hooks#tool-coverage), [Codex App Server](https://learn.chatgpt.com/docs/app-server#items).

**First proposed item.** BL-039 candidate scope 5 checks automatic capture in one Codex project and sends user messages, assistant messages, and available tool results to Memory. Measure coverage before choosing hooks alone or adding an event stream. Use a normal reply, a progress message, a successful tool call, a failed tool call, and an interrupted turn. Check that repeated delivery creates one record and that known gaps appear in the result. For example, a successful task creation can update memory from the tool result. A failed attempt can record a failure. A message with no lasting information can leave memory as it is.

**Related items.** BL-051 owns the full action history, including skipped actions and links to the affected records. BL-048 owns past records and capture from connected sources. BL-049 owns recall for other skills. BL-050 owns broader changes and conflicts. The existing item IDs and queue entries still apply.

**Open decisions.** Start with local Codex Desktop in one project, or include other apps and devices in the first release? Should Memory keep a copy of each original event, or keep selected updates with references to the originals? Confirm whether inferred facts can update memory automatically or need review. Those choices affect access, retention, and the first release's coverage.

**Earlier approval proposal.** BL-039 candidate scope 5 in backlog revision 194. Draft 3 is the current proposal.

## EP-05 Memory discovery draft 1 (history)

**Status:** Proposed. Backlog revision 192 adds this draft to revision 191. The user confirmed broad capture from connected sources and a model that links records. This draft proposes a first release for one user on one computer. The user still needs to choose how the first release saves records and where it can use them. [Prior Memory decisions](product-backlog-history.md#research-to-use-during-shaping).

### Proposed delivery order within Memory

| Rank | Item | Proposed result |
|---:|---|---|
| 1 | BL-039 · candidate scope 4 | Save records on request and find them in a later chat. Show their source and date when available. Let the user correct or forget them. Link records the user identifies as related. |
| 2 | BL-049 · scope 2 | Find relevant memory for the assistant and other skills. Show which records it used and check access before use. |
| 3 | BL-050 · scope 2 | Track changes and conflicts. Show the current fact, its history, and the source for each claim. |
| 4 | BL-051 · scope 1 | Record what the assistant did, including failed and skipped actions. Link the result to the request and affected record. |
| 5 | BL-048 · scope 2 | Start full source capture with one approved source. Gmail is the proposed pilot because the repository already has a Gmail read skill. Report the date range, gaps, and failures. Check that a repeated import creates no duplicate records. Expand to other approved sources after the pilot. |

### Candidate scope for BL-039 revision 4

- **Problem and outcome.** Users repeat notes, preferences, and decisions across chats. Give them a way to save these records, find them with source references, and control their future use.
- **First release.** Save items when the user asks. Store notes, preferences, decisions, and references the user supplies. Give each item an ID. Record when the user saved it and its source and source date when available. Let the user link two items, search and list saved items, correct an item, and forget it. Reuse existing profile information where appropriate and avoid saving a second copy of the same profile fact. [User profile skill](../skills/user-profile/SKILL.md).
- **First check.** Save a note about a house repair and link it to a preference for the Home task list. In another chat on the same computer, find the note and follow the link to the preference. Correct the list name and check that search returns the new value. Forget the preference and check that search and linked records stop returning it. The original source keeps its own copy, if it has one.
- **Later items.** BL-049 handles recall for other skills. BL-050 handles broader change history and conflicts. BL-051 handles action records. BL-048 handles automatic capture, past records, and imports. Keep account credentials outside Memory. Storage format and service choice remain open.

### Evidence and limits

- The repository has a Markdown-based User Profile skill and an empty `tools/memory.py` file. The five existing Memory items cover the proposed work. Keep their IDs and use BL-039 for the first release. [User Profile skill](../skills/user-profile/SKILL.md), [Memory tool](../tools/memory.py), [prior feature list](product-backlog-history.md#feature-list).
- Supermemory documents source records, derived facts, and relationships that track updates. ChatGPT documents user controls for correction and deletion and explains what can remain in the original source. These examples inform the proposal to keep evidence links and show the effect of “forget.” [Supermemory](https://supermemory.ai/product/), [ChatGPT Memory](https://help.openai.com/en/articles/8590148-memory-in-chatgpt).
- Claude Code documents project memory across sessions. LangChain documents memory across chats with storage groups that can use a user or organization ID. These examples inform the questions about project access and storage. [Claude Code memory](https://code.claude.com/docs/en/memory), [LangChain long-term memory](https://docs.langchain.com/oss/python/langchain/long-term-memory).
- The main chat reviewed repository records and public documentation. Search quality, import coverage, source access after disconnection, and deletion from stored copies still need verification. No live system or account was tested.

### Decisions and approval proposal

1. Should the first release save on request, import selected Gmail messages and link them to tasks, or start full capture from one source? The draft recommends saving on request to check the memory controls first.
2. Should memory work on one computer across chats or across devices from the first release? The draft recommends one computer.
3. Before BL-048 approval, decide which Gmail records and dates to include, whether to keep source copies, and what happens when access ends or the user forgets an item.

The original approval proposal was **BL-039 scope revision 4 in EP-05 Memory discovery draft 1, backlog revision 192**. Draft 2 is the current proposal.

## EP-04 Calendar revision 4 approval

On 2026-12-06, the user approved EP-04 revision 4, BL-021 scope 2, and BL-022 scope 2 as proposed in discovery draft 1, backlog revision 193. Revision 196 records the approval. The epic requires BL-020 scope 1 and both approved write scopes. BL-021 and BL-022 are Ready at Requirements and depend on verification of BL-020. Queue revision 20 continues at the existing ranks.

The user asked to proceed to the next stage and chose one grant for reading and writing. Revision 197 records BL-020 requirements revision 2 and architecture revision 2 as approved. BL-020 is active at solution design. [BL-020 decision record](iterations/calendar-events-read-lifecycle.md#access-decision-and-architecture-completion).

## EP-04 Calendar discovery draft 1 (history)

Backlog revision 193 added this draft to revision 192. It proposed EP-04 revision 4, based on [EP-04 revision 3](product-backlog-history.md#proposed-epic-order). See the [approval record](#ep-04-calendar-revision-4-approval) for current status.

**Outcome:** Find events and available time in Google Calendar. Create or change a selected event, cancel an event the user can cancel, and reply to an invitation for the signed-in user.

### Proposed delivery order within Calendar

| Rank | Approved queue rank | Item | Proposed result |
|---:|---:|---|---|
| 1 | 24 | BL-020 · scope 1 | Search the calendars Google lists for the signed-in account. Show events and recurring occurrences in the requested dates. Show busy times as “unnamed” when details are unavailable. Verify this read before either write item. [Approved requirements](iterations/calendar-events-read-requirements.md). |
| 2 | 25 | BL-021 · candidate scope 2 | Create or edit one non-recurring event on a calendar the user can change. Support timed and all-day events. Show the target and any guest notifications before confirmation. Use the calendar's default reminders for new events and keep existing reminders on edits. Depends on BL-020. |
| 3 | 26 | BL-022 · candidate scope 2 | Cancel one non-recurring event the user can cancel, or accept, decline, or mark Maybe on one non-recurring invitation for the signed-in user. Show the event and action before confirmation. Depends on BL-020. |

**Proposed completion check:** Read a date range with timed, all-day, and recurring events. Check that Calendar shows each occurrence in range and identifies a calendar it could not read. On test calendars, create and edit one event, cancel a selected event, and reply to an invitation. Read back each result and check which guests received notices.

### Evidence and limits

- The current backlog has three Calendar items. BL-020 has approved requirements and is parked at architecture. BL-021 and BL-022 are Ready at scope 1. The BL-020 lifecycle names BL-036 as active when Calendar was parked. The current backlog records BL-027 as complete and BL-028 as the next Tasks feature. [BL-020 lifecycle](iterations/calendar-events-read-lifecycle.md).
- CALR-007 calls for read-only Google permissions. The later access plan follows the user's request to prepare for future event creation and proposes a permission that also allows edits and deletions. The plan keeps BL-020's actions read-only. Resolve the difference before approving architecture revision 2. The shared sign-in provider in this workspace has Gmail and Tasks profiles. `tools/calendar.py` is empty. [Approved requirements](iterations/calendar-events-read-requirements.md), [pending access plan](iterations/calendar-events-read-architecture.md), [shared sign-in code](../skills/google-auth-provider/scripts/auth_provider.py), [Calendar tool file](../tools/calendar.py).
- Google documents separate permissions for listing calendars, reading or editing events, and reading busy times. Google can list recurring occurrences and return busy periods without titles. Calendar discovery depends on the calendars that Google returns for the account. [Calendar permissions](https://developers.google.com/workspace/calendar/api/auth), [calendar list](https://developers.google.com/workspace/calendar/api/v3/reference/calendarList/list), [event list](https://developers.google.com/workspace/calendar/api/v3/reference/events/list), [busy times](https://developers.google.com/workspace/calendar/api/v3/reference/freebusy/query).
- Google documents different operations for one occurrence and for a whole series. An invitation reply can reach the organiser. Google also warns that suppressing guest notices can affect whether events appear on external calendars. These points support starting with non-recurring events and showing guest effects before confirmation. [Recurring events](https://developers.google.com/workspace/calendar/api/guides/recurringevents), [invitations](https://developers.google.com/workspace/calendar/api/concepts/inviting-attendees-to-events), [guest notifications](https://developers.google.com/workspace/calendar/api/v3/reference/events/insert).
- BL-043 already covers a combined Calendar and Tasks daily plan in backlog history. Use that record for combined planning if requested. This draft assumes that recurring event changes and custom reminders can wait. The main chat reviewed repository records and official Google documentation. Account access, invitation delivery, and shared-calendar behaviour still need live checks. [Daily plan proposal](product-backlog-history.md#bl-043--daily-plan).

### Decisions and approval proposal

1. When should BL-020 resume? BL-027 is complete. The draft recommends keeping Calendar parked until the user asks. Reviewing Calendar access now would need an explicit decision.
2. Should the first write release cover only non-recurring events and invitation replies, or also recurring events and custom reminders? The draft recommends starting with non-recurring events. Requirements would define when guests receive notices and which cancellations and invitation replies the user can make.

If the user accepts these defaults, approve **EP-04 candidate revision 4, BL-021 candidate scope 2, and BL-022 candidate scope 2 in Calendar discovery draft 1, backlog revision 193**. Only the approved write scopes become Ready. BL-020 scope 1 stays parked until the user asks to resume it. Queue revision 20 stays in effect. Calendar access, write requirements, and development require separate decisions.

## History and shaping notes

- **Memory:** Record available items and changes from connected sources. Keep the source records and link them to facts and assistant actions. Shape source order, access, retention, and how to test coverage and recall. [Memory research and prior decisions](product-backlog-history.md#research-to-use-during-shaping).
- **Scheduling:** Discuss which jobs should run, where they run, and their access before selecting a runner. [Scheduling research and prior decisions](product-backlog-history.md#research-to-use-during-shaping).
- **Earlier proposals:** BL-043 and BL-045 remain examples for shaping. BL-046 and BL-047 remain in draft history. [Prior drafts and approvals](product-backlog-history.md), [retired items](iterations/retired-backlog-items-revision-10.md).
