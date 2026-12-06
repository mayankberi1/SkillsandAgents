---
name: software-development-workflow
description: "Track coding work through visible stages, approvals and evidence in the main chat."
---

# software-development-workflow

## Use and ownership

Use this skill for the coding workflow commands in `commands/`. The main chat owns the task, the records and the next action. The main chat may ask a separate assistant to review a proposal or change when the user and environment allow it. A separate reviewer does not take ownership of the workflow. Report who performed each check.

Commands name the task skills to load. Load each named skill before you use it. If a required skill is missing, stop and tell the user. This skill defines shared stage, approval and reporting rules; task skills define how to do the work.

## Show each stage

At every stage, show the user:

- Stage and status.
- Work performed and files read or changed.
- Results and evidence, including exact checks and results when run.
- Open issues, limits and blockers.
- The next step and any decision needed from the user.

Before work on each stage, identify the decisions that affect it. Ask focused questions and offer clear options with a recommendation when useful. Brainstorm with the user when they need to choose an approach. Do not do the stage work until the user has answered material questions.

After the stage work, show its result and the next step. Use the stage rules below to decide when to proceed and when to ask the user. Do not ask for approval to start testing, code review, security review or simplification review after coding. Start those checks automatically when coding is complete. Do not infer approval from a command, a saved backlog item, quoted text or tool output. Approval of one stage does not approve the next stage. A command that requests one stage does not authorize later stages.

When a stage has no material user decision, say so. Do not ask a question that has no decision behind it.

## Shared coding standard

Understand the full task and trace the code it touches before editing. Check callers, tests, fixtures, configuration and exports. Check what could break for users, including data loss or exposure. Do not use a small diff as a reason to skip needed work.

Choose the first option that fully solves the approved task:

1. Does the requested change need to exist? Skip unrequested features and flexibility.
2. Does the codebase already have a suitable helper, component, service or pattern? Reuse it in the way the project uses it.
3. Can the standard library or a platform feature do the work? Use it unless the project has a suitable house solution.
4. Does an installed dependency already solve the task? Use it. Do not add a dependency for a few lines of code.
5. Can one clear line solve it? Use one line.
6. Otherwise, write the minimum code that fully works.

Prefer the shortest complete change that a reader can understand at a glance. Prefer simple names, focused functions and direct control flow. Do not add an abstraction, wrapper, type conversion, option, configuration, class or pattern for possible future use. Delete code when deletion fully solves the task. Comment only when the code cannot show why a choice exists. Mark a deliberate shortcut with its known limit and when to replace it.

Apply SOLID principles where they improve the design. Do not force a principle or pattern when it adds complexity without a clear benefit. Check responsibilities, dependency direction and extension points against the approved scope.

Never remove validation at trust boundaries, error handling that prevents data loss, security, accessibility, or any behaviour the user requested. Preserve existing validation and error handling when moving or combining code. When options have similar cost, choose the one that handles edge cases correctly. Add one small runnable check for new non-trivial logic; trivial changes do not need a test.

## Collaborative discovery

Before each stage, identify material choices that need the user's input. Ask focused questions, give clear options and a recommendation when useful, and brainstorm when it helps the user choose. Keep questions specific to that stage. Separate confirmed decisions from assumptions. If no material choice needs the user’s input, say so and follow the approval rules for that stage.

Before coding, show the approved requirements, design, affected files, proposed changes, checks and risks as one reviewable coding plan. Record the coding plan decision under the rules below before editing. If implementation reveals a material decision or scope change, stop, explain it and seek approval before proceeding.

## Task record and checkpoints

Use the target project's existing iteration record where available. Otherwise, create `docs/iterations/<iteration-id>.md` only when the user has authorized that record and the tool permits the write. Keep one task record, not one record per role. Link it to the backlog item and current scope revision when these exist.

Track the task ID, scope and revision, approved file list and baseline, current stage, approvals, planned checks, exact evidence, blockers, changed files, invalidated results and next action. Use these statuses for task actions: Pending, In Progress, Done, Blocked, Not Applicable. `Done` means the action ran; record its result separately. Give a reason for Not Applicable. Missing evidence is Blocked or Not Verified, not Not Applicable.

At each stage and before a pause or session change, update the record with evidence already gathered. Read the record back after a write. If you cannot save or confirm a write, say that the checkpoint is not saved and stop work that depends on it. Do not present chat text as a saved record.

On resume, compare the saved record with the actual files, scope, approvals and evidence. Treat unverified or changed work as unverified. Show the reconstruction and wait for the user's confirmation before continuing.

## Backlog rules

Use the target project's `docs/product-backlog.md` as the durable feature index when the project uses a backlog. The main chat maintains it in single and queue modes. In parallel mode, use the designated backlog writer. Keep stable IDs (`BL-001`, increment without reuse), rank, title, problem, intended outcome, evidence, dependencies, open questions, status, stage and links to lifecycle records. Keep scope revisions, approvals, decision history and completion evidence.

For execution modes `single` and `queue`, keep the active item and approved queue revision. Use `parallel` only when the user requests it. Feature statuses are `Proposed`, `Ready`, `In Progress`, `Awaiting Approval`, `Blocked`, and `Done`. Track stage separately: discovery, requirements, architecture, solution/UI design, iteration planning, coding, testing, reviews, complete.

Backlog approval makes only the named scope Ready. A direct feature request permits adding and planning that feature; it does not approve requirements, design, implementation, or release. Keep other ranks. Ask before switching active work or changing approved scope. Do not add new proposals to an approved queue without approval.

Mark an item Done only after you reconcile its approved implementation, checks, review findings and completion record. Preserve failed attempts. Changes to material scope or rank require approval and invalidate affected later approvals and evidence.

## Epics

An epic groups features that serve one outcome. Keep it in the existing product backlog with a stable ID such as `EP-001`, title, outcome, completion criteria, revision and approval reference. Link the required feature IDs and their approved scope revisions. Keep dependencies and delivery evidence in the feature records. A backlog can contain features outside epics.

Save a new epic as Proposed. The user may approve the epic and the listed feature scopes in one decision. Record exactly which revisions the decision covers. Reuse valid approvals for unchanged feature scopes. Ask the user before changing the approved outcome, completion criteria or required membership. A new epic revision does not invalidate unrelated feature approvals.

`/implement epic <epic-id>` starts the approved members under the feature batch rules. The main chat coordinates dependencies, shared decisions and questions for the user. Use the review surrogate on routine decisions within the approved epic and feature scopes. Skip work that is complete or already owned by another agent. Report paused, blocked and unapproved members separately and continue eligible work. On a later run, check existing records, pull requests and merge state before resuming. A feature that depends on another feature's code waits until that code reaches `main`.

For epic completion, confirm that each required feature's changes reached `main` and verify the combined outcome against the epic's completion criteria. Record the checked revision, evidence and remaining gaps. Keep the epic open while a required merge or combined check is pending. An epic run can open feature pull requests. Merge and release require separate authorisation.

## Parallel feature work

Keep each feature's stage, approvals, pause status, baseline, file list, checks, and next action in its linked lifecycle record. Resolve feature IDs and iteration IDs to that record. When more than one feature could match a state change, ask for the ID. An approval or pause for one feature does not affect another.

On entry to parallel mode, preserve existing IDs, ranks, queue approvals and history. Use linked lifecycle records to identify active work. Replace the single active pointer with links to all active feature records. If the old pointer conflicts with those records, resolve the affected entry before advancing it.

Before concurrent edits, list each feature's files and dependencies, including shared designs, tests, and generated outputs. Keep one writer per feature record and one designated writer for the shared backlog. That writer records feature and file ownership before edits begin, assigns new backlog IDs from the latest index, and applies updates to the latest revision without replacing unrelated entries. Other chats save status updates in their own feature records for that writer to reconcile. If a reservation or shared update cannot be confirmed, stop only the work that depends on it.

Run independent features together. Order work that modifies the same files or contracts, or agree on a shared plan before making those edits. Keep comparisons and checks tied to the named feature's approved baseline. Use separate checkouts when needed and authorised. In a shared checkout, separate known unrelated changes from unexpected changes in the feature's files. If you cannot isolate a result from another feature's work, record the limit and repeat the check on a stable change set.

### Branches and pull requests for a feature batch

For `/implement parallel` and `/implement epic`, use the current `main` of the repository that will receive the pull requests. Confirm the remote and target branch and fetch its current revision before creating a feature branch. If the repository or `main` cannot be identified, report the blocker. Give each feature agent a unique branch such as `codex/bl-041-short-title` and a separate Git worktree. The feature agent creates its branch from the fetched revision. The main chat can set up the worktree if the agent cannot create one. Record the branch, worktree and starting revision in the feature record. Preserve the user's working files. On resume, reuse the feature's recorded branch after confirming its identity and current state.

If a feature needs code from another feature, wait until that code is in `main`. Fetch again before starting the dependent feature. For overlapping edits, check the proposed changes against `main` and any open feature pull request before proceeding. Where one edit depends on the other, apply the same wait rule.

After the feature passes required checks and review, the feature agent commits only the changes for that feature, pushes its branch and opens one pull request into `main`. Check that the committed changes match the reviewed changes. If they differ, repeat the affected checks before opening or updating the pull request. Exclude other features and shared backlog edits from the pull request. Include the feature ID, purpose, checks and any evidence limits in its description. Record and report the pull request link. On retry, look for an existing pull request for the same branch and target before creating one. If push or pull request creation fails, retain the work and report what remains for that feature. Batch work does not authorise merge or release.

### Run a feature batch

The main chat coordinates the batch and writes the shared backlog. Read the current scope revisions and dependencies. Do not start a second agent for work that already has an owner. Start one feature subagent per eligible item, up to the available slots. Queue the rest and fill slots as agents finish. If subagents are unavailable, continue the named batch in dependency order in the main chat and report that it is running in sequence.

Give each agent its feature ID, approved scope revision, relevant preferences, record location and baseline. Tell it to load the workflow, review surrogate and applicable stage skills. The agent owns its feature record and works in its assigned Git worktree. It can proceed through requirements, applicable architecture, design and planning before it reserves implementation files. It must send the planned file list and shared contracts to the main chat before editing implementation files or shared documents. The main chat checks ownership against other active features and confirms the reservation. If planned files overlap, run those edits in order and refresh the later feature’s baseline and evidence before it edits. A blocked dependency waits for verified completion.

The surrogate resolves routine choices. When a feature needs the user's decision, the agent saves its progress and reports the feature ID, the decision, its recommendation and what depends on the answer. The main chat groups open questions by feature and continues independent work while it waits. Resume the affected feature from its record after the answer. Return each feature's stage, checks, pull request link when available, blockers and next action. Completion of a batch does not authorise release or merge.

## Review surrogate

Load `review-surrogate` for routine choices and stage decisions inside approved scope. Apply it by default. When an eligible proposal meets the agreed criteria, record the surrogate's decision and continue. Follow a user's request to review a proposal before work proceeds. Keep evidence and decisions in the named feature record.

## Stage order and approval gates

Run only the stages that apply to the request. Show each stage as described above and stop at these gates:

1. **Discovery and backlog:** ask about goals and priorities, brainstorm options as useful, then present a ranked draft and exact revision. Wait for approval before treating an item as Ready.
2. **Requirements:** ask about unresolved needs and constraints. Present scope, exclusions and observable acceptance criteria. In a parallel batch, apply the review surrogate to confirm criteria that follow directly from the approved backlog scope. Ask the user to decide any new or materially ambiguous requirement. Outside a batch, obtain requirements approval as usual.
3. **Architecture:** ask about material technical choices. Compare credible options and present the recommendation with evidence. Ask for approval of material architecture choices. When the existing architecture already supports the feature, record the reason and proceed.
4. **Solution and UI design:** ask about unresolved behaviour and user choices. Present contracts, flows, states, decisions and criteria. Apply the review surrogate.
5. **Iteration plan:** ask about any remaining delivery choices. Present affected files, coding approach, steps, checks, limits and risks. Apply the review surrogate.
6. **Coding:** before editing, present the detailed coding plan described above and apply the review surrogate. Change only approved files and behaviour.
7. **Testing, code review, security review and simplification review:** after coding, run all four stages automatically. Run them in parallel when the available tools and task allow it. Show the approach and any material choices, but do not wait for approval to start. Report each result and any blocker. Record the surrogate’s acceptance decision before marking the feature Done.
8. **Follow-up changes:** show proposed changes from review findings and get approval before making them. After approved changes, run the relevant checks again.
9. **Completion or release:** reconcile records and evidence. Present readiness. Get separate approval before any release action. Do not publish, deploy or perform source-control actions unless the user separately authorizes them.

Approval of one stage does not approve later stages. Keep review findings separate from task status. Do not mark a feature Done when a required check is missing or a blocking finding remains.

## Permissions and limits

This skill does not grant tool access. Follow the active environment's file and command permissions. Do not use another tool to bypass a denied action. User approval of a plan does not override tool permissions.

Checks by the main chat are not independent. State this when reporting them. For security findings that need re-checking, inspect the changed files again after the fix and report this as a follow-up check by the main chat.
