# Product backlog

**Revision 188 · 2026-12-06.** The user chose Tasks as the first work and directed the assistant to plan and implement it. BL-027 is first and its requirements await approval. Memory now covers a shared record of the user's activity and the assistant's actions. Queue revision 20 is the approved queue. The next two paragraphs record the previous base state.

Revision: **180 (BL-036 complete; BL-038 scope recorded)**. Date: 2026-12-03. Execution mode is `queue`; approved queue revision **20** places BL-035 at rank 21, BL-036 at rank 22, and BL-037 at rank 23. No active item is selected. BL-036, BL-035, BL-019, BL-018, and BL-017 are Done. BL-001, BL-009, BL-015, BL-016, and BL-033 are Done. BL-038 scope revision 1 is approved and Ready for requirements, with queue placement pending. BL-006, BL-007 and BL-010 are retired. Twelve separate analysis and coordination items are retired; their useful on-demand behavior remains in the financial-history skill. See [retired item archive](iterations/retired-backlog-items-revision-10.md), [BL-010 lifecycle](iterations/bl-010-account-consolidation-lifecycle.md), [BL-006 lifecycle](iterations/bl-006-account-consolidation-lifecycle.md), [BL-007 lifecycle](iterations/bl-007-banker-lifecycle.md), [BL-009 lifecycle](iterations/bank-tagging-lifecycle.md), [BL-016 lifecycle](iterations/gmail-skill-rename-lifecycle.md), [BL-017 lifecycle](iterations/gmail-attachments-lifecycle.md), [BL-018 lifecycle](iterations/gmail-organize-lifecycle.md), [BL-019 lifecycle](iterations/gmail-compose-lifecycle.md), [BL-020 lifecycle](iterations/calendar-events-read-lifecycle.md), [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md), and [BL-034 lifecycle](iterations/skill-settings-provider-lifecycle.md). BL-015 requirements, architecture, design, coding and checks remain complete under APR-DB-REQ-005, APR-DB-ARCH-005, APR-DB-DES-005, APR-DB-IT-001 and APR-DB-CODE-001.

Execution mode: `queue`. No active item is selected. Approved queue revision **20** places BL-035 at rank 21, BL-036 at rank 22, and BL-037 at rank 23. **BL-034, BL-017, BL-018, BL-019, BL-035, and BL-036 are Done. BL-018, BL-019, BL-035, and BL-036 coding, checks, reviews, and completion records are reconciled.** BL-020 is Blocked and parked at rank 24; BL-021–BL-032 are Ready; BL-037 is Ready at rank 23; BL-038 scope revision 1 is approved and Ready for requirements, but unranked. BL-001, BL-009, BL-015, BL-016, and BL-033 are Done; BL-006, BL-007 and BL-010 are retired. See [BL-009 lifecycle](iterations/bank-tagging-lifecycle.md), [BL-016 lifecycle](iterations/gmail-skill-rename-lifecycle.md), [BL-017 lifecycle](iterations/gmail-attachments-lifecycle.md), [BL-018 lifecycle](iterations/gmail-organize-lifecycle.md), [BL-019 lifecycle](iterations/gmail-compose-lifecycle.md), [BL-034 lifecycle](iterations/skill-settings-provider-lifecycle.md), and [BL-036 lifecycle](iterations/gmail-labels-lifecycle.md). Skills are not installed in a user harness. No real history or statement was used.

## Digital assistant product backlog — revision 188

**Goal:** Build a digital assistant from individual skills. Each skill can do useful work on its own. Memory gives the assistant a shared record of what it knows and what it has done. The final epic lets the assistant and its skills call other skills and use their results.

**Tasks first:** The user confirmed EP-06 is first on 2026-12-06. Start with BL-027 scope 1 and follow with BL-028, BL-041, then BL-029. BL-041 scope 3 still needs scope approval. See [BL-027 requirements proposal and Tasks delivery plan](#google-tasks-delivery-plan-and-bl-027-requirements). The approved queue keeps its existing ranks. The user selected Tasks directly for this work.

### Completed work and current backlog

| Area | What is present | Work still in the backlog |
|---|---|---|
| Banking | BL-001, BL-009, and BL-015 are Done. The skill imports statements, checks saved transactions against the source, tags transactions, and reports balances, spending, and date coverage. | Use the existing importer when another skill supplies a statement. See BL-040 under the final epic. |
| Gmail | BL-016–BL-019 and BL-036 are Done. Gmail can find and read messages, save attachments, manage labels, and draft and send email. The mailbox manager gives mailbox review guidance. | BL-037 manages automatic label rules and BL-038 classifies selected messages for review. Both are Ready. BL-038 has no approved queue rank. Check overlap with the existing mailbox manager during shaping. |
| Shared skills | BL-033 and BL-034 are Done. Google sign-in uses the operating system keyring. Shared settings store non-secret values. Document skills can help read supplied files. BL-035 corrected the README. | Reuse these skills where needed. |
| User profile | The existing skill stores structured personal and project information in Markdown. It can update and remove entries. | The Memory epic adds awareness of past work, changes, and relevant context across chats. |
| Google Tasks and Calendar | The repository has empty tool files for both. BL-027–029 are Ready. BL-020 is parked at architecture. BL-021–022 are Ready. | The proposal below reuses these feature scopes. |
| Drive and Contacts | Approved backlog scopes exist. No skill implementation is present in this repository. | BL-023–026 and BL-030–032 are Ready. |
| Scheduling and skill connections | The repository has no dedicated scheduling or skill-connection feature. Codex documents scheduled runs, with limits on access to local files. | Discuss scheduling options in EP-07. Put general skill connections last in EP-01. |

### Proposed epic order

| Order | Epic | Outcome and completion check |
|---:|---|---|
| 1 | **EP-06 · Tasks · revision 4** | Collect tasks from direct input and supplied material, starting with Gmail. Save them to Google Tasks and let the user manage them. Check both input paths and repeat the same source without creating another copy. |
| 2 | **EP-05 · Memory · revision 5** | Give the assistant a shared record of the user's world and its own actions. Record everything available from sources the user connects, including emails, chats, bills, financial records, tasks, documents, projects, and preferences. Use nodes and connections so the assistant can retrieve relevant evidence and trace how things relate. Structure, storage, and delivery order await shaping. |
| 3 | **EP-04 · Calendar · revision 3** | Answer questions about events and availability and manage events and invitations. Verify reading before creating or changing events. Resuming the parked read item needs a decision. |
| 4 | **EP-07 · Scheduling · revision 4** | Decide what the assistant should do at a set time or after an event, which app or computer runs it, and how the user sees the result. The first check should show one agreed action run with the required access and a visible result. Choice of runner and build scope await shaping. |
| 5 | **EP-08 · Drive · revision 1** | Find files and carry out requested file actions. Group the existing Drive items. Check that the skill can find and read a file before using it for file changes or sharing. |
| 6 | **EP-09 · Contacts · revision 1** | Find and manage contacts. Group the existing Contacts items. Check that the skill finds the right contact and applies an approved change. |
| 7 · Last | **EP-01 · Connect skills · revision 2** | Let skills pass results to each other. Run dependent calls in order and run independent calls at the same time. Verify both patterns with real skill examples, including a retry that does not repeat a completed write. |

Tasks and Memory can be explored independently. Discuss Scheduling early enough to answer what must run unattended. EP-03 remains in draft history. The Gmail maintenance items keep their backlog entries. The Gmail-to-Banking example belongs to EP-01.

### Feature list

| Epic | Feature and status | Description |
|---|---|---|
| EP-06 | **BL-027 · Read Google Tasks · Ready, scope 1** | Find task lists and read their tasks. |
| EP-06 | **BL-028 · Create and update Google Tasks · Ready, scope 1** | Save a task or change its title, notes, due date, or position. Depends on BL-027. |
| EP-06 | **BL-041 · Capture tasks from several sources · Proposed, scope 3** | Accept a task the user enters, or find actions and stated dates in supplied material. Gmail is the first source. Keep source references and use BL-028 for saving. Shaping decides when inferred tasks need review. |
| EP-06 | **BL-029 · Complete and remove Google Tasks · Ready, scope 1** | Mark a task complete or remove a selected task. Depends on BL-027. |
| EP-05 | **BL-039 · Store memory as nodes and connections · Proposed, scope 3** | Represent source records, events, people, projects, preferences, and facts as nodes with connections. Save, find, correct, and forget items. Preserve source and time information and reuse the existing profile where appropriate. Evaluate storage during shaping. |
| EP-05 | **BL-048 · Capture connected sources in full · Proposed, scope 2** | Backfill and record new items and changes from connected emails, chats, bills, financial history, tasks, documents, and other sources. Link extracted facts to the source records. Show coverage, gaps, and failed imports. Shape how to retain original content or reliable access to it. |
| EP-05 | **BL-049 · Use relevant memory for requests and actions · Proposed, scope 2** | Find relevant context by meaning, source, date, and graph connections. Supply it to the assistant and other skills when they reason or act. Show which records informed an answer and respect the source's access. Build on BL-039. |
| EP-05 | **BL-050 · Track changes and relationships · Proposed, scope 2** | Connect records that update, support, or contradict one another. Keep the current state and its history. Show what changed, which source supports it, and what the assistant inferred. Build on BL-039. |
| EP-05 | **BL-051 · Record assistant actions · Proposed, scope 1** | Record each assistant action and its result, including failed and skipped actions. Link each action to its request, affected records, and evidence. Build on BL-039. |
| EP-04 | **BL-020 · Read Calendar · Parked, scope 1** | Find events and availability in a given date range, including recurring occurrences. Requirements are approved. The Calendar access proposal still needs a decision. |
| EP-04 | **BL-021 · Create and change events · Ready, scope 1** | Add or edit Calendar events. The existing scope leaves guest notifications, reminders, and recurrence details open. |
| EP-04 | **BL-022 · Cancel events and manage invitations · Ready, scope 1** | Cancel selected events or respond to invitations as requested. |
| EP-07 | **BL-042 · Decide how scheduled work runs · Proposed, scope 3** | Compare one-time reminders, recurring actions, and work that starts when something happens. Decide where runs take place, what access they need, and how to handle missed runs, review, and pause. Split build features after those decisions. |
| EP-08 | **BL-023 · Find Drive files · Ready, scope 1** | Search Drive and inspect matching files. |
| EP-08 | **BL-024 · Download and export Drive files · Ready, scope 1** | Retrieve files in a suitable format for use in another skill. Depends on BL-023. |
| EP-08 | **BL-025 · Add Drive files · Ready, scope 1** | Upload a supplied file to Drive. Depends on BL-023. |
| EP-08 | **BL-026 · Organize and share Drive files · Ready, scope 1** | Organize files and change access when the user requests it. Depends on BL-023. |
| EP-09 | **BL-030 · Read Contacts · Ready, scope 1** | Find contacts and read their details. |
| EP-09 | **BL-031 · Add and update Contacts · Ready, scope 1** | Add a contact or update the selected record. Depends on BL-030. |
| EP-09 | **BL-032 · Remove Contacts · Ready, scope 1** | Remove a selected contact. Depends on BL-030. |
| EP-01 | **BL-044 · Call skills together · Proposed, scope 2** | Pass the result from one skill to another. Support ordered calls, independent calls at the same time, and calls from one skill to another. Show the completed, skipped, and failed steps and make retries safe. Shape the smallest approach that works for the examples. |
| EP-01 | **BL-040 · Send Gmail statements to Banking · Proposed, scope 3** | Find statement attachments from an approved source, pass each saved file to the existing importer, and report the result. Reuse BL-017 and BL-001. Use this to verify an ordered call, then use Scheduling if automatic runs are in scope. |

**Other approved work:** BL-037 covers Gmail rules that apply labels automatically. BL-038 covers classifying selected messages into the user's review labels. Both keep scope revision 1 and Ready status. BL-043 (daily plan) and BL-045 (automatic statement import) remain examples to consider during shaping. Dashboard and new bank-format proposals remain in draft history.

### Research to use during shaping

- **Memory:** The earlier chats `Explain Supermemory Workflow` and `Analyse extracted files with Wakaru` discussed retaining sources, extracting facts, keeping versions, and linking facts. The user confirmed broad capture and a node-and-connection model on 2026-12-06. Keep source records available even when the assistant extracts useful facts from them. For example, link an email to its bill, the bill to a task, and the task to the assistant action that completed it. During shaping, decide source order, access, retention and deletion, and how to test coverage and recall. The main chat read both discussions and public documentation in revision 187. [Explain Supermemory Workflow](https://chatgpt.com/c/6ae6c23c-bf38-83ec-bdce-267326bc4fcd), [Supermemory project documentation](https://github.com/supermemoryai/supermemory/blob/main/skills/supermemory/SKILL.md).
- **Scheduling:** Compare using the current app schedule, running on an always-on machine, and using a hosted runner. Separate where the run happens from what starts it. Examples include a reminder at a set time, a daily read-only check, and a run when eligible Gmail mail arrives. Check local files, saved sign-in, permissions for actions, and what happens if the computer is off. Codex desktop runs that need local files require the computer and app to be on. Hosted runs need access to the required data. The main chat has not tested live scheduling. [Codex scheduling documentation](https://learn.chatgpt.com/docs/automations).
- **Connections:** Use Gmail to Banking to test ordered calls. Use Calendar and Tasks reads to test calls at the same time. Use Gmail to Tasks to test a source and a separate destination. Only the first case has an active connection feature in this draft. These examples reuse the individual skills. [Gmail skill](../skills/gmail/SKILL.md), [Banking skill](../skills/banking-financial-history/SKILL.md), [Calendar read record](iterations/calendar-events-read-lifecycle.md).

### Current decisions and next stage

The user confirmed Tasks first and the Memory direction. The next decision is **BL-027 requirements revision 1**. The repository workflow requires requirements approval before design for this work. Memory and Scheduling remain for shaping. [BL-027 requirements and Tasks delivery plan](#google-tasks-delivery-plan-and-bl-027-requirements), [Shape Up principles](https://basecamp.com/shapeup/1.1-chapter-02).

### Google Tasks delivery plan and BL-027 requirements

2026-12-06. Backlog revision 188. Epic EP-06. Start with BL-027 scope revision 1. The user selected Tasks first. The backlog scope is approved under queue revision 15 and is rank 31 in queue revision 20. The user asked to plan this item directly.

**Stage:** Requirements. **Decision:** Requirements revision 1 awaits approval. Initial code baseline is `7ce4f9a`. `tools/tasks.py` is empty. The checkout contains pre-existing edits to workflow documents. No implementation files are selected or changed at this stage.

#### Delivery sequence

| Step | Feature | Result |
|---:|---|---|
| 1 | BL-027 | Read Google task lists and tasks by using shared Google sign-in. |
| 2 | BL-028 | Create and update tasks the user enters. Read the task back to confirm the result. |
| 3 | BL-041 | Extract task suggestions from supplied material, starting with selected Gmail messages. Review how to avoid duplicate tasks before enabling automatic saves. Scope revision 3 is Proposed. |
| 4 | BL-029 | Mark tasks complete and remove a selected task. |

#### BL-027 requirements revision 1

| ID | Proposed requirement | Acceptance check |
|---|---|---|
| GT-READ-01 | List the task lists available to the signed-in user. Read all result pages. | Data on two pages appears in the list once per ID. Empty results are clear. |
| GT-READ-02 | Read tasks from the list the user names. If several lists match or the request would require guessing a list, ask the user. Read more than one list when asked. | A named list returns its tasks. Two lists with the same name require selection. An explicit request for all lists reads each one. A failed list read is identified if other lists succeeded. |
| GT-READ-03 | Show task titles, statuses, and due dates when present. Show notes when the user asks. Treat a due date as a date in its own right. | An open task without a date appears with no due date. A dated task keeps its date. A request for notes shows notes if Google supplies them. |
| GT-READ-04 | Show open tasks by default. Include completed tasks when asked, including ones completed in a Google app. Read all pages. | The default result shows open tasks only. A request for completed tasks includes hidden completed tasks when Google returns them. |
| GT-READ-05 | Use the existing shared Google sign-in. Report missing consent, missing list, or a failed read clearly. | A missing permission or failed page gives a clear result. The skill performs read calls only and keeps Google credentials out of its output. |

**Scope:** BL-027 reads task lists and tasks. Creating and updating tasks, capture from other sources, and completion and removal have their own items. Assigned tasks from Docs and Chat Spaces need a separate scope decision if requested.

**Recommendation for the first decision:** Approve these defaults. Show open tasks and their due dates, include notes and completed items when requested, and confirm the list when the choice is unclear.

#### Evidence and checks

- The shared Google sign-in implementation currently declares Gmail permissions only. Google documents a read-only Tasks permission and a separate write permission. Recommend assessing the existing provider for a Tasks read profile at architecture. No Google account access was requested or tested. [Google sign-in skill](../skills/google-auth-provider/SKILL.md), [Google task lists](https://developers.google.com/workspace/tasks/reference/rest/v1/tasklists/list).
- Google list methods return pages. Google requires the hidden-items option to show tasks completed in its own apps. The task resource stores due dates without a time of day. [Google Tasks list method](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks/list), [Google Tasks fields](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks).
- After approval, design the read skill using the existing Gmail skill and shared sign-in as references. Plan checks for multiple pages, duplicate list names, empty results, completed tasks, missing authorization, and failed reads. Run them with sample responses before a live check.
- **Approval requested:** BL-027 requirements revision 1. The workflow requires this approval before design and the coding plan. Implementation and software tests are pending.

## Digital assistant product backlog — draft revision 186 (history)

**Goal:** Build a digital assistant from individual skills. Use Tasks to collect work from several sources, Memory to keep useful information across chats, and Gmail and Banking together to keep the existing financial history up to date. This draft is at discovery and awaits scope decisions.

### User direction

- Start with task capture. The Tasks skill accepts tasks the user enters and can infer tasks from source material. Gmail is the first source to connect. Save tasks to Google Tasks.
- Build Memory as an independent skill inspired by Supermemory. Save useful information across chats and let other skills recall relevant items.
- Use the current Banking skill for statement import and reporting. The work needed here is to find statements in Gmail and give the saved files to Banking. Keep dashboard work and new statement formats in draft history unless requested again.
- Work out where scheduled runs can use both Gmail and the saved banking history. The user has left this choice open.

### Revised epic proposals and order

| Order | Epic and revision | Feature scopes for review | Completion check |
|---:|---|---|---|
| 1 | EP-06 · Tasks · r3 | Begin with BL-027 and BL-028, both scope 1, to read a task list and create or update a task. Add BL-041 draft scope 3 to collect tasks from direct user input and from source material. | Enter a task directly and capture another from a selected email. Save both to the chosen Google Tasks list. Check that processing the same email again does not add another copy. |
| 2 | EP-05 · Memory · r3 | BL-039 draft scope 2 covers saving, recalling, correcting, and forgetting preferences, notes, and decisions. Search by meaning and show the source when available. | Save a preference in one chat. Find it in another chat with different wording. Correct the preference, then forget it. Check that the old value is no longer used. |
| 3 | EP-03 · Gmail · r3 | BL-040 draft scope 3 covers making selected Gmail statements available to the existing Banking importer. Reuse Gmail search, read, and attachment saving. Use the Gmail reader as the first input to BL-041. | Find a statement with a saved search, pass its file path and source to Banking, and confirm the import result and coverage. Repeat with the same attachment and confirm there is no duplicate import. |
| 4 | EP-07 · Scheduling · r3 | BL-042 draft scope 2 proves that a scheduled run can call the installed skills with the required access. Use that evidence to decide whether a separate scheduling skill is needed. | A scheduled check can read Gmail, see the local test history, use the existing skill permissions, and report its outcome. Repeat the check to confirm that a missed or repeated run leaves records consistent. |

Tasks, Memory, and the Gmail statement handoff can proceed independently. Test the scheduling option after the handoff works on request. Combine the scheduled check with imports or task creation after the permissions and retry behavior are verified. This is a proposed order. The approved queue stays in force.

### BL-039 scope 2 — Memory features

- **Save:** Store a preference, decision, or note the user asks to remember. Record its date, whether it applies to one project or across projects, and its source when available. Reuse relevant facts from the existing User Profile skill.
- **Recall:** Find useful saved items by meaning and show the relevant result and source. Another skill may ask for a preference, such as the user's default task list. Keep project-specific items within their project.
- **Correct and forget:** Let the user review saved items and correct or remove one. Use the current value in later answers. Confirm that a forgotten item no longer appears in recall.
- **First version:** Recommend local storage and saving on request. Decide later whether the assistant should suggest items to remember and whether memory must work across devices. No memory service has been selected. Supermemory documents search by meaning, source references, history, and forgetting. [Supermemory skill](https://github.com/supermemoryai/supermemory/blob/main/skills/supermemory/SKILL.md), [User Profile skill](../skills/user-profile/SKILL.md).

### Other skill work in the approved backlog

| Skill | Features and status |
|---|---|
| Banking · EP-02 | Statement import, checks, and transaction tagging are implemented. Current work uses the existing importer through Gmail. |
| Tasks · EP-06 | BL-029 covers marking tasks complete and removing them. Ready for requirements. |
| Gmail · EP-03 | BL-037 covers automatic Gmail label rules. BL-038 covers classifying selected messages for review. Both are Ready for requirements. BL-038 awaits a queue position. |
| Calendar · EP-04 | BL-020 reads events and availability. It is parked at architecture. BL-021 covers creating and changing events. BL-022 covers cancellations and invitations. Both are Ready for requirements. |
| Google Drive | BL-023 finds and inspects files. BL-024 downloads and exports. BL-025 adds files. BL-026 organizes and shares them. All four are Ready for requirements. |
| Google Contacts | BL-030 finds contacts. BL-031 adds or updates them. BL-032 removes them. All three are Ready for requirements. |

### How the skills work together

| Request | Calls and result |
|---|---|
| **“Add a task to renew my licence.”** | Tasks takes the title and any date the user gave. It calls the existing Google Tasks create operation when built and reports which list it used. |
| **“Find tasks in these emails.”** | Gmail supplies selected message text and its source. Tasks extracts each action and stated due date, then uses the same create operation. The proposal starts with a preview for inferred tasks and can later allow automatic creation under a user-approved rule. Keep a source reference so repeat runs can skip tasks already saved. |
| **“Remember that house repairs go in my Home task list.”** | Memory saves the preference. When the user later asks Tasks to add a repair, Tasks can ask Memory for the relevant list preference. |
| **“Keep my statements up to date.”** | Gmail checks a saved search for an approved bank sender or label. It passes selected attachments to Banking. Banking checks the account, period, and amounts, saves valid statements, and reports imports, duplicates, and files that need review. It checks statement contents before saving. Unclear files stay pending for review. |

### Scheduling options

| Option | What it can do | Decision |
|---|---|---|
| **Codex desktop schedule** | Run a daily check in a local project while the computer and app are on. It can use installed skills and local files if the run has access. | Try this first. Verify that the run can use the existing Gmail sign-in in the operating system keyring and read a test copy of local banking history. |
| **Hosted run with a Gmail connection** | Run independently of the desktop. Eligible ChatGPT web and mobile plans can react when mail arrives. | Revisit if runs must continue when the computer is off. The web runner cannot directly use the local banking folder. It needs an approved place for Banking and its data to run. |

**Proposed check:** Start with one approved Gmail search and one known statement type. Verify the two skill calls with a selected message and a test history. Then run the same check on a schedule in preview mode. A failed run should show which step failed and leave that message available for retry. Enable automatic imports for the approved search only after the scheduled check works. For inferred tasks, choose when the assistant may write to Google Tasks.

### Evidence and approval

- Gmail search can use a query or labels. The current Gmail skill can save attachments. Banking already validates and imports local statement files and checks for duplicates. The Gmail skill requires access to the saved Google sign-in in the user's operating system keyring. [Gmail search](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list), [Gmail skill](../skills/gmail/SKILL.md), [Banking skill](../skills/banking-financial-history/SKILL.md), [Google sign-in skill](../skills/google-auth-provider/SKILL.md).
- Google Tasks can create a task in a specified list. Codex documents local scheduled runs and the desktop requirements. The main chat reviewed these sources and the repository. It did not run a live schedule, read a real mailbox, or import a real statement. Local access in a scheduled run remains unverified. [Create a Google Task](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks/insert), [Codex scheduled tasks](https://learn.chatgpt.com/docs/automations).
- **Open decision:** Should inferred tasks always get a preview, or may some approved sources create tasks automatically? Start with a preview. The proposal uses a daily desktop check for statement imports. Confirm any need to run when the computer is off before selecting a hosted option.
- **Approval proposal:** Confirm EP-06 revision 3 and BL-041 scope 3 for source-independent task capture, and EP-05 revision 3 and BL-039 scope 2 for Memory. BL-027 and BL-028 keep their existing scope approvals. BL-040 scope 3 and BL-042 scope 2 remain proposed. No queue placement, runtime selection, or work start was approved in this draft.

## Digital assistant skill backlog — draft revision 184 (history)

**Goal:** Build a digital assistant from individual skills. Each skill does a useful job on request. It can also return a result for another skill to use. The assistant can call skills in order or run independent calls together. This draft is at discovery and awaits the user's decision.

### What the repository already has

| Area | What is present | Gap to build next |
|---|---|---|
| Gmail | The Gmail skill has code for search, reading, attachments, drafts, sending, and labels. The mailbox manager gives instructions for reviewing and applying labels. | Return specific tasks found in selected email. Keep existing label work under BL-037 and BL-038. Check the overlap between BL-038 and the mailbox manager before adding more label rules. |
| Banking | The banking skill imports statements, checks saved records against the source, tags transactions, and answers questions about balances, spending, and coverage. It already gives on-demand summaries and charts. | Give users one repeatable view of saved history. For automatic imports, check whether one known format can pass the existing checks without questions. The banking script saves extracted records. The skill uses other tools to read source files. |
| Memory | The user-profile skill stores structured personal facts and preferences in Markdown. It supports correction and removal. | Save and find notes and decisions across chats. Reuse existing profile information. |
| Calendar and Tasks | The backlog contains approved scopes. The Calendar read item is parked with approved requirements and a pending access decision. The files `tools/calendar.py` and `tools/tasks.py` are empty. | Build the existing read and write items. Reuse the shared Google sign-in where it supports the needed access. |
| Scheduling | The repository has no scheduling skill. Codex documents scheduled runs that can use skills. | Define what the scheduling skill can set, show, and change in the first app it supports. |
| Shared skills | Google sign-in, saved settings, and document tools are present. PDF and spreadsheet skills can help read supplied statements. | Reuse them when the individual skills need them. |
| Drive and Contacts | The approved backlog lists Google Drive and Google Contacts scopes. The repository has no corresponding skills. | Keep them as later skill candidates in this proposal. Their current queue ranks and approvals still apply. |

### Epic proposals

All six epics are Proposed. This table lists the required items for the proposed first version. Features in the final column can follow later. Existing approvals apply to their recorded scope revisions only.

| Epic and revision | First outcome and completion check | Required features | Later features |
|---|---|---|---|
| EP-03 · Gmail · r2 | Given selected messages, show each requested action, source, and any stated due date. Mark uncertain dates. | BL-041 scope 2 | Existing label work BL-037 scope 1 and BL-038 scope 1. |
| EP-06 · Google Tasks · r2 | Read tasks from a chosen list and create or update a task the user requests. Check that the saved task appears in that list. | BL-027 and BL-028, both scope 1 | BL-029 scope 1 for completion and removal. |
| EP-05 · Memory · r2 | Save a note in one chat and find it in another. Verify that a correction supersedes the old value and a forgotten item no longer appears in search. | BL-039 scope 1 | Search by meaning or suggest new memories for approval if the user requests either. |
| EP-04 · Google Calendar · r2 | Read events for a date range. Check that a recurring event appears once per occurrence in that range. | BL-020 scope 1, parked | BL-021 and BL-022, both scope 1, for changes, cancellations, and invitations. |
| EP-02 · Banking financial history · r2 | From saved history, show balances with dates, spending, and statement coverage. Check the results against saved records. | BL-046 scope 2, using completed BL-001 and BL-009 | BL-047 scope 1 for a known statement format that can be checked during a scheduled import. |
| EP-07 · Scheduling · r2 | Set one one-time run and one recurring run. Check the next run time, the latest result, and whether pausing stops the next run. | BL-042 scope 1 | Other apps and running when the user's computer is off, if required. |

### Recommended build order

| Rank | Feature | Reason and dependency |
|---:|---|---|
| 1 | **BL-041 scope 2** · Find tasks in Gmail | The Gmail reader already exists. The first version can return suggestions in chat. Decide whether to include tasks owed by other people. |
| 2 | **BL-027 → BL-028** · Read, create, and update Google Tasks | BL-028 depends on BL-027. The skill works for tasks the user enters directly. It can also save a Gmail suggestion the user approves. |
| 3 | **BL-039 scope 1** · Save and recall memory | Independent of Gmail, Tasks, and Calendar. Start with notes and decisions the user asks to save. Confirm whether memory is local only. |
| 4 | **BL-020 → BL-021 → BL-022** · Read events, then add changes and invitation actions | Recommend reading first. Ask whether to resume BL-020 and resolve the pending access decision. The later scopes already exist. |
| 5 | **BL-046 scope 2**, then consider **BL-047 scope 1** · Banking view and import checks | The dashboard reads existing history. It can ship before changes to statement import. Choose the view and one statement format to check. |
| 6 | **BL-042 scope 1** · Schedule a known skill action | Independent of the banking changes. Start sooner if the user wants recurring reminders first. Choose the first app and whether the computer can stay on. |

**BL-047 scope 1 · Proposed · Discovery — Check one known statement format for scheduled import.** The banking skill may need to ask about unclear account details or transaction fields. Test one selected bank and format with synthetic statements. The skill should import a clear file once, show why it set unclear files aside, and use the existing checks for repeated files and balance differences. Keep this feature in the banking skill. Decide the first bank and format before requirements. Depends on completed BL-001. A scheduled run that uses it also needs BL-042. The backlog is the draft record.

**Independent choices:** Gmail suggestions, memory, and the banking dashboard can each deliver value on their own. Google Tasks adds a place to save suggestions. Scheduling can run a skill the user already uses. Reuse the earlier examples to check combined use. For example, Gmail returns a saved attachment path, Banking imports that file, and the banking dashboard reads the updated records.

### Evidence and limits

- Source review covered Gmail, its mailbox manager, Banking, User Profile, shared Google sign-in, saved settings, the skill catalog, and approved Calendar and Tasks records. The Gmail instructions still say the banking skill is absent. The files show both skills are present. The combined use still needs verification. [Gmail instructions](../skills/gmail/SKILL.md), [Banking instructions](../skills/banking-financial-history/SKILL.md), [User Profile instructions](../skills/user-profile/SKILL.md), [Calendar read record](iterations/calendar-events-read-lifecycle.md).
- The main chat ran 25 banking tests with generated data. All passed. The tests emitted warnings about unclosed database connections. The Gmail test rerun stopped before it could run because required packages were unavailable in the writable offline cache. The previous Gmail label record reports 123 passing tests with fake responses. No live accounts, private statements, or schedules were used. [Gmail label record](iterations/gmail-labels-lifecycle.md).
- The Agent Skills specification describes standalone skill folders. Supermemory documents search, sources, and forgetting. Google Tasks stores a due date without a time. Codex schedules that access local files need the computer and app running. These sources inform the draft. Choice of service and storage remains open. [Agent Skills specification](https://agentskills.io/specification), [Supermemory skill](https://github.com/supermemoryai/supermemory/blob/main/skills/supermemory/SKILL.md), [Google Tasks fields](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks), [Codex schedules](https://learn.chatgpt.com/docs/automations).

### Decisions for the next revision

1. Which skill would the user reach for first each week? The draft starts with Gmail task suggestions. Calendar is an alternative if the user wants an agenda first. Memory is an alternative if the user wants better recall first.
2. Should Gmail first show suggestions in chat, or should the first release also save them to Google Tasks? Should it include actions that someone else owes the user?
3. Should the first banking view be a report in chat, a spreadsheet, or a local web page? Which bank and file format should scheduled imports support first?
4. Which app should run scheduled skills first? Must runs continue when the user's computer is off?
5. Should the first memory skill save items only when the user asks? Should it keep them on the user's computer or make them available on more than one device?

**Approval proposal:** Choose the first feature and confirm the draft order or provide a different order. The recommended first decision is EP-03 revision 2 and BL-041 scope 2. Approving either applies only to the named scope. Changes to the approved queue, resuming BL-020, and later stages require separate decisions. No item became Ready or active in this draft.

## Digital assistant skills — draft revision 183 (history)

**Goal:** Build a digital assistant. **Approach:** Build individual skills that each do a useful job. The assistant can use one skill, call several in order, or run independent calls at the same time. One skill can call another when it needs that skill's result. Examples of combined use help check that the skills work together.

**Stage:** Discovery. **Decision:** Pending. Each epic below names a skill. Each feature describes something that skill does on its own. The list groups the work by skill. The approved queue determines the current order.

| Epic | Individual skill | Features and backlog items |
|---|---|---|
| EP-05 | **Memory** | Save, search, correct, and forget user-approved memories across chats (BL-039). Review how to reuse the user-profile skill. |
| EP-07 | **Scheduling** | Set one-time and recurring runs. Show when they run next, let the user pause or stop them, and report the result (BL-042). A schedule names the skill and action to run. |
| EP-03 | **Gmail** | Find and read mail, and list and save attachments (existing). Identify tasks in selected mail and return a task suggestion, source, and due date when stated (BL-041, draft scope 2). BL-037 and BL-038 cover existing label work. |
| EP-06 | **Google Tasks** | Find and read tasks, create and update them, and complete or remove them (BL-027–BL-029). The same create action can use a task suggestion from Gmail. |
| EP-04 | **Google Calendar** | Read events and availability, create and change events, and manage cancellations and invitations (BL-020–BL-022). BL-020 is parked. |
| EP-02 | **Banking financial history** | Import and check supplied statements, tag transactions, and answer questions from saved history (existing). Show balances, spending, and statement coverage as a financial dashboard from saved history (BL-046, draft scope 2). |

### How the skills can work together

- **Statements from email:** Gmail finds and saves a statement. Banking imports and checks the file. Banking reads the updated history to show the financial dashboard. Scheduling can start the agreed check automatically. Keep this example for testing the skills together.
- **Tasks from email:** Gmail identifies a requested action. Google Tasks saves it once the user approves.
- **Daily plan:** The assistant can read Calendar and Google Tasks at the same time, then present both results in one answer.

### Draft decisions

- Keep the previous workflow IDs in history. BL-040 (Gmail to banking), BL-043 (daily plan), BL-044 (run skills together), and BL-045 (automatic statement import) remain examples for combined use. This draft does not propose them as separate build items. The Gmail-to-banking example uses the individual Gmail, banking, and scheduling skills.
- BL-041 draft scope 2 proposes that Gmail identify and return task suggestions. BL-028 handles saving tasks. BL-046 draft scope 2 places the dashboard in the banking skill and proposes that it work with saved history from any supported statement source.
- The user corrected the scope on 2026-12-06. Build individual skills. The combined workflows illustrate the goal. No item gained approval, no active item was selected, and no requirements or development started.
- **Next decision:** Choose an individual skill and approve only its named feature scope. Existing Calendar and Tasks items keep their recorded approvals and statuses.

## Digital assistant epics — draft revision 182 (history)

**Goal:** One digital assistant that completes a request using several skills. The assistant can call skills in order, run independent steps at the same time, and let one skill call another within the permissions for the request. The user gets one result with the source, the actions taken, and anything that needs attention.

**Stage:** Discovery. **Decision:** Pending. The user confirmed that automatic import from Gmail and a financial dashboard are part of the direction. The first workflow, schedule, dashboard format, and access limits are proposals. New and revised items below are Proposed. The ranks apply to this draft only.

| Epic | User outcome | Features |
|---|---|---|
| EP-01 · Skills work together | Ask once and see what the assistant did across skills. | BL-044 Run skills together. BL-042 Schedule and manage runs. |
| EP-02 · Financial assistant | Keep financial history current from uploaded files and email. See what changed. | BL-001 Import supplied files and BL-009 Tag transactions, both Done. BL-040 Connect Gmail to banking. BL-045 Automatically import known statements. BL-046 Show a financial dashboard. |
| EP-03 · Email and tasks | Find requests in email and turn approved suggestions into tasks. | BL-041 Find tasks in Gmail. BL-027–BL-029 Read, change, complete, and remove Google Tasks. |
| EP-04 · Calendar and daily plan | See the day in one place and make calendar changes. | BL-020–BL-022 Manage Calendar events and invitations. BL-043 Combine events and tasks in a daily plan. |
| EP-05 · Assistant memory | Keep useful preferences and decisions across chats and use them when relevant. | BL-039 Save, find, correct, and forget memory. |

### Proposed delivery order

| Order | Features | Result to review |
|---:|---|---|
| 1 | BL-040 + BL-044 | Ask the assistant to import a selected Gmail statement. Gmail passes the file to banking and the assistant reports the result. Use this workflow to prove the first shared skill behavior. |
| 2 | BL-046 | Show the latest available balances, spending, and statement coverage from saved history. |
| 3 | BL-042 + BL-045 | Automatically import statements that match a user-approved rule. Show the latest check and any files that need review. |
| 4 | BL-041 + BL-027/028 | Turn selected email into task suggestions and save the ones the user approves. |
| 5 | BL-020, BL-043, then BL-021/022 | Read Calendar and Tasks at the same time for the daily plan. Add Calendar changes and invitation actions as separately scoped work. |
| 6 | BL-039 | Reuse remembered preferences, such as the user's report period or preferred time for a daily plan. |

**Recommendation:** Start with finance because the Gmail attachment and banking import functions are already in the repository. Prove the handoff with a selected file, then use the same steps on a schedule. Follow with the daily plan to prove that independent reads can run at the same time. The overall design remains open.

### Feature changes and additions

| ID and scope | Proposed behavior | Depends on |
|---|---|---|
| BL-040 · Draft scope 2 · Gmail to banking | From a selected Gmail message, pass a statement to the existing import skill. Report whether banking imported, skipped, or could not process it, with the account, period, and source. This is the on-demand path that automatic import reuses. | BL-017 and BL-001, both Done. |
| BL-044 · Draft scope 1 · Run skills together | Let the assistant or a skill call another skill for a defined step. Run dependent steps in order and independent reads at the same time. Show progress, results, and failures. Retry a failed step without repeating completed changes. Each call uses the permission already granted for that action. | Prove the first handoff with BL-040. Use BL-043 to prove independent reads. The first version needs only the behavior those examples use. |
| BL-045 · Draft scope 1 · Automatic statement import | Check a user-approved group of Gmail messages. Import matching statements once and send uncertain files to review. Catch up after missed checks. Let the user preview, pause, and edit rules and see the last successful check. | BL-040 and BL-042. Reuse Gmail search, attachment saving, and existing banking checks. |
| BL-046 · Draft scope 1 · Financial dashboard | Show latest saved balances with dates, spending by category, recurring payments, and date ranges covered by statements. Show the last successful import, gaps, and files that need review. Keep currencies separate. Start with saved banking data and add Gmail import status when BL-045 is available. | BL-001 and BL-009, both Done. Add BL-040 and BL-045 results as available. |

### First example — statements in Gmail

`Check Gmail → select matching statements → import and check each file → refresh the financial dashboard`

- The Gmail skill reads selected messages or applies the user's saved rule. The banking skill checks the file and imports it. The dashboard uses the latest saved records after import. Independent attachment checks can run at the same time. Imports that could change the same account run in order.
- If an attachment is unclear, locked, or unsupported, the assistant shows it for review. Other files can continue. If a check fails, the dashboard shows the last successful update and any missing periods. Repeated messages or files use the existing duplicate checks and a record of what the run processed.
- Recommended first automatic rule: check daily for mail that matches a sender or label the user approved and that contains a supported attachment. Confirm the account and period from the statement before import. Use the banking skill for the financial data and the Gmail skill for the message source.

### Questions for the next revision

1. **First release.** Should finance come first, or should email tasks or the daily plan come first? Which features must work before you call it useful?
2. **Import timing and history.** On request, daily, or on arrival? Should the first run check only new mail, or also look back over a set period?
3. **Import rules.** Start with one bank and a Gmail label, or include several banks? May matching statements import automatically after one approval of the rule? How should locked PDFs and statement links be handled?
4. **Dashboard.** Chat, local web page, or spreadsheet? Which three things should it show first? Should users be able to open the source statement from a chart or row?
5. **Where it runs.** Is Codex on your computer enough for the first release? Must runs continue when your computer is off? Is this for one person first or for separate user accounts from the start?
6. **New requests.** Should the assistant run workflows you have already approved, build new workflows from your requests, or do both? Which actions should always ask first, such as sending email, changing events with guests, or deleting records?
7. **Email tasks and memory.** Should accepted tasks go to Google Tasks? Should the assistant remember only what you ask it to save, or also suggest memories for review?

### Evidence and approval

- Gmail can notify a server about mailbox changes. Google requires the mailbox watch to be renewed and documents recovery when a notification is missed. Daily checks and on-arrival imports are both candidates. Codex schedules can use skills. Runs that need local project files require the computer and desktop app to be running. [Gmail notifications](https://developers.google.com/workspace/gmail/api/guides/push), [Codex scheduled tasks](https://learn.chatgpt.com/docs/automations).
- Ordered and parallel steps are documented in GitHub Actions. That example shows how dependent steps can wait for independent work. It does not select an assistant runtime. [GitHub Actions jobs](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-jobs).
- Repository evidence shows that Gmail saves attachments and banking imports and checks supplied files. Gmail's note that the banking skill is absent is out of date in this checkout. The combined process, live schedules, and dashboard refresh still need verification. [Gmail skill](../skills/gmail/SKILL.md), [Financial-history skill](../skills/banking-financial-history/SKILL.md).
- **Approval proposal:** Choose the first release, then approve named feature scopes from draft revision 182. For the recommended first step, approve BL-040 scope 2 and BL-044 scope 1. Queue placement, later requirements, and development are separate decisions. No work was selected from the current queue.

## Digital assistant proposal — draft revision 181 (history)

**Stage:** Discovery. **Decision:** Pending. The user asked for memory inspired by Supermemory, one-time and recurring tasks, tasks from email, bank statement import, and calendar management. The draft assumes one person will use the existing collection of skills. The ranks below apply to this proposal only.

| Draft rank | ID | Outcome | Status and dependencies |
|---:|---|---|---|
| 1 | BL-039 | Save and recall assistant memory across chats | Proposed, scope 1. Review reuse of the user-profile skill. |
| 2 | BL-040 | Import selected Gmail statement attachments | Proposed, scope 1. Reuse BL-017 and BL-001, both Done. Direct file imports use BL-001 today. |
| 3 | BL-020–BL-022 | Read, create, change, and cancel Calendar events and manage invitations | Existing items. BL-020 is parked at architecture. BL-021 and BL-022 are Ready for requirements. |
| 4 | BL-041 | Find tasks in selected Gmail messages | Proposed, scope 1. Reuse BL-018 (Done). Saving approved tasks would use BL-028, which depends on BL-027. |
| 5 | BL-042 | Run one-time and recurring assistant tasks | Proposed, scope 1. Depends on the selected app and the skills each task needs. |
| 6 | BL-043 | Show a daily plan from calendar events and tasks | Proposed, scope 1. Depends on BL-020 and BL-027. Scheduled delivery would also use BL-042. |

All new items are at discovery. The backlog is their only record at this stage.

### BL-039 — Assistant memory

- **Problem:** The user-profile skill stores structured profile data. The assistant needs to find saved notes and decisions across chats as well.
- **Proposed scope:** Save preferences, decisions, and notes when the user asks. Search and list saved items, show their source when available, and let the user correct or forget them. Keep email bodies, statements, and credentials out of general memory. Review how to reuse existing profile data without saving the same fact twice.
- **Recommendation and question:** Start with local storage and explicit save requests. Should the assistant also suggest facts for the user to approve, or should it save only on request?
- **Evidence:** [User-profile skill](../skills/user-profile/SKILL.md), [Supermemory project documentation](https://github.com/supermemoryai/supermemory/blob/main/skills/supermemory/SKILL.md).

### BL-040 — Gmail attachments to financial history

- **Problem:** The banking skill already imports supplied files. Gmail already saves selected attachments. The combined process still needs verification.
- **Proposed scope:** Show the user the selected Gmail statement attachments before import. Pass the saved files to the existing banking skill. Report imported, skipped, and blocked files, along with date coverage and reconciliation results. Reuse the banking skill's duplicate checks. Keep review on demand.
- **Question:** Include selected Gmail attachments, or use the existing direct-file import only? If direct files are enough, BL-001 covers that request and BL-040 can be dropped from the proposal.
- **Evidence:** Gmail's instructions still say the banking skill is absent. The current checkout contains it. BL-017 records that the combined process was unverified. [Gmail skill](../skills/gmail/SKILL.md), [Financial-history skill](../skills/banking-financial-history/SKILL.md), [BL-017 lifecycle](iterations/gmail-attachments-lifecycle.md).

### Calendar — reuse BL-020, BL-021, and BL-022

- Review BL-020's pending access proposal when the user chooses to resume it. Use BL-021 for event creation and changes and BL-022 for cancellations and invitations. Google documents separate permissions for event access, calendar lists, and busy times, and distinguishes one event in a series from the series itself. [BL-020 lifecycle](iterations/calendar-events-read-lifecycle.md), [Google Calendar permissions](https://developers.google.com/workspace/calendar/api/auth), [Google Calendar recurring events](https://developers.google.com/workspace/calendar/api/guides/recurringevents).
- **Record difference:** The BL-020 lifecycle lists BL-036 as active when the user parked Calendar. Revision 180 records completion of BL-036 and no active item. Use revision 180 for current queue state and the lifecycle for the earlier decision.

### BL-041 — Tasks from Gmail

- **Problem:** The Gmail skill can read selected messages. BL-038 classifies messages for review. A user still needs to identify and record work requested in those messages.
- **Proposed scope:** Start with messages the user selects or a search the user asks for. Show each suggested task with its source and any stated due date. Flag uncertain dates and possible duplicates. Let the user edit or dismiss suggestions. Ask before saving tasks. Use the existing Google Tasks items if the user selects that task list.
- **Question:** Should the first version show suggestions in chat only, or also save approved items to Google Tasks once BL-028 is ready to use?
- **Evidence:** Gmail supports message search and label filters. The Google Tasks API preserves the scheduled date and discards the time. [Gmail message search](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list), [Google Tasks fields](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks).

### BL-042 — One-time and recurring assistant tasks

- **Problem:** The user wants the assistant to send reminders or run agreed work at a set time. This requires a scheduling feature. Calendar event recurrence and Google Tasks due dates cover other needs.
- **Proposed scope:** Set one-time and recurring schedules in the user's time zone. Let the user review, pause, change, and stop schedules and see missed or failed runs. Start with reminders and reports that read data. Use the selected app's scheduling feature where it supports the required work.
- **Recommendation and question:** Start with Codex scheduling. Do tasks need to run when the user's computer is off? If they do, check which work can use connected services and which work needs local files.
- **Evidence:** Codex scheduled tasks can use skills. OpenAI says that runs that need local files in a local project require the computer and app to be running. [OpenAI scheduling documentation](https://learn.chatgpt.com/docs/automations).

### BL-043 — Daily plan

- **Problem:** The user must check events and tasks in separate places.
- **Proposed scope:** On request, show today's events, due and overdue tasks, and event conflicts. Show which sources could not be checked. Consider scheduled delivery after the on-demand version works.
- **Question:** Should the first plan show events and tasks only, or also include new email task suggestions from BL-041?
- **Evidence:** [BL-020 requirements](iterations/calendar-events-read-requirements.md), [Google Tasks fields](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks).

### Research limits and approval

- The main chat reviewed repository records and public documentation from the service providers. It did not test live accounts, schedules, memory storage, or statement imports. The Supermemory product documentation page checked was unavailable through the research tool. The project documentation on GitHub supplied the memory examples. No service or dependency was selected for memory.
- Confirm the first priority, whether scheduling must work with the computer off, and whether statement files can come from Gmail. Proposed defaults are local memory saved on request, Codex scheduling, and uploaded files or selected Gmail attachments.
- **Approval proposal:** Approve draft revision 181 for all five proposed items or name the IDs to make Ready. Confirm the draft order or give a new order. Queue placement and resuming BL-020 need explicit approval. Scope approval does not start requirements or development.
- **2026-12-06 decision record:** The main chat saved revision 181 as a draft based on the user's digital assistant request. No new item has approval. The approved queue and prior decisions remain in the record below.

## Direction and confirmed decisions


- 2026-11-29 — User asked if every function in BL-019 design revision 1 was needed. Simplification review removed separate helpers for source loading, recipient defaults, encoding, Message-ID creation, and uncertain-send checks. Design revision 2 now proposes four functions and awaits approval as APR-GMAIL-WRITE-DES-002. Revision 1 was not approved. No code changed.
- 2026-11-29 — User approved BL-019 design revision 2 as APR-GMAIL-WRITE-DES-002. No delivery choices remained open. The user approved iteration plan revision 1 as APR-GMAIL-WRITE-PLAN-001. Coding now awaits separate approval. No code changed.
- 2026-11-29 — User approved BL-019 architecture revision 1 as APR-GMAIL-WRITE-ARCH-001, chose no automatic signature, and chose to include the source text below reply text. Design revision 1 was proposed, then replaced before approval by revision 2 after a simplification review. No code changes are approved.
- 2026-11-29 — BL-019 coding is complete under APR-GMAIL-WRITE-CODE-001. The approved Gmail test command passed 96 tests after two earlier failures were fixed. Main-chat review found that strict email parsing needs Python 3.12.6 or later, while the Gmail script allows Python 3.12. A metadata change to require Python 3.12.6 and align the test metadata awaits user approval. The Gmail files are untracked, so a before/after source-control comparison is not available.
- 2026-11-29 — User asked the coordinator to choose the best Python version fix. Updated Gmail and test script metadata to require Python 3.12.6 or later. The focused Gmail tests passed again (96 tests), and `git diff --check` passed. Main-chat follow-up review found no further issue. BL-019 is Done. No live Gmail action was tested.
- 2026-11-29 — At the user's direction, compared the current Gmail files with previous commit `c4a2371` (the same Gmail file blobs as `HEAD`). The earlier files use `skills/google-workspace/`; they contain no compose functions, commands, or tests. Current compose code and tests match approved BL-019 design and plan. The main-chat review is complete; it was not independent. The user ran `/next`; after BL-019 checks and records were reconciled, BL-020 was selected at requirements under queue revision 18. Its requirements are not approved.
- 2026-11-29 — For BL-020, the user chose all accessible calendars, no default date range (ask when missing), and one result per recurring event occurrence in range. Event fields and free/busy-only calendars remain open. Requirements are not approved. Official Google Calendar API references were checked; see [BL-020 lifecycle](iterations/calendar-events-read-lifecycle.md).
- 2026-11-29 — The user chose title, time, and organiser as the default event fields; invitees are optional. The user chose to label busy intervals without event details as “unnamed”. Requirements revision 1 records invitees as shown when requested and uses the primary calendar time zone for timed results. User approved requirements revision 1 as APR-CAL-READ-REQ-001. The user requested future event creation and chose `calendar.events`. This scope cannot list calendars or query free/busy times. The user said to use extra scopes if needed to keep the approved behavior. Architecture revision 2 proposes `calendar.events`, `calendar.calendarlist.readonly`, and `calendar.events.freebusy`; it awaits approval. See [BL-020 requirements](iterations/calendar-events-read-requirements.md), [BL-020 architecture](iterations/calendar-events-read-architecture.md), and [BL-020 lifecycle](iterations/calendar-events-read-lifecycle.md).
- 2026-11-30 — The user asked to park BL-020 and consider Gmail label management and automatic label rules. BL-020 stays at rank 22 and its architecture proposal remains unapproved. Gmail research found separate API areas for custom labels and automatic filters. At that point, answers on scope and permissions were pending.
- 2026-11-30 — The user approved backlog revision 167 and queue revision 20. BL-036 and BL-037 became Ready at ranks 22 and 23; BL-020 moved to rank 24 and remains parked. Active work switched to BL-036. Requirements, design, and code still need separate approval.
- 2026-11-30 — `/next` started BL-036 requirements. The user must decide how to handle deletion when the skill cannot inspect Gmail rules. Requirements are not approved.
- 2026-12-01 — The user accepted the recommended delete flow: show message and thread counts, warn that BL-036 cannot check Gmail rules, and ask for confirmation before deletion. Requirements revision 1 was proposed as APR-GMAIL-LABEL-REQ-001.
- 2026-12-01 — The user approved BL-036 requirements revision 1 as APR-GMAIL-LABEL-REQ-001. The user chose to require `--confirm-delete` after the skill obtains clear approval for the full deletion set. Architecture revision 1 is proposed as APR-GMAIL-LABEL-ARCH-001 and awaits approval.
- 2026-12-02 — The user approved BL-036 architecture revision 1 as APR-GMAIL-LABEL-ARCH-001 and chose one confirmation for each create or update group.
- 2026-12-02 — The user approved BL-036 design revision 1 as APR-GMAIL-LABEL-DES-001 and chose to keep separate list and detail functions. Iteration plan revision 1 is proposed as APR-GMAIL-LABEL-PLAN-001 and awaits approval.
- 2026-12-03 — The user approved BL-036 iteration plan revision 1 as APR-GMAIL-LABEL-PLAN-001. Backlog revision 178 keeps approved queue revision 20 and all ranks. Coding proposal APR-GMAIL-LABEL-CODE-001 lists the three approved Gmail files, before-change copies, implementation steps, and checks. Coding awaits separate approval. No Gmail source changed.
- 2026-12-03 — The user approved coding proposal APR-GMAIL-LABEL-CODE-001. Backlog revision 179 keeps approved queue revision 20 and all ranks. Coding started after saving copies of the three untracked Gmail files. Checks and reviews are pending.
- 2026-12-03 — BL-036 implementation and reviews are complete. The approved offline Gmail test command passed 123 tests. `git diff --check` passed; Ruff was unavailable. Main-chat code, security, and simplification reviews passed and were not independent. No live Gmail account was used. Backlog revision 180 marks BL-036 Done and selects no next item. Queue revision 20 and ranks remain unchanged.
- 2026-12-01 — The user approved architecture revision 1 as APR-GMAIL-LABEL-ARCH-001. During design discovery, the user chose one confirmation for the full create or update group. Design revision 1 is proposed as APR-GMAIL-LABEL-DES-001 and awaits approval.
- 2026-12-01 — Current Google API docs show that `labels.list` returns only label ID, name, visibility, and type; `labels.get` returns full details. Gmail batch requests can group independent API calls, with separate results and no guaranteed order. Requirements revision 1 now fetches details when needed and groups independent multi-label requests where supported. Backlog revision 172; requirements approval is still pending.
- 2026-12-01 — User approved BL-038 scope revision 1: classify selected Gmail messages with Read now/Read later, user-approved message-type, and Keep/Optional delete/Delete labels. Choose the message type from message content. Use the existing Gmail skill and script to read messages and apply existing labels. Show one group summary and ask for confirmation before applying labels. Do not delete, archive, or move messages. BL-038 is Ready for requirements; queue placement remains pending. No requirements or code are approved.

- 2026-11-21 — User approved BL-034 scope revision 1 as APR-SETTINGS-SCOPE-001 and agreed to prioritize it before BL-017. Queue revision 18 moves BL-034 to rank 17 and shifts later ranks down by one; BL-017 is now rank 18 and depends on BL-034. Requirements revision 1 awaits approval. See [BL-034 lifecycle](iterations/skill-settings-provider-lifecycle.md).
- 2026-11-21 — User approved BL-034 requirements revision 1 as APR-SETTINGS-REQ-001 and architecture revision 1 as APR-SETTINGS-ARCH-001. During design discovery, the coordinator found a conflict between missing-file and missing-key behavior in SSP-002 and SSP-009. It asked whether a missing file should return `not_set` and be created by `set_setting`. See [BL-034 requirements](iterations/skill-settings-provider-requirements.md) and [BL-034 lifecycle](iterations/skill-settings-provider-lifecycle.md).
- 2026-11-21 — User clarified that the provider must create a missing settings file and return an error if it cannot create the file. The user approved requirements revision 2 as APR-SETTINGS-REQ-002. The user approved solution design revision 1 as APR-SETTINGS-DES-001. The user approved iteration plan revision 1 as APR-SETTINGS-PLAN-001; coding has started under its approved file list.

User `/backlog` request: add skills that ingest bank statements using existing document skills and analyse duplicate, unusual and recurring transactions and spending.

User discovery answers: first version supports **text PDFs and CSV/XLSX**; scanned statements are deferred. Audience: **personal bank and credit-card accounts**. Keep currencies separate.

User expansion: save reusable data across sessions; accept statement top-ups each month; generate updated reports understandable to an ordinary person across **savings, transaction and credit-card accounts**. Monthly refresh is invoked when files are supplied; unattended schedules/notifications have not been requested.

Latest clarification supersedes any monthly-statement assumption: statements may have arbitrary or changing frequency, including custom/ad hoc exports. Coverage is based on date ranges per account, never document counts. Monthly reporting remains a possible review cadence, not an input requirement. User proposes a distributed `banker` subagent that invokes ingestion and separate Python-backed analysis/report skills, requests missing date ranges, and synthesises findings into suggested actions and an executive summary.

User now confirms: **analyse available data immediately and label gaps**, maintaining a persistent inventory for every account and date range. Completeness is not a prerequisite for analysis. User also requests projected balances and negative-balance warnings using balances and historic mortgage, bill and subscription payments.

User further confirms: accept **multiple files at once**; Banker runs in its **own working context**, returning only summary reports and an executive summary to the main chat; use an **adjustable 30-day forecast outlook**. Context isolation is intended behaviour to verify later, not a demonstrated runtime or privacy guarantee.

2026-11-17 Google service skills direction: user proposes naming the existing Gmail skill `gmail`, then adding separate skills for Calendar, Drive, Tasks and Contacts. The user asks to split Gmail attachments, organization and writing into separate backlog items, then proposes service-level skills, then asks to split every service further into distinct tasks. Revision 70 replaces the earlier broad proposed entries with service-specific task items. User approved revision 70 on 2026-11-17. BL-016–BL-032 are Ready under approved queue revision 15; this does not approve their requirements or later stages.

2026-11-17 Google authentication direction: user requests a `google-auth-provider` skill that owns the authentication code and provides `authorise`, `check_status`, `refresh_auth`, `get_token`, and `revoke_auth` functions. Gmail, Calendar and other service skills ask the model to invoke these provider functions with the service scopes. The provider keeps one authorisation for all Google skills; service skills do not keep separate authorisations or copy provider code. The provider uses the current Gmail keyring pattern. Google recommends requesting scopes when needed and supports adding scopes to one combined authorisation. See [Google OAuth incremental authorisation](https://developers.google.com/identity/protocols/oauth2/web-server) and [OAuth best practices](https://developers.google.com/identity/protocols/oauth2/resources/best-practices), checked 2026-11-17.

Historical discovery choices: selected output was **executive summary plus detailed report**, without a required Excel workbook. The user requested a **user-set safety buffer per funding account**, separate backlog items for extras, a transaction-tagging skill, and account/card consolidation. Later review in queue revision 10 retires the separate analysis items and keeps on-demand analysis in the financial-history skill.

2026-10-25 clarification: unsuccessful/ambiguous vendor lookup must ask the user to classify the affected transactions and retain reusable classifications for future tagging. User proposes shared transactions/accounts/tagging tables used by reporting scripts. These record groups are the starting point for storage brainstorming; database engine, detailed schema, original-file retention and deployment remain unselected.

**Final choices, 2026-10-26:** user answered `1A, 2A, 3A, generic initially`: one local personal SQLite dataset; retained original copies in a source folder alongside the database; all 14 capabilities were initially prioritised; generic text PDF/CSV/XLSX support initially. Queue revision 10 later retires nine analysis items as separate features. Vectors are not selected or required. Generic support is not a claim that every bank layout parses correctly; ambiguous/unsupported inputs remain explicit. The approved design and implementation define the schema and operations; tests verify the planned cases with generated data.

Latest scope refinements below govern where older revision paragraphs conflict. Python handles statement import and database writes. The financial-history skill directs on-demand analysis from saved data. Banker remains separate harness work.

These are distributed skills, not a banking service. Reuse existing PDF and spreadsheet skills for extraction and requested reports. Source files, not bank connections, are the input. The financial-history skill reads the saved records and states data limits.

Across all analyses retain account context and separate currencies: duplicate comparisons use account/currency context, unusual-transaction baselines use relevant personal-account history within each currency, and recurring groups retain account context. Consolidated spending explicitly handles transfers and repayments.

## Completed backlog items — queue revision 16

| ID | Rank | Title | Scope revision | Status | Stage | Dependencies |
|---|---|---|---|---|---|---|
| BL-001 | 1 | Persistent ingestion, account/card inventory and coverage | 9 | Done | complete | None |
| BL-009 | 2 | Transaction tagging and merchant identification skill | 2 | Done | complete | BL-001 |
| BL-015 | 15 | Expose database CRUD operations to the LLM | 5 | Done | complete | BL-001 |

### Approved queue — revision 20

| ID | Rank | Title | Scope revision | Status | Stage | Dependencies |
|---|---:|---|---:|---|---|---|
| BL-016 | 16 | Name the existing skill Gmail | 3 | Done | complete | None identified |
| BL-034 | 17 | Create a shared settings provider skill | 1 | Done | complete | None identified |
| BL-017 | 18 | Retrieve Gmail attachments | 2 | Done | complete | BL-034 (Done) |
| BL-018 | 19 | Organize Gmail messages | 1 | Done | complete | None identified |
| BL-019 | 20 | Write Gmail messages | 1 | Done | complete | None identified |
| BL-035 | 21 | Correct the README skill list | 1 | Done | complete | None identified |
| BL-036 | 22 | Manage custom Gmail labels | 1 | Done | complete | None identified |
| BL-037 | 23 | Manage automatic Gmail label rules | 1 | Ready | requirements | None identified |
| BL-020 | 24 | Find and read Calendar events | 1 | Blocked | architecture | None identified |
| BL-021 | 25 | Create and change Calendar events | 1 | Ready | requirements | None identified |
| BL-022 | 26 | Cancel events and manage invitations | 1 | Ready | requirements | None identified |
| BL-023 | 27 | Find and inspect Drive files | 1 | Ready | requirements | None identified |
| BL-024 | 28 | Download and export Drive files | 1 | Ready | requirements | BL-023 |
| BL-025 | 29 | Add files to Drive | 1 | Ready | requirements | BL-023 |
| BL-026 | 30 | Organize and share Drive files | 1 | Ready | requirements | BL-023 |
| BL-027 | 31 | Find and read Google Tasks | 1 | Ready | requirements | None identified |
| BL-028 | 32 | Create and update Google Tasks | 1 | Ready | requirements | BL-027 |
| BL-029 | 33 | Complete and remove Google Tasks | 1 | Ready | requirements | BL-027 |
| BL-030 | 34 | Find and read Google Contacts | 1 | Ready | requirements | None identified |
| BL-031 | 35 | Add and update Google Contacts | 1 | Ready | requirements | BL-030 |
| BL-032 | 36 | Delete Google Contacts | 1 | Ready | requirements | BL-030 |
| BL-033 | 37 | Add a reusable Google authentication provider | 3 | Done | complete | None identified |

### Queue revision 20 approval

The user approved this queue on 2026-11-30. BL-036 and BL-037 now take ranks 22 and 23. Existing items from rank 22 onward moved down two places. BL-020 remains Blocked and parked at rank 24. BL-036 is the active item. Backlog approval makes both scopes Ready; requirements approval remains separate.

### Approved item awaiting queue placement

| ID | Rank | Title | Scope revision | Status | Stage | Dependencies |
|---|---|---|---:|---|---|---|
| BL-038 | Unranked | Classify Gmail messages with review labels | 1 | Ready | requirements | BL-018 (Done) |

#### BL-034 — Create a shared settings provider skill
- Problem: file-saving skills may repeat settings storage logic or fail to call a common settings source.
- Intended outcome: one settings skill that stores and returns shared, non-secret values, such as the output folder, for other skills to use.
- Approved scope revision 1: provide `set_setting` and `get_setting` functions for non-secret string values. Use namespaced keys so each skill can save its own values, and provide a shared `global.output_directory` value for one output folder across skills. Other skills call the provider through their skill instructions; they do not import its code. Approved as APR-SETTINGS-SCOPE-001.
- Evidence: direct user request on 2026-11-21. The user wants one shared output folder for all skills and does not want every skill to repeat settings storage logic.
- Dependencies: BL-017 depends on BL-034. Other skills can adopt the provider when they need saved settings.
- Open decisions: none in the approved requirements, architecture, and design. Code review, security review, and simplification review are complete in the main chat; 17 tests passed; code, security, and simplification reviews are complete.
- Requirements: revisions 1 and 2 approved as APR-SETTINGS-REQ-001 and APR-SETTINGS-REQ-002.
- Design: revision 1 in [BL-034 design](iterations/skill-settings-provider-design.md), approved as APR-SETTINGS-DES-001 on 2026-11-21.
- Iteration plan: revision 1 in [BL-034 iteration plan](iterations/skill-settings-provider-plan.md), approved as APR-SETTINGS-PLAN-001 on 2026-11-21. Coding and checks are complete; see BL-034 completion evidence below.
- Architecture: revision 1 approved as APR-SETTINGS-ARCH-001 on 2026-11-21. See [BL-034 architecture](iterations/skill-settings-provider-architecture.md).

### Gmail

#### BL-016 — Name the existing skill Gmail
- Problem: `skills/google-workspace` only supports Gmail, but its name suggests broader Google service support.
- Intended outcome: name the existing skill `gmail` and retain its current sign-in, search, read and label features.
- Approved scope revision 3: rename the skill and update its references. Preserve existing sign-in access.
- Evidence: direct user direction, 2026-11-17. Repository inspection found the existing skill, scripts, tests, setup notes and keyring service name use `google-workspace` or `google-workspace-gmail`.
- Dependencies: none. Rank 16 is in approved queue revision 15.
- Confirmed decision: user wants existing users to keep their saved Gmail sign-in after the rename. Keep the current keyring service/account entry, including the `google-workspace-gmail` service name.
- Requirements proposal (GMR-001–GMR-006):
  - **GMR-001:** The skill folder and frontmatter name are `gmail`.
  - **GMR-002:** The renamed skill retains authentication setup, status and revoke, Gmail search, message retrieval, label listing, and confirmed single-message label changes.
  - **GMR-003:** Existing saved credentials remain available through the same keyring service and account entry. Users do not need to repeat Google consent only because of the rename.
  - **GMR-004:** The existing scope remains unchanged after the rename. The rename does not request wider Gmail access.
  - **GMR-005:** The catalog and active user instructions use the new `gmail` skill name and folder path. They explain that the retained keyring entry still uses `google-workspace-gmail`.
  - **GMR-006:** The generic installers continue to copy the renamed skill directory. This item does not change installer scripts or remove copies already installed in external harnesses.
- Acceptance evidence planned: inspect the renamed skill metadata and all repository references; confirm the keyring service name and OAuth scopes stay unchanged; run `git diff --check`. No test or runtime evidence exists. Do not run tests unless the user asks.
- Requirements approval: approved as **APR-GMAIL-REQ-001** on 2026-11-17. Approval covers GMR-001–GMR-006 only.
- Design proposal:
  - No architecture stage applies. The work renames a skill folder and updates its instructions; it adds no service, data store or new permission.
  - Rename `skills/google-workspace/` to `skills/gmail/`. Move all current files with the directory.
  - `skills/gmail/SKILL.md`: set frontmatter name and heading to `gmail` / `Gmail`; keep approved behavior and explain the retained keyring service name.
  - `skills/gmail/scripts/gmail.py`: change the command-line description to Gmail; keep command names and behavior.
  - `skills/gmail/references/setup.md`: state that the keyring name remains `google-workspace-gmail`; keep commands based on the installed skill directory.
  - `skills/gmail/references/gmail-search-syntax.md`, `requirements.txt`, `scripts/gmail_api.py`, and `tests/test_auth.py`, `tests/test_checks.py`, `tests/test_gmail.py`, `tests/test_setup.py`: move with the directory; no content or function changes are planned.
  - `skills/gmail/scripts/auth.py`: move with the directory; keep `KEYRING_SERVICE = "google-workspace-gmail"` unchanged.
  - `README.md` and `skills/CATALOG.md`: add the `gmail` skill listing and correct the README skill count. Preserve the existing unrelated edits in these files.
  - Do not change installer scripts. They copy each skill directory by its folder name. Existing copies in external harnesses are outside this item.
  - Make no changes to OAuth scopes, Gmail operations or dependencies. No new script, function, class or API is required.
- Design checks: inspect all references to the old skill name; confirm the renamed folder contains each existing tracked file; run `git diff --check` after coding. Do not run tests unless the user asks. No checks have run for this proposal.
- Design approval: approved as **APR-GMAIL-DES-001** on 2026-11-17. Approval covers the rename design only.
- Iteration plan: [BL-016 Gmail rename plan](iterations/gmail-skill-rename-lifecycle.md).
- Coding approval: approved by the user on 2026-11-17 as **APR-GMAIL-CODE-001**. Approval covers the coding plan in the lifecycle record.
- Completion: Done on 2026-11-17 for approved scope revision 3. A follow-up corrected the skill description so it lists the available read and label functions. Checks passed; tests were not run. See [BL-016 lifecycle](iterations/gmail-skill-rename-lifecycle.md).
- History: revision 1 was a generic Gmail capability; revision 2 added everyday Gmail work; revision 3 separates the rename from the Gmail features. Revisions 68–69 record earlier proposals. User approved backlog revision 70 on 2026-11-17 and confirmed keeping current sign-in on 2026-11-17. Requirements were approved as APR-GMAIL-REQ-001; design was approved as APR-GMAIL-DES-001. Iteration approval remains separate.

#### BL-035 — Correct the README skill list
- Problem: the README names a skill that no longer exists, omits two public skills, and does not explain which skills its count includes.
- Intended outcome: make the README skill count and table match the public skill folders.
- Completed scope revision 1: replace `rss-reader` with `news-collector`; add `user-profile`; update the count to 24 and state that the count excludes the `software-development-*` workflow skills. Keep the table numbers contiguous. Do not change other README content, `skills/CATALOG.md`, or the software-development workflow skills.
- Evidence: `skills/news-collector/SKILL.md` and `skills/user-profile/SKILL.md` exist; `skills/rss-reader/` does not. There are 24 public skill folders outside the `software-development-*` group.
- Dependencies: none identified. Rank 21 after BL-019 in approved queue revision 20.
- User authorized the README changes and completion on 2026-11-29 after review of the file list and change summary in chat.
- Check: `git diff --check` passed. The README has 24 skill rows numbered 1–24. No tests were added or run; the change only updates documentation.
- Reviews: the main-chat code review confirmed that all 24 listed names match public skill folders. Security review found no private data or code changes. Simplification review found no extra files or changes outside the approved README scope. These reviews were not independent.
- Status: Done; stage complete.

#### BL-017 — Retrieve Gmail attachments
- Problem: the Gmail skill cannot retrieve message attachments.
- Intended outcome: let a user find and save an attachment from a selected message.
- Scope revision 1: list and retrieve attachments from selected messages. Save location, file limits, name conflicts and file safety were open.
- Approved scope revision 2: handle one or more attachments across one or more messages; allow all file types with no added size limit; save to a fixed folder set by the user and stored in a config file; ask before replacing an existing file; optionally display, summarize, or pass saved files to another skill when the user asks. No Gmail-side file parsing is required for those optional actions. The user approved this scope on 2026-11-20 as APR-GMAIL-ATTACH-SCOPE-001. Google/account and available-storage limits still apply.
- Evidence: user request, 2026-11-17. Gmail API provides an attachment retrieval method. [Gmail attachments reference](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments).
- Dependencies: BL-034 is Done. Rank 18 is in approved queue revision 18.
- Requirements: revision 1, GATT-001–009, approved as APR-GMAIL-ATTACH-REQ-001 on 2026-11-20.
- Architecture: revision 5 in [BL-017 architecture](iterations/gmail-attachments-architecture.md), approved as APR-GMAIL-ATTACH-ARCH-001 on 2026-11-23. It uses the completed shared settings provider for `global.output_directory`, combines Gmail command and API code in `gmail.py`, then removes `gmail_api.py`. Revision 5 replaces revision 4 after BL-034 completed.
- Design: revision 1 in [BL-017 design](iterations/gmail-attachments-design.md), approved as APR-GMAIL-ATTACH-DES-001 on 2026-11-23. It defines attachment commands, safe file names, exact replacement approval, provider use, and per-file results.
- Implementation plan: revision 1 in [BL-017 plan](iterations/gmail-attachments-plan.md), approved as APR-GMAIL-ATTACH-PLAN-001 on 2026-11-23.
- Coding: approved by the user on 2026-11-23 as APR-GMAIL-ATTACH-CODE-001. Coding has started within the approved file list.
- Status: Done. The user accepted one low-severity folder-name case without a code change. No data was overwritten in the reviewed flow.

#### BL-018 — Organize Gmail messages
- Problem: the Gmail skill cannot organize messages beyond changing one label on one message.
- Intended outcome: let a user organize messages with selected Gmail actions.
- Scope: search existing messages to resolve message IDs; read, apply or remove labels, archive, and star or unstar one or more selected messages. All read and change actions use the same search selection. No snooze or persistent rules for incoming mail.
- Evidence: user request, 2026-11-17 and 2026-11-24. Gmail supports query-based message listing and batch label changes. [Message listing](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list), [batch label changes](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/batchModify).
- Dependencies: none identified. Rank 19 is in approved queue revision 18.
- Requirements: revisions 1–4 in [BL-018 requirements](iterations/gmail-organize-requirements.md), approved as APR-GMAIL-ORG-REQ-001 through APR-GMAIL-ORG-REQ-004.
- Architecture: revision 3 in [BL-018 architecture](iterations/gmail-organize-architecture.md), approved as APR-GMAIL-ORG-ARCH-002 on 2026-11-24.
- Solution design: revision 2 in [BL-018 design](iterations/gmail-organize-design.md), approved as APR-GMAIL-ORG-DES-002 on 2026-11-24. Revision 1 is held because it uses the earlier function contract.
- Iteration plan: revision 1 in [BL-018 plan](iterations/gmail-organize-plan.md), approved as APR-GMAIL-ORG-PLAN-001 on 2026-11-24.
- Coding: approved as APR-GMAIL-ORG-CODE-001 on 2026-11-24; implementation and all planned checks are complete. The setup reference follow-up was approved as APR-GMAIL-ORG-DOC-001 on 2026-11-25. See the lifecycle record for review results.
- Status: Done; stage complete; backlog scope approved under queue revision 18.

#### BL-019 — Write Gmail messages
- Problem: the Gmail skill cannot create email for a user.
- Intended outcome: let a user prepare email in Gmail.
- Confirmed scope: create drafts, reply or reply-all, and forward. Support To, Cc, and Bcc. Use plain text only. Send one newly composed email at a time, only after the user confirms its recipients and content. Do not find or send saved drafts. Exclude HTML and attachments.
- Evidence: user request, 2026-11-17. Gmail API supports drafts and sending. [Gmail draft guide](https://developers.google.com/workspace/gmail/api/guides/drafts) and [Gmail API scopes](https://developers.google.com/workspace/gmail/api/auth/scopes).
- Dependencies: none identified. Rank 20 is in approved queue revision 18.
- Requirements: revision 1 in [BL-019 requirements](iterations/gmail-compose-requirements.md), approved as APR-GMAIL-WRITE-REQ-001 on 2026-11-25.
- Architecture: revision 1 in [BL-019 architecture](iterations/gmail-compose-architecture.md), approved as APR-GMAIL-WRITE-ARCH-001 on 2026-11-29.
- Design: revision 2 in [BL-019 design](iterations/gmail-compose-design.md), approved as APR-GMAIL-WRITE-DES-002 on 2026-11-29. It uses four functions in one Python file. Replies include the source text below the new text. Do not add an automatic signature.
- Iteration plan: revision 1 in [BL-019 plan](iterations/gmail-compose-plan.md), approved as APR-GMAIL-WRITE-PLAN-001 on 2026-11-29.
- Lifecycle: [BL-019 lifecycle](iterations/gmail-compose-lifecycle.md).
- Status: Done; stage complete; requirements, architecture, design, iteration plan, coding, tests, and reviews are complete; scope approved under queue revision 18. The focused tests pass, and the Python-version review finding is fixed. No live Gmail action was tested. See the lifecycle record for the previous-commit comparison.

#### BL-036 — Manage custom Gmail labels
- Problem: the Gmail skill can apply or remove labels on messages, but it cannot manage custom label definitions.
- Intended outcome: create, change, and delete custom labels in Gmail.
- Approved scope revision 1: create custom labels; change their name, color, and visibility; delete custom labels. Do not change system labels. Google accepts the existing `gmail.modify` permission for these actions. Deleting a label also removes it from every message and thread that uses it. Approved as APR-GMAIL-LABEL-SCOPE-001 on 2026-11-30.
- Evidence: the Gmail API supports label create, update, and delete. [Manage labels](https://developers.google.com/workspace/gmail/api/guides/labels), [label update](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/patch), [label delete](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels/delete).
- Dependencies: none identified.
- Requirements: revision 1 in [BL-036 requirements](iterations/gmail-labels-requirements.md), approved as APR-GMAIL-LABEL-REQ-001 on 2026-12-01. Revision 1 proposes simple color names mapped to Gmail-supported text and background values. It fetches full details by label ID when needed and groups independent multi-label requests in Gmail batch requests where supported.
- Architecture: revision 1 in [BL-036 architecture](iterations/gmail-labels-architecture.md), approved as APR-GMAIL-LABEL-ARCH-001 on 2026-12-01. It keeps code in `gmail.py`, uses the shared sign-in, batches independent calls, and requires `--confirm-delete` for label deletion.
- Design: revision 1 in [BL-036 design](iterations/gmail-labels-design.md), approved as APR-GMAIL-LABEL-DES-001 on 2026-12-02. It uses array inputs, one confirmation for each create/update group, and a named color map.
- Iteration plan: revision 1 in [BL-036 plan](iterations/gmail-labels-plan.md), approved as APR-GMAIL-LABEL-PLAN-001 on 2026-12-03.
- Coding proposal: [BL-036 lifecycle](iterations/gmail-labels-lifecycle.md#coding-stage), approved as APR-GMAIL-LABEL-CODE-001 on 2026-12-03.
- Implementation: complete in the three approved Gmail files. The offline Gmail tests pass (123). Main-chat code, security, and simplification reviews pass. See [BL-036 lifecycle](iterations/gmail-labels-lifecycle.md) for exact checks, review limits, and known risks.
- Rank: 22 in approved queue revision 20. Status: Done; stage complete. No next queue item is selected.

#### BL-037 — Manage automatic Gmail label rules
- Problem: the Gmail skill cannot create or manage rules that label new mail.
- Intended outcome: let the user create, view, change, and delete rules that add or remove labels from new incoming messages.
- Approved scope revision 1: list, create, replace, and delete Gmail filters. Limit rule actions to adding or removing labels. Use Gmail search syntax for match criteria. Apply rules to new incoming messages only; do not change existing messages. Approved as APR-GMAIL-FILTER-SCOPE-001 on 2026-11-30.
- Google has no filter update method, so a rule change must replace the existing filter. A filter can apply one custom label. Filter management needs `gmail.settings.basic`, which also allows changes to other basic Gmail settings. The user approved this permission for the backlog scope. A later shared sign-in change and Google consent are still required.
- Evidence: Gmail filters support match criteria and label actions. The API supports create, get, list, and delete, but no update. [Manage Gmail filters](https://developers.google.com/workspace/gmail/api/guides/filter_settings), [filter methods](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.settings.filters), [Gmail permission scopes](https://developers.google.com/identity/protocols/oauth2/scopes).
- Dependencies: none identified.
- Open questions for requirements: confirmation before creating, replacing, or deleting a rule; exact format for rule criteria and results.
- Rank: 23 in approved queue revision 20. Status: Ready; stage requirements. Requirements are not approved.

#### BL-038 — Classify Gmail messages with review labels
- Problem: the Gmail skill does not classify selected messages into user-defined review labels.
- Intended outcome: let the user review message labels and decide what action to take.
- Approved scope revision 1: read selected messages by using the existing Gmail skill and script. Choose labels from three user-approved groups: reading priority (Read now or Read later), message type (choose from the user's types based on message content), and retention (Keep, Optional delete, or Delete). Show one group summary and ask for confirmation before applying labels. Use existing Gmail label functions and labels. Do not delete, archive, or move messages. Do not duplicate Gmail API or label-change code. Approved by the user on 2026-12-01.
- Evidence: the existing Gmail skill supports search, message reads, and confirmed group label changes. [Gmail skill](../skills/gmail/SKILL.md). Gmail labels organize messages, and Gmail API supports group label changes. [Manage Gmail labels](https://developers.google.com/workspace/gmail/api/guides/labels), [batch label changes](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/batchModify).
- Dependencies: BL-018 (Done) provides message search, read, and confirmed label changes. Target labels must exist before use.
- Open questions for requirements: how to choose Read now versus Read later and Keep versus Optional delete versus Delete; how to report uncertain classifications; whether the skill creates missing target labels through BL-036 or asks the user to create them.
- Queue placement: unranked. Approved queue revision 20 remains unchanged; rank and queue placement await approval.
- Status: Ready; stage requirements. Requirements are not approved. No code changed.

Research used Google developer documentation only. No live Gmail account was used.

### Google Calendar

#### BL-020 — Find and read Calendar events
- Problem: the repository has no Calendar skill to answer a user's questions about events.
- Intended outcome: find events in a date range and show their key details.
- Scope: list and read events in a date range. Requirements discovery confirms all calendars returned as available to the signed-in account, asks for a range when the request has none, returns each recurring occurrence in range, shows title/time/organiser by default, allows invitees on request, and labels busy intervals without event details “unnamed”.
- Evidence: user direction, 2026-11-17. Calendar API supports event listing and event details. [Calendar events list](https://developers.google.com/workspace/calendar/api/v3/reference/events/list).
- Dependencies: none. BL-020 ranked 21 under queue revision 18 when selected; it ranks 24 under approved queue revision 20.
- Requirements decisions: search all calendars returned as available to the signed-in account; ask for a date range if the request has none; return each recurring event occurrence in the requested range; show title, time, and organiser by default; allow invitees when requested; label busy intervals without event details “unnamed”.
- Requirements: revision 1 in [BL-020 requirements](iterations/calendar-events-read-requirements.md), approved as APR-CAL-READ-REQ-001 on 2026-11-29. It uses the primary calendar's time zone for timed results and dates for all-day events.
- Architecture: revision 2 in [BL-020 architecture](iterations/calendar-events-read-architecture.md) proposes adding `calendar.calendarlist.readonly` and `calendar.events.freebusy` beside `calendar.events`. It keeps the approved calendar-list and busy-time behavior and prepares the shared sign-in for future event creation. Architecture approval is pending.
- Lifecycle: [BL-020 lifecycle](iterations/calendar-events-read-lifecycle.md).
- Status: Blocked (parked at user request); stage architecture; backlog scope approved under queue revision 18. Requirements revision 1 is approved. Architecture revision 2 still awaits approval.

#### BL-021 — Create and change Calendar events
- Problem: a user cannot ask a repository skill to add or change a Calendar event.
- Intended outcome: create or update an event when the user requests it.
- Scope: event creation and updates. Time zone, recurrence, guests, reminders and sending guest notifications remain open.
- Evidence: user direction, 2026-11-17. Calendar API provides event insert and update methods. [Calendar API reference](https://developers.google.com/workspace/calendar/api/v3/reference).
- Dependencies: none identified. Rank 25 is in approved queue revision 20.
- Open questions: Which event fields can the skill set, and when must it ask before notifying guests?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-022 — Cancel events and manage invitations
- Problem: a user cannot cancel an event or respond to an invitation through a repository skill.
- Intended outcome: let a user cancel selected events or manage event invitations.
- Scope: cancellation and invitation responses. Guest notifications, organizer status and recurring-event cases remain open.
- Evidence: user direction, 2026-11-17. Calendar API exposes event update and deletion methods; updates can notify guests. [Calendar update reference](https://developers.google.com/workspace/calendar/api/v3/reference/events/update) and [Calendar API reference](https://developers.google.com/workspace/calendar/api/v3/reference).
- Dependencies: none identified. Rank 26 is in approved queue revision 20.
- Open questions: Should the skill cancel events, accept/decline invitations, or both? Require exact confirmation before each change?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

### Google Drive

#### BL-023 — Find and inspect Drive files
- Problem: the repository has no Drive skill to find a user's files.
- Intended outcome: search Drive and show selected file details.
- Scope: list, search and inspect file names and metadata. Search folders and shared drives remain open.
- Evidence: user direction, 2026-11-17. Drive API supports file listing and reading metadata. [Drive API reference](https://developers.google.com/workspace/drive/api/reference/rest/v3).
- Dependencies: none. Rank 27 is in approved queue revision 20.
- Open questions: Should the first version see only user-selected files or search all files the user can access?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-024 — Download and export Drive files
- Problem: a user cannot retrieve a selected Drive file through a repository skill.
- Intended outcome: download ordinary files or export Google documents to a user-selected format.
- Scope: download and export only. Local save path, allowed formats, file size and overwrite rules remain open.
- Evidence: user direction, 2026-11-17. Drive API has download and export methods. [Drive API reference](https://developers.google.com/workspace/drive/api/reference/rest/v3).
- Dependencies: BL-023. Rank 28 is in approved queue revision 20.
- Open questions: Which file types and export formats should the skill support? Where should it save files?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-025 — Add files to Drive
- Problem: a user cannot add a local file to Drive through a repository skill.
- Intended outcome: upload a chosen file or create a Drive file.
- Scope: file upload and creation only. Destination folder, duplicate names and supported file types remain open.
- Evidence: user direction, 2026-11-17. Drive API provides file create and upload methods. [Drive file create](https://developers.google.com/workspace/drive/api/reference/rest/v3/files/create).
- Dependencies: BL-023. Rank 29 is in approved queue revision 20.
- Open questions: Which file types and destination rules should the first version support?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-026 — Organize and share Drive files
- Problem: a user cannot organize or share Drive files through a repository skill.
- Intended outcome: move or rename files and manage sharing when requested.
- Scope: moving, renaming, trashing and changing access are candidates. Exact actions, recipients and confirmation rules remain open.
- Evidence: user direction, 2026-11-17. Drive API supports file updates and permanent deletion; access scopes vary from selected files to broad Drive access. [Drive API reference](https://developers.google.com/workspace/drive/api/reference/rest/v3) and [Drive API scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth).
- Dependencies: BL-023. Rank 30 is in approved queue revision 20.
- Open questions: Which organization and sharing actions should be included? Require confirmation before changing access or deleting a file?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

### Google Tasks

#### BL-027 — nd and read Google Tasks
- Problem: the repository has no Tasks skill to show task lists and tasks.
- Intended outcome: find and read a user's task lists and tasks.
- Scope: list and read only. Completed tasks and task-list selection remain open.
- Evidence: user direction, 2026-11-17. Tasks API provides task-list and task read methods. [Tasks API reference](https://developers.google.com/tasks/reference/rest/v1/tasks).
- Dependencies: none. Rank 31 is in approved queue revision 20.
- Open questions: Should the skill show completed tasks, task notes and due dates?
- Status: Ready; stage requirementFis; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-028 — Create and update Google Tasks
- Problem: a user cannot create or edit tasks through a repository skill.
- Intended outcome: create tasks and change their title, notes, due date or position.
- Scope: task creation and updates. Task list choice and date handling remain open.
- Evidence: user direction, 2026-11-17. Tasks API supports insert, update, patch and move methods. [Tasks API reference](https://developers.google.com/tasks/reference/rest/v1/tasks).
- Dependencies: BL-027. Rank 32 is in approved queue revision 20.
- Open questions: Which task fields may the skill set, and how should it handle missing dates or task lists?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-029 — Complete and remove Google Tasks
- Problem: a user cannot mark tasks complete or remove tasks through a repository skill.
- Intended outcome: mark tasks complete and delete selected tasks when asked.
- Scope: completion and deletion. Clearing all completed tasks is not included unless later approved.
- Evidence: user direction, 2026-11-17. Tasks API supports task updates, deletion and clearing completed tasks. [Tasks API reference](https://developers.google.com/tasks/reference/rest/v1/tasks).
- Dependencies: BL-027. Rank 33 is in approved queue revision 20.
- Open questions: Require exact confirmation before deleting a task? Should bulk clearing stay out of scope?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

### Google Contacts

#### BL-030 — Find and read Google Contacts
- Problem: the repository has no Contacts skill to find a user's contacts.
- Intended outcome: search and read personal contacts.
- Scope: personal contacts only. Search fields and displayed details remain open. Organization directory search stays out of scope.
- Evidence: user direction, 2026-11-17. People API supports listing and searching contacts. [People API contacts guide](https://developers.google.com/people/v1/contacts).
- Dependencies: none. Rank 34 is in approved queue revision 20.
- Open questions: Which search fields and contact details should the skill show?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-031 — Add and update Google Contacts
- Problem: a user cannot add or update a personal contact through a repository skill.
- Intended outcome: create a contact or change selected contact details.
- Scope: create and update personal contacts. Supported fields and duplicate handling remain open.
- Evidence: user direction, 2026-11-17. People API supports creating and updating personal contacts. [People API contacts guide](https://developers.google.com/people/v1/contacts).
- Dependencies: BL-030. Rank 35 is in approved queue revision 20.
- Open questions: Which contact fields may be changed? How should the skill identify a contact before an update?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

#### BL-032 — Delete Google Contacts
- Problem: a user cannot delete a personal contact through a repository skill.
- Intended outcome: delete a contact selected by the user.
- Scope: delete one identified personal contact. Bulk deletion and directory contacts are excluded.
- Evidence: user direction, 2026-11-17. People API provides a delete-contact method. [People API contacts guide](https://developers.google.com/people/v1/contacts).
- Dependencies: BL-030. Rank 36 is in approved queue revision 20.
- Open questions: What exact confirmation should be required before deletion?
- Status: Ready; stage requirements; backlog scope approved under approved queue revision 15. Requirements not approved.

- History: backlog revisions 68–69 recorded broad Gmail and Google service proposals. Revision 70 split them into BL-016–BL-032 in service order. The user approved backlog revision 70 on 2026-11-17, recorded as approved queue revision 15. Requirements approval remains separate.

### BL-033 — Add a reusable Google authentication provider

- Problem: Gmail currently owns its OAuth setup, status, revoke, keyring storage and credential retrieval. Other Google service skills are planned, but no shared provider exists.
- Intended outcome: add a `google-auth-provider` skill that owns authentication code and provides `authorise`, `check_status`, `refresh_auth`, `get_token`, and `revoke_auth` functions for Google service skills.
- User direction, 2026-11-17: Gmail, Calendar and other service skills ask the model to invoke the provider functions. Each service requests authorisation with its own required scopes. Service skills use the provider skill; they do not copy its code.
- Approved scope revision 3: keep the current Desktop OAuth flow. When a service needs a new scope, request the full union of existing and new scopes in a new consent flow. Replace the shared keyring entry only after full validation; keep the old entry on failure. The user chose this option as APR-GAUTH-SCOPE-001 on 2026-11-18.
- Requirements: revision 1, GAUTH-001–009, approved as APR-GAUTH-REQ-001. Revision 2 updates GAUTH-002 and GAUTH-009 for full reauthorisation with the scope union; approved as APR-GAUTH-REQ-002 on 2026-11-18. See [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md).
- Evidence: direct user requests, 2026-11-17. `skills/gmail/scripts/auth.py` owns Gmail auth and stores credentials under `google-workspace-gmail`; Gmail service code calls `credentials_for_use`. Google says Desktop OAuth does not support incremental authorisation. The user chose a full reauthorisation with the old and new scopes when a service needs new access. [Google Desktop OAuth guide](https://developers.google.com/identity/protocols/oauth2/native-app), checked 2026-11-18.
- Dependencies: none identified. Rank 33 is in approved queue revision 17.
- Requirements proposal: [Google auth provider lifecycle](iterations/google-auth-provider-lifecycle.md), revision 2, GAUTH-001–GAUTH-009. It records the shared keyring entry, full reauthorisation for added scopes, and the five requested provider functions.
- Requirements: GAUTH-001–GAUTH-009 approved as APR-GAUTH-REQ-001 on 2026-11-17. See [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md).
- Architecture proposal: revision 2, in [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md). The model uses provider commands to prepare shared credentials. Service scripts then read the same keyring entry without showing tokens to the model.
- Architecture: revision 2 approved as APR-GAUTH-ARCH-001 on 2026-11-18. It sets the shared-keyring and model-directed provider flow.
- Architecture: revision 3, full reauthorisation with the scope union and shared-keyring flow, approved as APR-GAUTH-ARCH-002 on 2026-11-18.
- Solution design: revision 1 in [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md), approved as APR-GAUTH-DES-001 on 2026-11-19.
- Iteration plan: revision 1 in [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md), approved as APR-GAUTH-IT-001 on 2026-11-19.
- Coding: approved as APR-GAUTH-CODE-001 on 2026-11-19. Implementation is complete.
- Testing: approved as APR-GAUTH-TEST-001 on 2026-11-20. The focused provider and Gmail tests passed; the unrelated orphan `test_checks.py` was not included because its `checks` module is absent.
- Status: Done. Requirements revision 2, architecture revision 3, solution design revision 1, iteration plan revision 1, coding and focused test work are approved. No release action was requested.

Retired IDs: BL-002, BL-003, BL-004, BL-005, BL-006, BL-007, BL-008, BL-010, BL-011, BL-012, BL-013 and BL-014. Do not reuse these IDs. See the [archive](iterations/retired-backlog-items-revision-10.md).

### BL-015 — Expose database CRUD operations to the LLM

- Problem: database creation, configuration and table operations are not available through a clear set of callable Python tools; existing database use is embedded in import functions.
- Intended outcome: add functions to create or link an existing database, update its configuration, and perform create/read/update/delete operations for each of five tables. Refactor other functions to use these operations so an LLM can call them. The user selected one public function per table for each operation; architecture proposes shared private helpers. Scope revision 2 adds `transactions.user_comment` and a safe update for existing databases.
- Evidence: direct `/plan` request, 2026-11-10. `tools/database.py` is empty. `skills/banking-financial-history/scripts/bank_history.py` contains direct SQLite schema and query operations across five tables.
- Dependencies: BL-001. Rank 15 is a proposed placement after the existing ranked items. BL-015 was active in single mode before completion; approved queue revision 9 remains unchanged.
- Database link rule: inspect the five expected tables. If they are missing, ask whether to create the tables or use another database. User confirmed this on 2026-11-12.
- Settings rule: save the selected history directory in the existing financial-history settings file and preserve other settings. User approved a settings file on 2026-11-12.
- Python interface: use plain Python functions called by the financial-history skill's Python runner. Do not add LangChain or MCP wrappers in this feature. User selected this option on 2026-11-13.
- Scope revision 2: add a nullable `user_comment` field to `transactions`. Update only the transaction row and keep original statement evidence unchanged. On linking a compatible existing database, add only the missing column and preserve existing rows. This is the only schema update in this revision. Scope change approved as APR-DB-SCOPE-002 on 2026-11-13.
- Scope revision 3: delete dependent rows when database links require it; deleting a source statement record removes its child transaction, while deleting a transaction keeps its source record and clears its `transaction_id` link. Keep source evidence fields and files on disk. Requirements DBR-010–DBR-011 and architecture ADR-DB-010 remain approved as APR-DB-REQ-003 and APR-DB-ARCH-003.
- Scope revision 4: one shared Read function accepts an optional free-text expression after `WHERE`, selected columns, `GROUP BY`, and summaries. Without a `WHERE` expression, it uses all rows from the selected table. The filter applies only to the selected table, with separate bound values. Initial summaries are `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX`. Read requirements DBR-012 were approved as APR-DB-REQ-004. Read requirements and architecture decisions from revision 3 are superseded; delete decisions remain unchanged.
- Scope revision 5: use one Read function per table and keep the scope revision 4 filter, values, selected columns, grouping, summaries, and safety rules. The table is fixed by each function name. Requirements DBR-013 were approved as APR-DB-REQ-005.
- Status: Done. The follow-up fix starts a write transaction before Create and Update validate linked rows. A concurrent check passed; the statement-upload tests passed (12 tests, 12 subtests); Python compilation and `git diff --check` passed. Code review, security review, and simplification review found no remaining issue in this change. Ruff was not available. No test files changed and no real financial history was used. BL-015 remains outside approved queue revision 9.

The nine retired item IDs and their approved scope text remain in the [queue revision 10 archive](iterations/retired-backlog-items-revision-10.md). Do not reuse these IDs.

### BL-001 — Persistent ingestion, account/card inventory and coverage

Current status: **Done for scope revision 9.** The user approved design revision 6 as APR-ING-DES-007 and revised step 4 as APR-ING-IT4-002. Implementation adds checked amount-format evidence and Excel workbook epoch handling, structured whole-statement errors, malformed format checks, and tracked tests. All five test files passed 157 tests and 166 subtests in the Coordinator's final run. Compilation and `git diff --check` passed. Ruff is unavailable. Independent code and security reviews passed after repairs. No real history was used and no install was performed.

### BL-001 history (historical checkpoints)

Lifecycle record: [bank ingestion lifecycle](iterations/bank-ingestion-lifecycle.md), [Product Owner requirements plan](iterations/bank-ingestion-requirements-product-owner-plan.md). Product Owner PLAN-BANK-001 r1 selected the highest ranked Ready unfinished item after the user asked `/plan next` on 2026-10-26. The statements below record earlier stages; later approvals and the completion record supersede their status.

Historical requirements checkpoint: [revision 3](iterations/bank-ingestion-requirements.md) was approved under APR-ING-REQ-003, including header-period cases, ING-010-A–J and defaults. Revisions 1/2 remain unapproved snapshots.

Historical architecture checkpoint: [revision 1 proposal](iterations/bank-ingestion-architecture.md), ARCH-D01–D06 plus dependency/security boundaries, returned by Architect ARCH-BANK-001 r1. Its pending approval status was later superseded by architecture revision 2 approval, design approval and implementation approvals.

Historical change, 3 November 2026: the user requested a header-date comparison before a repeat import. [Requirements revision 4](iterations/bank-ingestion-requirements.md) changed the standard import rule for fully covered periods and accepts new data only for uncovered periods. The user approved requirements revision 4, then architecture revision 2, design revision 3 and implementation steps 1–3. Current status appears above.

- Problem: PDF tables and bank exports vary; unverified extraction undermines all analysis.
- Intended outcome/scope: one reusable ingestion skill using existing `pdf`/`xlsx` capabilities for supplied text PDFs and CSV/XLSX from personal bank and credit-card accounts. Preserve source/page/row, raw description, account alias, dates, signed amount and currency, distinguishing unknown values. Flag extraction uncertainty, overlapping periods and reconciliation differences; identify unavailable balances rather than claiming reconciliation. Recognise scanned inputs as unsupported in this version. Keep currencies separate.
- Scope revision 2 extension (historical): persist reusable transaction history across sessions for savings, transaction and credit-card accounts; incrementally add statements. At this point, storage and source retention remained open. Later scope revision 8 selected local SQLite and retained original copies.
- Scope revision 3 supersedes monthly-input wording: accept any statement frequency and changes per account, including custom/ad hoc ranges. Track the union of verified coverage intervals separately from transaction dates. Overlaps add no extra coverage; uncertain or partial imports do not silently establish complete coverage. Infer and adapt cadence per account where evidence permits, but use it only for expectations, never as proof of coverage. Assess exact gaps within an agreed review horizon and account active dates; request the missing date range, not a particular count of files. Declared statement/export range or user confirmation supports boundaries; transaction min/max alone does not. Record covered, missing, partial/failed, uncertain and unavailable ranges distinctly. A confirmed no-activity period is not equivalent to an uploaded statement. The latest covered date is not necessarily today.
- Scope revision 4 confirms a durable inventory for each account and its date ranges, updated after each import/correction. Track coverage status and supporting sources; derive exact missing intervals within the review horizon. Expose this inventory to Banker and all analyses. User reference: immediate-analysis/account-inventory clarification, 2026-10-24.
- Scope revision 5: accept multiple files in one batch, across accounts and overlapping/different periods. Record each file's outcome: imported, already represented, partially imported, failed or unsupported, with reasons/source evidence. Successful files contribute to saved history/coverage even when others fail; failed or uncertain portions do not establish verified coverage. Immediately analyse usable data, label gaps and request only unresolved ranges. Reference: user batch-upload clarification, 2026-10-24; [batch/context discovery plan](iterations/banker-batch-context-discovery-product-owner-plan.md).
- Scope revision 6: distinguish accounts from linked cards/payment instruments. Preserve account balances, debt and coverage once even when several cards share the account. Link cards using statement evidence or user confirmation; matching masked digits alone does not establish identity. Keep original-file retention, persistence location and files/database choice open for later evaluation. Evaluate exact totals, correction integrity, import recovery, portability and retention; vectors are optional similarity retrieval and must not be the source for balances or coverage. Reference: latest user storage/consolidation decisions, 2026-10-24, and [tagging discovery plan](iterations/banker-tagging-discovery-product-owner-plan.md); E11/E12/E13.
- Scope revision 7: one shared authoritative history for ingestion, tagging and reporting scripts. Consider transactions/accounts/tagging mappings as core record groups, with linked cards, dated balance observations, import/source evidence and disjoint coverage intervals as supporting records. Preserve original descriptions and transaction/posting dates where supplied. Balance observations carry date, type and source; targets and required safety buffers remain distinct user settings. Maintain correction provenance and exact monetary values with explicit currency precision rather than binary floating-point totals. Files/SQLite/service database and optional vector retrieval remain candidates, not selected schema/architecture. Reference: user storage brainstorming, 2026-10-25, [storage discovery plan](iterations/banker-storage-discovery-product-owner-plan.md), E16–E19.
- Scope revision 8: use one local personal SQLite dataset as shared persistent history for ingestion, tagging, analysis and reporting. Retain original statement copies in a source folder alongside the database, preserving provenance. Start with generic text PDF and CSV/XLSX support, not restricted to named banks; ambiguous/unsupported layouts retain explicit import outcomes and coverage uncertainty. This supersedes earlier storage-candidate/source-retention uncertainty. Later requirements, architecture and design approvals defined implementation. Reference: user's final choices, 2026-10-26, [final proposal plan](iterations/banker-final-proposal-product-owner-plan.md).
- Scope revision 9: pass date patterns and amount separator/grouping values as strings on each record. Use Python date parsing/formatting and exact decimal conversion. If any date or amount format is invalid or conversion fails, stop that whole statement and raise a structured, actionable field error; do not save rows or coverage from that statement. Keep the existing source, sign and no-guess checks. Other import uncertainties retain the approved partial-import behavior. User requested string variables and whole-statement stop on 5 November 2026; design approval APR-ING-DES-006.
- Rationale/evidence: local PDF and XLSX skills already cover extraction/import; E1 and E3 support traceability and minimisation. Shared ingestion prevents divergent analysis totals.
- Design and implementation resolved data records, location, recovery and deletion behaviour. SQLite, source-copy retention and generic initial support are selected. No sample statements were supplied; tests use generated data, so support for real statement layouts remains unverified.
- Dependencies: none. Direct-request reference: user `/backlog`, 2026-10-24, and format/account discovery answers. Scope approval: APR-BANK-008 (2026-10-26).
- Lifecycle and completion records: [Product Owner plan](iterations/bank-statement-discovery-product-owner-plan.md), [Coordinator plan](iterations/bank-ingestion-step-3-coordinator-plan.md), [independent test plan](iterations/bank-ingestion-step-3-tester-plan.md), [code review](iterations/bank-ingestion-step-3-code-reviewer-plan.md) and [security review](iterations/bank-ingestion-step-3-security-reviewer-plan.md). Design revision 5 is approved as APR-ING-DES-006; implementation awaits a separate approval.

### BL-006 — Retired

- Current scope: use `banking-financial-history/SKILL.md` and the existing database Read functions for on-demand analysis and reports. Do not add a Python analysis engine or save analysis results, budgets, goals or report versions.
- Supported questions: duplicate and unusual entries; recurring payments; spending and cash flow; fees and interest; conditional forecasts; recurring price changes; and comparisons with goals or budgets the user supplies for that request.
- Output: give the selected executive summary and detailed report when requested. State the period, currencies, coverage gaps, evidence and assumptions. Keep uncertain or uncategorised rows visible. Create a report file only when requested, using an existing document skill.
- Limits: do not edit transactions, save classifications or transfer links, or promise alerts. The current skill reads one table at a time and does not page Read results. Category analysis needs saved tags; if tags are unavailable, report uncategorised activity.
- Scope revision 4 was approved as APR-BANK-REVIEW-001 on 2026-11-15. Earlier scope text is in the [queue revision 10 archive](iterations/retired-backlog-items-revision-10.md).
- On 2026-11-15, the user approved retiring BL-006 as a separate item and keeping the current financial-history skill. No requirements proposal or skill change is needed.
- On 2026-11-15, the user approved removing BL-006 as a dependency of BL-007 so it can use the existing financial-history skill. Queue revision 13 selects BL-007 at requirements.
- Scope revision 4 remains in the [retired item archive](iterations/retired-backlog-items-revision-10.md). Do not reuse BL-006.

### BL-007 — Retired

- Problem: users need one conversational guide to gather missing inputs, invoke repeatable analyses and explain what matters across accounts.
- Intended outcome/scope revision 1: add a distributed subagent named `banker`; it invokes ingestion/coverage and analysis/reporting skills, presents missing or uncertain date ranges, requests inputs that cover those ranges, and remembers supplied coverage. Adapt to each account's observed statement timing without requiring fixed periods or counts. Turn calculated summaries from one or more skills into a plain-language executive summary and prioritised suggested actions, with numerical claims traceable to results and source evidence.
- Scope revision 2: user confirms immediate available-data analysis with gaps labelled, rather than waiting for completeness or asking permission to proceed. Consult/update the durable account/date-range inventory; ask for missing ranges alongside results and refresh affected findings after new data arrives. Label affected comparisons and forecasts provisional or unavailable where evidence is insufficient; never invent missing transactions/balances. Present conditional shortfall warnings from the financial-history skill when its evidence supports them. User reference: immediate-analysis/account-inventory clarification and forecast request, 2026-10-24.
- Scope revision 3: Banker works in its own isolated working context. The main chat receives summary reports and the executive summary, including material warnings, data limitations and unresolved missing-range requests. Detailed transaction records, extraction outputs and processing logs remain in Banker's context or saved artifacts. Resume from durable inventory, history, corrections, findings and report records rather than previous chat context. Numeric claims remain traceable to saved results. Actual isolation/handoff must be verified later; this is not a demonstrated privacy boundary. Reference: user context-separation clarification, 2026-10-24; batch/context discovery plan linked under BL-001.
- Scope revision 4: invoke the dedicated tagging skill where needed, surface ambiguous tags/consolidation and missing buffer settings without withholding other findings. Executive synthesis covers supplied accounts collectively with account-specific risks and evidence-supported card breakdowns. Selected summary+detailed report output supersedes workbook-related uncertainty. Reference: latest user tagging/report/consolidation decisions, 2026-10-24; tagging discovery plan under BL-001.
- Boundaries: separate facts, uncertain interpretations and optional actions. Suggested checks may concern an unfamiliar charge, recurring price change or missing data. Sending messages, disputing charges, cancelling services and moving money remain outside scope. No autonomous financial actions or schedules proposed.
- Rationale/evidence: direct user Banker brainstorming and variable-frequency/range-coverage clarification, 2026-10-24. Existing agent definitions and skill Python helpers establish repository conventions, not implemented financial capability.
- On 2026-11-15, the user decided the separate Banker feature was not required and approved closing the requirements proposal. The current financial-history skill already checks periods and gaps, reports limits, and gives an after-import health check.
- No subagent, separate context, new skill instructions, application, or code is planned. Do not reuse BL-007.
- Scope revisions 1–4 remain in the [retired item archive](iterations/retired-backlog-items-revision-10.md).
- Lifecycle records: [Banker Product Owner plan](iterations/banker-discovery-product-owner-plan.md), [Coordinator plan](iterations/bank-statement-discovery-coordinator-plan.md). Completion evidence: none.

### BL-009 — Transaction tagging and merchant identification skill

- Current status: **Done.** User approved removing the database version marker because new installs create a fresh database. See the [BL-009 lifecycle](iterations/bank-tagging-lifecycle.md).
- The implementation uses `skills/banking-financial-history/scripts/bank_history.py`. New histories include the tagging schema. Setup asks before it adds missing tables or fields to a linked history.
- Focused tests pass: 25 tests and 12 subtests. Compilation and diff checks pass. Main-chat code, security and simplification reviews pass. These reviews are not independent. Ruff is not installed.
- No saved history was opened or changed. The skill was not installed. No further BL-009 action is active.

### BL-010 — Retired

- On 2026-11-15, the user decided the feature had no separate value because the LLM can already answer financial questions from the saved SQLite data. The user approved retiring BL-010 and removing it as a BL-006 dependency.
- Keep the existing account, currency, transfer and card-payment guidance in `banking-financial-history/SKILL.md`. Do not add dedicated code, schema, or saved transfer links for this item.
- Scope revisions 1 and 2 remain in the [retired item archive](iterations/retired-backlog-items-revision-10.md). Do not reuse BL-010.

## Storage and workbook distinction

Storage remains open: evaluate authoritative structured history in files or a database for exact calculations, stable identity, corrections, recovery and portability; retain source/report files according to chosen retention policy. Optional vector retrieval may help find similar descriptions/explanations, but must not determine balances, coverage or exact transaction identity from approximate matches. E11 and E12 support these different purposes, not a choice of technology. No database, vector service or embedding transfer approved.

**Historical discussion above and below is superseded by the 2026-10-26 choice:** SQLite is selected for one local personal dataset, source copies retained alongside it. Vectors remain unselected. The candidate comparison is retained as decision history; it is not an unresolved engine choice. Detailed schema/design and runtime/data-security verification remain later-stage work.

### Storage brainstorming — 2026-10-25

| Candidate | Product fit / tradeoff |
|---|---|
| CSV/JSON files | Easy inspection/export; linked corrections, import outcomes and consistent updates require additional care |
| SQLite | Strong candidate for individual local use: shared structured records in a database file, accessible through Python without a separate server; not selected |
| Service database | Candidate when multiple users/devices/sessions must update shared history concurrently; additional operational decisions |
| Optional vectors | Similar-description/explanation retrieval only; defer unless a demonstrated use case justifies it |

Core conceptual records, not an approved schema:

- Transactions across all accounts/cards: stable identity, account/card links, signed exact amount/currency, transaction/posting dates, raw description, merchant/tags and source/correction references.
- Accounts: bank/type/currency, active dates, linked instruments, user target and required safety buffer. A latest balance may be a convenient view of dated observations, never an undated assertion of live funds.
- Tagging mappings: confirmed match criteria, assigned merchant/category/tags, reusable scope, provenance and corrections. Transaction-only overrides must not become blanket vendor rules.
- Supporting records: linked cards; dated balance observations; import/file outcomes and transaction-to-source evidence; coverage intervals. One minimum/maximum date cannot represent a gapped history, and one transaction can appear in multiple overlapping imports.

Reporting scripts read the same authoritative data and saved tags; they must not create competing versions of history. Exact amount representation must respect currency precision (for example suitable minor units or decimal arithmetic), not assumed two-decimal binary floats. E16–E19 inform this discussion; no database/schema/interface selected, scripts run or storage trial performed.

The proposed workbook was for filtering transactions, inspecting/correcting tags, checking totals and export. It is not required by the selected executive-summary/detailed-report output and does not decide persistence. It is excluded as a required deliverable.

## Coverage examples and proposed interaction

- One account has 1–31 January and 15 January–28 February: verified coverage is continuous 1 January–28 February; overlapping rows still require import deduplication separately.
- One statement covering the full quarter can establish that quarter without three monthly files.
- An account has 1–12 January and 20–31 January: request data covering 13–19 January, in any suitable statement/export. Do not infer zero activity.
- A quiet statement covering a month may have no transaction rows; its declared period still matters. An ad hoc export with no reliable range leaves coverage uncertain until clarified.
- Banker proposes or confirms the review horizon and expected accounts/active dates, ingests files, updates account/range inventory and immediately invokes available-data analyses. Results label exact gaps and affected conclusions while Banker requests missing ranges. New inputs refresh the inventory and analyses. It does not repeatedly request resolved ranges or treat frequency changes alone as gaps.

## Financial interpretation and report guardrails

- Transfers between owned accounts, including into savings, are not new external income or spending. Savings-account balance growth can reflect transfers and interest; it does not automatically measure newly earned savings.
- Credit-card purchases count toward spending; repayments reduce cash and card debt and must not count as spending a second time. Show unmatched or uncertain transfer links.
- Show deposit balances and card liabilities separately. Any combined position is limited to supplied accounts within each currency, not full net worth.
- Statement closing balances are dated historical values, not current available funds. Missing accounts, months and balance fields remain visible.
- Default monthly report questions: What came in and went out? Where did spending change? How did savings balances and card debt change? Which duplicate/unusual charges need review? Which bills/subscriptions changed? What data is missing?

## Shared boundaries and proposed safeguards

No bank login/live banking integration, payments, disputes, cancellations, investment/tax advice, confirmed fraud classification, currency conversion, new installer logic or replacement document parsers. Scanned-PDF support is deferred, without a committed backlog item. Existing DOCX/PDF skills can support reports if selected.

Proposed safeguards: account aliases and minimal identifiers in outputs; synthetic examples; explicit handling of intermediate files; disclose third-party processing before transferring statement data. Do not promise local-only processing solely because extraction runs locally: runtime/model handling must also be established. These safeguards are scope proposals, not a legal-compliance certification.

Durable history adds user-controlled storage-location, retention, original-file handling, export, deletion and recovery questions. Preserve category corrections and review decisions across imports; avoid unnecessary identifying details. No actual financial data is stored by this backlog work.

## Research evidence

- **E0 — Project evidence:** [README](../README.md), [PDF skill](../skills/pdf/SKILL.md), [XLSX skill](../skills/xlsx/SKILL.md), [DOCX skill](../skills/docx/SKILL.md). PDF extraction and OCR already exist; XLSX supports tabular analysis/reporting. OCR availability does not include scans in the first-version scope. DOCX is optional reporting support.
- **E1 — Consumer workflow:** [ASIC Moneysmart: Track your spending](https://moneysmart.gov.au/budgeting/track-your-spending). Supports transaction review, categories, periodic bills, unknown charges and unused subscriptions.
- **E2 — Transaction ambiguity:** [Plaid transaction troubleshooting](https://plaid.com/docs/transactions/troubleshooting/) and [transaction states](https://plaid.com/docs/transactions/transactions-data/). Discuss duplicate-data causes and pending/posted changes. Applied by analogy to imported statements; no Plaid integration proposed.
- **E3 — Privacy/security context:** [OAIC guide to securing personal information](https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/handling-personal-information/guide-to-securing-personal-information). Supports minimisation, protection and disposal/de-identification principles. Australian context is not a confirmed jurisdiction or legal applicability determination.
- **E4 — Retention context:** [OAIC APP 11 guidance](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-11-app-11-security-of-personal-information). Informs retention risks and disposal of unnecessary personal information; legal applicability unassessed.
- **E5 — Balance/fee/interest review:** [Moneysmart: Track your investments](https://moneysmart.gov.au/how-to-invest/track-your-investments). Includes savings-account tracking guidance informing proposed balance, fee and interest review.
- **E6 — Savings goals:** [Moneysmart: How to start saving](https://moneysmart.gov.au/saving/how-to-start-saving). Supports setting savings goals and tracking progress; proposed optional user-target workflow.
- **E7 — Credit-card review:** [Moneysmart: Pay off your credit card](https://moneysmart.gov.au/credit-cards/pay-off-your-credit-card). Supports reviewing statements and repayment dates; proposed reporting uses stated terms rather than inferring absent information.
- **E8 — Cash-flow projection:** [CFPB cash-flow budgeting tool](https://www.consumerfinance.gov/documents/10038/cfpb_creating-cash-flow-budget_tool_2021-08.pdf). Supports starting balances, timed income/outgoings and carrying balances forward; not validation of proposed scripts.
- **E9 — Timing shortfalls:** [CFPB emergency-fund guide](https://www.consumerfinance.gov/an-essential-guide-to-building-an-emergency-fund/). Informs income/payment timing and shortfall context.
- **E10 — Balance meanings:** [Numerica actual versus available balance](https://www.numericacu.com/articles/actual-available-balance). One institution's explanation of balances/pending transactions; definitions must be established for each supplied account, not generalised across banks.
- **E11 — Integrity example:** [PostgreSQL transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html). Illustrates atomic updates; not a selected database.
- **E12 — Retrieval example:** [OpenSearch vector-search basics](https://docs.opensearch.org/latest/vector-search/getting-started/vector-search-basics/). Describes similarity retrieval; optional role differs from authoritative exact financial calculations.
- **E13 — Additional cards:** [CommBank additional-cardholder guidance](https://www.commbank.com.au/support.credit-cards.add-additional-cardholder.html). Illustrates an additional card on an account; bank-specific example, not a universal statement-layout assumption.
- **E14 — Enrichment:** [Plaid enrichment documentation](https://plaid.com/docs/api/products/enrich/). Distinguishes merchant/category enrichment and confidence; no API integration or lookup accuracy claimed.
- **E15 — Minimisation:** [OAIC APP 3 guidance](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-3-app-3-collection-of-solicited-personal-information). Informs data minimisation; legal applicability unassessed and queries are not guaranteed anonymous.
- **E16 — SQLite fit:** [SQLite appropriate uses](https://www.sqlite.org/whentouse.html). Informs local application storage versus client/server concurrency tradeoffs; not a selected engine.
- **E17 — Python access:** [Python sqlite3 documentation](https://docs.python.org/3/library/sqlite3.html). SQLite can be accessed without a separate server process.
- **E18 — Numeric accuracy:** [SQLite floating-point documentation](https://www.sqlite.org/floatingpoint.html). Explains binary floating-point approximation.
- **E19 — Decimal arithmetic:** [Python decimal documentation](https://docs.python.org/3/library/decimal.html). Supports discussion of exact decimal arithmetic/accounting requirements; implementation representation unselected.

Research performed by Product Owner on 2026-10-24 using generic public queries. Limitations: public documentation only, no private data submitted, no bank samples supplied, no representative-layout testing, no measured extraction/detection accuracy, no legal assessment. User preferences beyond the recorded discovery answers remain unconfirmed.

DISC-BANK-002 expanded public-source research on the same date. No persistence/recovery trials or report-generation tests performed; evidence supports proposed user needs, not demonstrated functionality.

DISC-BANK-004 researched E8–E10 using generic public queries on 2026-10-24. No private data, forecast tests or accuracy evidence; jurisdiction-specific banking rules not assessed.

DISC-BANK-007 researched E11–E15 using generic public queries on 2026-10-24. No private transactions submitted; no tagging, storage, embeddings or consolidation trials performed. Sources inform distinctions and product needs, not a tested implementation or selected architecture.

DISC-BANK-008 researched E16–E19 on 2026-10-25 using generic public queries. No private transactions, database creation, schema selection, scripts or storage tests. Recommendation is to evaluate SQLite as a strong candidate, not a demonstrated or selected implementation.

## Discovery closure and later-stage details

Historical discovery record: the user selected local SQLite, retained source copies, all 14 items and generic initial bank support, then approved revision 8 under APR-BANK-008. Queue revision 14 supersedes the 14-item queue: twelve items are retired and BL-009 is Blocked pending implementation reconciliation. Requirements, design and implementation approvals remain separate.

Later-stage details: exact data contracts/schema and recovery/deletion behaviour; detailed-report format and representative generic-format examples; tagging taxonomy/review thresholds and account/card/transfer evidence rules. During use, users supply actual account safety buffers, savings targets and budgets. No named-bank compatibility or extraction accuracy claim exists before validation. Vectors are not part of the selected baseline.

Resolved: immediate analysis/gap labels; persistent account/range inventory; batch uploads; Banker own context/main-chat summaries; adjustable 30-day forecast; required user-set per-account buffers; summary+detailed report, no required workbook; separate tagging skill; consolidated accounts/cards/transfers; extras separately tracked. Do not re-ask these decisions.

## Revision and decision history

- 2026-11-17 — User approved BL-033 scope revision 2 as APR-GAUTH-BL-001. Coordinator added BL-033 at rank 33 in approved queue revision 16 and made it the active item at requirements. Ranks 1–32 remain unchanged. Requirements are not approved. No code changed.
- 2026-11-17 — User clarified that `google-auth-provider` owns one authorisation for all Google service skills; Gmail and Calendar do not keep separate authorisations. The provider uses the Gmail skill's keyring design. Coordinator recorded the scope and keyring decision in revision 83. Google documentation supports adding service scopes to one combined authorisation. The scope-request flow still needs user confirmation. No code changed.
- 2026-11-17 — User approved requesting only new service scopes when needed and adding them to the shared authorisation after consent. Coordinator saved requirements proposal GAUTH-001–GAUTH-009 in [BL-033 lifecycle](iterations/google-auth-provider-lifecycle.md). BL-033 now awaits requirements approval. Queue revision 16 and ranks remain unchanged. No code changed or tests run.
- 2026-11-17 — User approved requirements GAUTH-001–GAUTH-009 as APR-GAUTH-REQ-001. Coordinator set BL-033 In Progress at architecture. Inspection found skills install as separate folders with no native skill-to-skill call layer. The lifecycle record lists three ways to call provider functions; the user must choose before the architecture proposal is complete. No code changed.
- 2026-11-17 — User directed that Gmail skill instructions tell the model to use `google-auth-provider`, as service skills do with other skills. Coordinator saved architecture proposal revision 1 using those instructions for auth actions and a private provider command call for service credentials. BL-033 awaits architecture approval. No code changed.
- 2026-11-18 — User clarified that the provider can refresh and prepare tokens when the model invokes its functions, and service scripts can read the shared keyring. Coordinator updated architecture proposal revision 2 to use the provider for auth actions and the shared keyring for service access. The token does not pass through the model. BL-033 awaits architecture approval. No code changed.
- 2026-11-18 — User approved architecture revision 2 as APR-GAUTH-ARCH-001. Coordinator moved BL-033 to solution design. Queue revision 16 and ranks remain unchanged. No code changed.
- 2026-11-18 — During solution design, official Google Desktop OAuth documentation showed that incremental authorisation is not supported for installed apps. The user chose option A: keep Desktop OAuth and reauthorise for the full scope union when a service needs new scopes. Coordinator recorded scope revision 3 as APR-GAUTH-SCOPE-001 and saved requirements revision 2, which updates GAUTH-002 and GAUTH-009. Queue revision 17 records the approved scope. Requirements approval remains pending. No code changed.
- 2026-11-18 — User approved requirements revision 2 as APR-GAUTH-REQ-002. Coordinator saved architecture revision 3 for full reauthorisation with the scope union and kept the shared-keyring flow. BL-033 awaits architecture approval. Queue revision 17 and ranks remain unchanged. No code changed.
- 2026-11-18 — User approved architecture revision 3 as APR-GAUTH-ARCH-002. Coordinator saved solution design revision 1 with provider command contracts, full reauthorisation, shared-keyring storage, and Gmail's token-only reader. BL-033 awaits design approval. Queue revision 17 and ranks remain unchanged. No code changed or tests run.
- 2026-11-19 — User approved solution design revision 1 as APR-GAUTH-DES-001. Coordinator recorded the approval and prepared iteration plan revision 1. BL-033 awaits iteration plan approval. Queue revision 17 and ranks remain unchanged. No code changed or tests run.
- 2026-11-19 — User approved iteration plan revision 1 as APR-GAUTH-IT-001 and then approved the coding stage. Coordinator started coding BL-033. Queue revision 17 and ranks remain unchanged. Tests are outside the approved plan and will not run.
- 2026-11-19 — Coding completed under APR-GAUTH-CODE-001. Main-chat source, security, and simplification reviews found no blocking issue. `git diff --check` passed; source checks found no old Gmail auth instructions outside unchanged tests. Tests were not run under the approved plan. BL-033 awaits approval to update and run its stale auth tests.
- 2026-11-20 — User approved updating the Gmail auth tests and running them as APR-GAUTH-TEST-001. Coordinator updated Gmail reader, provider, API, and CLI tests. The focused run passed 84 tests. The full skill test collection remains limited by the pre-existing `test_checks.py`, which imports a missing `checks` module. BL-033 is Done; no next queue item was selected.
- 2026-11-20 — BL-033 passed its approved checks and reviews and is Done. Under `/next`, the coordinator selected BL-017, the highest-ranked unfinished item with completed dependencies in approved queue revision 17. BL-017 is In Progress at requirements. Its backlog scope is approved; its requirements are not. Queue ranks remain unchanged. No code changed.
- 2026-11-20 — User set BL-017 behavior: allow any file type with no added size limit; use a user-defined folder saved in a config file; ask before replacing a file; support attachments across several messages; and allow requested display, summary, or handoff to another skill. The user approved scope revision 2 as APR-GMAIL-ATTACH-SCOPE-001. Queue revision 17 and ranks remain unchanged. Requirements remain in progress; no code changed.
- 2026-11-20 — User confirmed that a request may save all attachments from selected messages and that an unsupported preview must return the saved path. Coordinator saved requirements revision 1, GATT-001–009, in the BL-017 lifecycle. BL-017 awaits requirements approval as APR-GMAIL-ATTACH-REQ-001. Queue revision 17 and ranks remain unchanged. No code changed.

- 2026-11-10 — Revision 15 adds BL-015 from the direct `/plan` request. Rank 15 is proposed after the existing items; approved queue revision 9, ranks 1–14 and active selection remain unchanged. `tools/database.py` is empty; `bank_history.py` performs direct SQLite operations. No code changed.
- 2026-11-10 — User approved BL-015 scope revision 1 and selected one Create function per table. Coordinator marked BL-015 Ready at requirements without changing rank or approved queue revision 9. Other CRUD function shapes and database linking rules remain open. No requirements, design or implementation approval is recorded.
- 2026-11-12 — User confirmed that linking a database checks for all five expected tables and asks whether to create the tables or use another database if they are missing. Requirements discovery found that no saved database path setting exists in the current script. Config storage and update behaviour remain open. No code changed.
- 2026-11-12 — User approved saving the selected history in a settings file. Coordinator selected single-item mode for the directly requested BL-015 work, without changing approved queue revision 9 or ranks 1–14. Requirements proposal saved at [database CRUD lifecycle](iterations/database-crud-lifecycle.md); it awaits approval. No code changed.
- 2026-11-13 — User selected setup option A (ask whether to create only missing tables or use another database), update/delete option A (a clear direct request is enough), and Python interface option A (plain functions called by the skill's Python runner). Requirements proposal updated; it still awaits approval. No code changed.
- 2026-11-13 — User approved requirements DBR-001–DBR-007 as APR-DB-REQ-001. BL-015 advances to architecture in single-item mode. Approved queue revision 9 and ranks 1–14 remain unchanged. No code changed.
- 2026-11-13 — User selected per-table functions for Read, Update, and Delete. Coordinator saved architecture ADR-DB-001–ADR-DB-005, recommending per-table public functions with shared private helpers. BL-015 awaits architecture approval; requirements remain approved and unchanged. No code changed.
- 2026-11-13 — User approved architecture ADR-DB-001–ADR-DB-005 as APR-DB-ARCH-001. BL-015 advances to solution design in single-item mode. The queue and ranks remain unchanged. No code changed.
- 2026-11-13 — User selected updating only the transaction row while retaining the original source record, and asked to add a “changed by user” comment. The current schema has no comment field and the approved architecture excludes schema changes. Design pauses for a scope decision. No approval or evidence is invalidated yet; no code changed.
- 2026-11-13 — User approved scope revision 2 as APR-DB-SCOPE-002: add `transactions.user_comment` and safely add this column to existing histories. Requirements revision 2 is proposed as DBR-008–DBR-009 and awaits approval. Requirements and architecture approvals for scope revision 1 remain historical; architecture revision 2 is needed after requirements approval. No code changed.
- 2026-11-13 — User approved DBR-008–DBR-009 as APR-DB-REQ-002. BL-015 advances to architecture revision 2. Architecture revision 1 remains historical for scope revision 1. No code changed.
- 2026-11-13 — Coordinator saved architecture revision 2 with a one-column additive update, transaction comment handling, and explicit insert columns for imports. ADR-DB-006–ADR-DB-009 await approval as APR-DB-ARCH-002. No code changed.
- 2026-11-13 — User approved architecture ADR-DB-006–ADR-DB-009 as APR-DB-ARCH-002. BL-015 advances to solution design. No code changed.
- 2026-11-13 — User chose Read option B, all matching rows. Coordinator saved solution design SD-DB-001–SD-DB-006, including table contracts, setup flow, comment handling, and existing-database update. Design awaits approval as APR-DB-DES-001. No code changed.
- 2026-11-13 — User requested cascading deletion of related rows and SQL queries for Read. These changes require scope revision 3. The affected rows and SQL function interface need clarification before requirements work. Requirements and architecture approvals for revision 2 remain historical; no code changed.
- 2026-11-13 — User clarified scope revision 3: delete dependent rows when a database link requires it, and keep the source record when deleting a transaction unless required. User chose one shared Read function with a table name and search clause. Coordinator saved DBR-010–DBR-011 as a requirements proposal. Awaiting approval; no code changed.
- 2026-11-13 — User approved requirements DBR-010–DBR-011 as APR-DB-REQ-003. BL-015 advances to architecture revision 3. Coordinator asks the user to choose between schema-level cascade rules and child-first delete operations before completing the architecture proposal. No code changed.
- 2026-11-13 — User chose child-first Python deletion in one transaction. The schema stays unchanged for this behavior. Search-clause format remains open before architecture analysis is complete. No code changed.
- 2026-11-13 — User chose a SQL-style search clause with separate values. Coordinator saved architecture revision 3, ADR-DB-010–ADR-DB-012, comparing delete and Read alternatives and defining a checked clause boundary. It awaits approval as APR-DB-ARCH-003. No code changed.
- 2026-11-13 — User approved architecture ADR-DB-010–ADR-DB-012 as APR-DB-ARCH-003. BL-015 advances to solution-design discovery. Coordinator asks for the supported search syntax before completing the design. No code changed.
- 2026-11-13 — User requested a free-text `WHERE` expression, `GROUP BY`, and selected columns for Read. User clarified that filters apply only to the selected table and that summaries are needed. Coordinator proposed DBR-012 with bound values and `COUNT`, `SUM`, `AVG`, `MIN`, and `MAX`. It awaits requirements approval. Delete requirements and ADR-DB-010 remain approved; Read decisions from revisions 3 are superseded. No code changed.
- 2026-11-13 — User clarified that the `WHERE` expression is optional. Coordinator updated DBR-012: an absent or empty expression uses all rows before grouping or summaries. Requirements approval remains pending. No code changed.
- 2026-11-13 — User approved DBR-012 as APR-DB-REQ-004. BL-015 advances to architecture revision 4 for the Read behavior. Need decide how to check free-text filtering and how callers express summary functions. No code changed.
- 2026-11-13 — User chose SQLite access controls for the free-text `WHERE` expression and summary expressions inside `selected_columns`. Coordinator saved architecture ADR-DB-013–ADR-DB-015, with read-only access, selected-table restrictions, grouped-result rules, and comparison of a custom parser. It awaits approval as APR-DB-ARCH-004. No code changed.
- 2026-11-13 — User approved architecture ADR-DB-013–ADR-DB-015 as APR-DB-ARCH-004. BL-015 advances to solution design revision 4. Coordinator read `bank_history.py`, the financial-history skill, and relevant ingestion test callers to reconcile the design. No code changed.
- 2026-11-13 — Coordinator saved solution design SD-DB-007–SD-DB-012 covering setup, config, per-table Create/Update/Delete, shared Read, cascades, import refactoring, and skill use. It awaits approval as APR-DB-DES-004. No code changed and no tests ran.
- 2026-11-14 — User requested separate Read functions for each table. Coordinator recorded scope revision 5 and proposed DBR-013. It keeps scope revision 4 Read behavior while removing the table-name input. Requirements await approval; no code changed.
- 2026-11-14 — User approved DBR-013 as APR-DB-REQ-005. BL-015 advances to architecture revision 5. Coordinator recommends fixed-table public wrappers over one shared private query helper. No code changed.
- 2026-11-14 — Coordinator saved architecture ADR-DB-016–ADR-DB-017, comparing per-table duplicated queries with fixed wrappers over one safe helper. The proposal awaits approval as APR-DB-ARCH-005. No code changed.
- 2026-11-14 — User approved architecture ADR-DB-016–ADR-DB-017 as APR-DB-ARCH-005. BL-015 advances to solution design revision 5. No code changed.
- 2026-11-14 — Coordinator saved solution design revision 5 with per-table Read functions over one private query helper. It carries forward the approved setup, CRUD, deletion, and import contracts and updates the skill mapping. The design awaits approval as APR-DB-DES-005. No code changed and no tests ran.
- 2026-11-14 — User approved solution design revision 5 as APR-DB-DES-005. Coordinator saved iteration plan DB-IT-001 for two coding steps in `bank_history.py` and `SKILL.md`. The plan awaits approval as APR-DB-IT-001. No code changed and no tests ran.
- 2026-11-14 — User approved iteration plan DB-IT-001 as APR-DB-IT-001. Coordinator prepared coding plan APR-DB-CODE-001 for the two approved source files. Coding awaits approval; no code changed and no tests ran.

Discovery choice round DISC-BANK-006 r1 (2026-10-24; historical options, superseded by user answers recorded below):

| Decision | A (recommended) | B | C |
|---|---|---|---|
| Persistence | Chosen folder with copies of statements, history and reports | Chosen folder with history/reports only; originals managed separately | Existing personal data store specified by user |
| Deliverables | Executive summary, detailed report and Excel workbook | Executive summary and detailed report | Executive summary and Excel workbook |
| Warning threshold | Below zero plus optional per-account buffer | Below zero only | Required user-set per-account buffer |
| First-version extras | Core analyses/forecast, fees, interest and recurring price changes | Core plus savings goals | Core plus savings goals and user-set spending budgets |

User answers: persistence unresolved (files/database/vectors to evaluate); deliverables B (summary+detailed report, workbook purpose questioned); warning C (required per-account user buffer); extras split into separate items. Earlier recommendations are not approvals. Distinguish insufficient evidence to forecast from no projected shortfall prominently. [Final discovery plan](iterations/banker-final-discovery-product-owner-plan.md); latest reconciliation in tagging discovery plan under BL-001.

- 2026-10-24 — Revision 1 draft: Coordinator created backlog from Product Owner DISC-BANK-001 r1 discovery. No existing backlog found; existing workflow iteration record preserved. IDs BL-001–BL-005 allocated once; earlier BL-style task IDs in that iteration record are assignment tasks, not feature IDs.
- 2026-10-24 — User confirmed text PDFs/CSV/XLSX first, scans later; personal bank/credit-card accounts; separate currencies. Incorporated before revision 1 approval proposal. No rank change.
- 2026-10-24 — Product Owner refinement DISC-BANK-001 r2 reconciled all five scopes with these answers; persisted in revision 1 draft before presentation.
- 2026-10-24 — Revision 2 draft: user expanded scope to durable history, monthly top-ups and refreshed personal reporting across savings, transaction and card accounts. Product Owner DISC-BANK-002 r1 refined BL-001–BL-005 to scope revision 2; Coordinator allocated BL-006 scope revision 1 at rank 6. Earlier ranks retained; exact unapproved revision 1 archived. No active work or approval invalidated because none existed.
- 2026-10-24 — Revision 3 working draft: user proposed Banker, separate Python-backed analysis/reporting and executive synthesis, then clarified arbitrary/changing statement frequency with date-range coverage as the criterion. Product Owner DISC-BANK-003 r1 refined boundaries and interval semantics. Coordinator retained existing IDs/ranks and allocated BL-007 at rank 7; BL-001 advanced to scope revision 3 and BL-006 to scope revision 2. Exact r2 draft archived. No code or skills implemented.
- 2026-10-24 — Revision 4 working draft: user requested projected balances/negative-balance alarm and confirmed immediate analysis with durable per-account/range inventory. Product Owner DISC-BANK-004 r1 researched/proposed forecast capability; Coordinator allocated BL-008 scope revision 1 at rank 8 and incorporated explicit immediate-analysis decision in BL-001 r4 and BL-007 r2. Original ranks retained; exact r3 snapshot preserved. No forecasts run or monitoring created.
- 2026-10-24 — Revision 5 working draft: user confirmed multi-file uploads, separate Banker working context with summary-only main-chat handoff, and adjustable 30-day forecast default. Product Owner DISC-BANK-005 r1 reconciled direct decisions; Coordinator saved BL-001 r5, BL-007 r3, BL-008 r2 and exact r4 snapshot. IDs/ranks unchanged; safety-buffer preference remains open. No implementation or runtime verification performed.
- 2026-10-24 — Revision 6 proposal: user clarified storage uncertainty, output B, warning C, separate extras, merchant tagging and consolidated multiple-account/card reporting. Product Owner DISC-BANK-007 r1 researched E11–E15 and proposed dependency-first ranks. Coordinator allocated BL-009–BL-014 once, advanced scopes per current table, narrowed older ownership to avoid duplicate tagging/consolidation/extra analyses, and preserved exact r5 snapshot. Rank changes explicitly proposed, not approved; no active work existed. No implementation performed.
- 2026-10-25 — Revision 7 working draft: user requested mandatory user classification after unsuccessful vendor lookup and brainstorming shared transaction/account/tagging records for scripts. Product Owner DISC-BANK-008 r1 researched E16–E19 and refined BL-001 r7/BL-009 r2; Coordinator preserved r6 snapshot and existing IDs/ranks. Supporting record responsibilities discussed, no schema or engine selected. No implementation performed.
- 2026-10-26 — Revision 8 final discovery proposal: user chose `1A, 2A, 3A, generic initially`: one local personal SQLite dataset, retained originals alongside database, all 14 separately prioritised items and generic initial bank support. Product Owner DISC-BANK-009 r1 reconciled direct decisions; Coordinator advanced only BL-001 to scope revision 8, retained other scopes/ranks/dependencies and archived exact r7. No new research/design/schema/implementation performed. No discovery blockers remain.
- 2026-10-26 — **APR-BANK-008:** user replied **“yes approved”** to the exact revision 8/all-14 approval request. Coordinator recorded approval, marked BL-001–BL-014 Ready without scope/rank/dependency changes, and closed discovery. Approval applies to each current item scope revision in the table and supersedes all earlier pending-approval wording. No active item or execution queue selected; no requirements/design/implementation approval or feature completion inferred.
- 2026-10-26 — User `/plan next`: Product Owner PLAN-BANK-001 r1 verified BL-001 scope8/rank1 eligible (Ready, no dependencies, no active item). Coordinator recorded queue mode/approved queue revision8, active BL-001 In Progress at requirements, and lifecycle links before requirements continuation. No scope/rank changes or downstream approval.
- 2026-10-26 — Product Owner PLAN-BANK-001 r1 returned requirements revision1 ING-001–ING-014, including explicit defaults; Coordinator persisted complete coverage and the ING-012 deletion-intent refinement. BL-001 Awaiting Approval at requirements; all other items remain Ready. No feature scope/rank changes, requirements approval, design or implementation.
- 2026-10-26 — User requested repeated-monthly and yearly-over-month import logic. Product Owner PLAN-BANK-001 r2 refined ING-010 only with separate file/transaction matching, provenance, multiplicity, ambiguity and interrupted retry, plus ten acceptance cases. Coordinator preserved requirements r1 and saved r2; BL-001 still Awaiting Approval at requirements, queue8 active. No backlog scope/rank changes or downstream approval.

- 2026-10-26 — User clarified statement coverage comes only from header periods or explicit user answer, never transaction dates/inactivity. Product Owner PLAN-BANK-001 r3 refined ING-007/008; Coordinator saved requirements r3 and preserved r2. BL-001 remains Awaiting Approval at requirements, queue8 active; no approved backlog scope/rank changes.

- 2026-10-26 — APR-ING-REQ-003: user approved requirements revision3. Coordinator recorded approval without changing criteria, set BL-001 In Progress/architecture and continued queue8 at the next applicable stage. Architecture/design/iteration/implementation remain unapproved.
- 2026-10-26 — Architect ARCH-BANK-001 r1 returned architecture revision1, six decisions/alternatives, Mermaid, dependency/security boundaries and complete ING coverage. Coordinator saved/reconciled proposal and XLSX fail-closed/dataflow clarifications; BL-001 Awaiting Approval at architecture, queue8 active. No scope/rank changes, solution design, code or runtime tests.
- 3 November 2026 — User requests header-date checks against prior coverage before repeat imports. Product Owner PLAN-BANK-001 r4 changes ING-007/009/010. Coordinator keeps approved requirements 3, saves proposed requirements 4 and returns BL-001 to requirements approval. Architecture 1 needs an update after approval. Backlog scope, ranks and queue 8 stay unchanged. No code changed.

- 3 November 2026 — APR-ING-REQ-004: the user approved requirements revision 4. The Coordinator recorded approval and set BL-001 In Progress at architecture. Queue 8, scopes and ranks stay unchanged. The Architect must update the plan before architecture approval. No code changed.
- 3 November 2026 — Architect ARCH-BANK-001 r2 returned architecture revision 2. Decisions D03–D05 and the diagram now use the approved date-range check. The Coordinator saved the proposal and kept the previous version. BL-001 awaits architecture approval. The other 13 items stay Ready. No code changed.

- 3 November 2026 — APR-ING-ARCH-002: the user approved architecture revision 2. The Coordinator recorded approval and set BL-001 In Progress at solution/UI design. The next work defines tables, script commands and failure handling. No new screen or code. Queue 8 stays active.

- 3 November 2026 — Solution designer DESIGN-BANK-001 r1 returned the detailed design. The Coordinator saved records, commands, exact amounts, range checks, recovery, deletion and review corrections. BL-001 awaits detailed design revision 1 approval. All other 13 items stay Ready. No code or tests.

3 November 2026 — simplified design checkpoint: [detailed design revision 2](iterations/bank-ingestion-solution.md) replaces the unapproved first proposal with eight tables, five main commands and two Python files. Requirements 4 and architecture 2 remain approved and unchanged. BL-001 awaits design approval. Queue revision 8, ranks, scopes and other item states remain unchanged. No implementation approval.

Design clarification checkpoint: [revision 3](iterations/bank-ingestion-solution.md) separates original statement records from accepted transaction values and defines Python function inputs/results plus four import examples. The user authorised clarification work, not design or development. BL-001 awaits design revision 3 approval; approved requirements, architecture, queue and other item states remain unchanged.

### 4 November 2026 — step 3 approval

The user asked to “continue with step 3 development”. This approves the saved step 3 scope under APR-ING-IT3-001. Step 3 covers corrections, recovery, export/restore/deletion, skill instructions and catalogue updates, with checks for ING-001–014. The existing `bank_history.py` includes unreviewed step 3 work; the current combined source must pass tests and independent reviews before BL-001 can advance. The step 2 frozen hash and its tests/reviews remain historical evidence only.

### 4 November 2026 — BL-001 complete

Step 3 implementation passed independent testing, code review and security review. TEST-BANK-003 r4 reports 122 tests and 69 subtests passed; compilation passed. REVIEW-BANK-003 r4 passed. SEC-BANK-003 r2.1 passed after the Coordinator corrected the earlier security record and reconciled the current records. Source/test inventory and limits are in the step 3 specialist plans. BL-001 is Done. The approved queue revision and all other item ranks/scopes remain unchanged. No next item is active.

### 4 November 2026 — queue resumed at BL-009

The user invoked `/next`. Product Owner PLAN-QUEUE-001 r1 selected BL-009 scope revision 2, rank 2. It is Ready under approved queue revision 8 and depends only on BL-001, which is Done. Coordinator resumed the existing queue request and set BL-009 In Progress at requirements. No scope or rank changed. `/next` does not approve requirements; design remains blocked until explicit requirements approval. See [queue resume record](iterations/bank-queue-resume-coordinator-plan.md) and [BL-009 lifecycle](iterations/bank-tagging-lifecycle.md).

### 5 November 2026 — BL-009 implementation complete

The user approved step 2 and local storage without encryption. The Developer completed the tagging functions, skill and catalog updates, including safe bounded paging and rule reads. Focused tests and all independent reviews passed. The full ingestion suite had 12 XLSX failures because `defusedxml==0.7.1` is missing; no package was installed. Ruff was unavailable. No real history was opened or changed, and no skill was installed. Coordinator marked BL-009 Done and left the next queue item unselected. See [step 2 completion](iterations/bank-tagging-iterations.md#step-2-completion--5-november-2026).

### 5 November 2026 — BL-001 format design revision 5 approved

The user approved design revision 5 as APR-ING-DES-006. Scope revision 9 replaces fixed format keys with string date patterns and amount separator/grouping values. The user selected whole-statement failure when any date or amount format fails. Source checks, exact money and the history schema remain unchanged. The Coordinator saved an implementation plan. BL-001 is Awaiting Approval at implementation planning; no code changed. Queue revision 9 keeps all ranks and other scopes unchanged. No next item is selected.

The Product Owner saved [requirements revision 1](iterations/bank-tagging-requirements.md), with TAG-001–TAG-010 and proposed defaults. Coordinator set BL-009 to Awaiting Approval at requirements. No design or implementation approval is inferred. The user must approve or revise the exact requirements proposal before the next stage.

The user replied “approved” to BL-009 requirements revision 1. Coordinator recorded APR-ING-REQ-005 without changing the text and advanced BL-009 to architecture. Architecture, design and implementation remain separate approval stages.

The user replied “approved” to BL-009 architecture revision 1, option A. Coordinator recorded APR-ING-ARCH-003 without changing it and advanced BL-009 to solution design. Implementation remains unapproved.

Solution Designer DESIGN-BANK-009 r1 first proposed two tagging tables. After the user asked why a separate tag table was needed, DESIGN-BANK-009 r2 moved current tags to transaction rows and kept one table for reusable rules. The user then asked to remove tag change history and approved that design update. DESIGN-BANK-009 r3 removes tag change history. The format 2 update still changes the completed BL-001 design. Coordinator saved [solution design revision 4](iterations/bank-tagging-solution.md). The user approved solution design revision 3 as APR-ING-DES-004. The Coordinator then found that approved requirements revision 1 says to keep tag changes. Revision 2 removes that conflict while preserving revision 1. The user approved revision 2 as APR-ING-REQ-006. Coordinator saved implementation steps revision 1. The user then directed that the history update use one database transaction and no separate copy. Coordinator saved solution design revision 4 and [implementation steps revision 2](iterations/bank-tagging-iterations.md). The user approved design revision 4 as APR-ING-DES-005 and step 1 as APR-TAG-IT1-001. The Developer completed the approved step across six files. The independent Tester passed 97 focused tests and 70 subtests and compile checks. The wider ingestion suite had 12 failures because `defusedxml` is absent; no dependency was installed. Code and security reviews passed for the current files. No real history was opened or changed. The user accepted local storage without encryption for the initial version as APR-TAG-STORE-001. Step 2 is approved as APR-TAG-IT2-001 and is in progress. It does not permit installation or use on a saved history.

- 2026-11-15 — User approved coding as APR-DB-CODE-001. Coordinator implemented CRUD, setup/config, safe per-table Read functions, and import refactoring in the two approved files. `git diff --check` passed. No tests were added or run; checks await separate approval.

- 2026-11-15 — User approved the testing stage. Temporary SQLite checks passed for setup choices, legacy schema migration, CRUD, Read safety and summaries, linked deletes, and imports. `pytest -q tests/bank_statement_ingestion/test_statement_upload.py` passed 12 tests and 12 subtests. `git diff --check` passed. No real financial data or test-file changes. Code review awaits approval.
- 2026-11-15 — User approved the code-review stage. Review of `bank_history.py` and `SKILL.md` found a concurrency defect: Create and Update validate links before they start a write transaction. Concurrent calls can pass the same validation and save conflicting links. Python 3.14 documentation confirms that, with the default legacy transaction mode, SQLite does not open a transaction for SELECT; it opens one before DML. The recommended fix is to start `BEGIN IMMEDIATE` before validation in the public Create and Update paths. Review did not edit source. Await user approval for this remediation. Existing checks remain evidence for the reviewed version only.
- 2026-11-15 — User approved the remediation and required checks. A temporary-data reproduction confirmed the defect: two concurrent Create calls both saved a transaction for one source row. `bank_history.py` now starts `BEGIN IMMEDIATE` before validation in Create and Update. A concurrent Create/Update check passed and confirmed that the account and linked transaction remain consistent. `pytest -q tests/bank_statement_ingestion/test_statement_upload.py` passed 12 tests and 12 subtests; `python3 -m compileall -q skills/banking-financial-history/scripts/bank_history.py` and `git diff --check` passed. Ruff was unavailable. Follow-up code, security, and simplification reviews found no remaining issue in the fix. No tests or real financial data changed. BL-015 is Done.
- 2026-11-15 — User approved switching to queue mode and starting BL-010. BL-010 is the highest-ranked Ready item with completed dependencies (rank 3; BL-001 is Done). Coordinator set BL-010 scope revision 1 In Progress at requirements. Approved queue revision 9, ranks, dependencies and scope remain unchanged. Discovery scope remains approved under APR-BANK-008; requirements are not approved. See [BL-010 lifecycle](iterations/bl-010-account-consolidation-lifecycle.md).
- 2026-11-15 — **APR-BANK-REVIEW-001:** User approved a critical backlog review after testing the financial-history skill against saved SQLite data. Queue revision 10 retired nine separate analysis features and kept on-demand analysis in the skill workflow. BL-006 became skill-only, without custom analysis code or saved report history. BL-007 remains for runtime isolation and handoff. BL-009 is Blocked because this checkout lacks the implementation named in its lifecycle record and its current tagging skill says tagging is not ready. Prior ranks stay unchanged. The [archive](iterations/retired-backlog-items-revision-10.md) and [BL-010 lifecycle](iterations/bl-010-account-consolidation-lifecycle.md) record the review. No skill or Python source changed.
- 2026-11-15 — User said BL-010 had no separate value. The user approved retiring it and removing it as a BL-006 dependency. Queue revision 11 retained prior ranks and kept existing account and transfer guidance in the financial-history skill. See [BL-010 lifecycle](iterations/bl-010-account-consolidation-lifecycle.md). No skill or Python source changed.
- 2026-11-15 — User approved retiring BL-006 as a separate item and keeping the current financial-history skill. Queue revision 12 retains prior ranks. See [BL-006 lifecycle](iterations/bl-006-analysis-lifecycle.md). No skill or Python source changed.
- 2026-11-15 — User approved removing BL-006 as a dependency of BL-007 so BL-007 could use the existing financial-history skill. Queue revision 13 retained prior ranks. See [BL-007 lifecycle](iterations/bl-007-banker-lifecycle.md). No skill or Python source changed.
- 2026-11-15 — The user suggested adding any needed Banker guidance to the existing financial-history skill instead of building a separate agent. Coordinator prepared requirements proposal BKR-REQ-001, scope revision 5: rename BL-007 to Financial-history gap review and next-step guidance, report exact gaps within requested periods, and give evidence-based next checks. The user later said BL-007 had no separate value and approved retiring it and closing BKR-REQ-001. Queue revision 14 retains prior ranks. The current financial-history skill remains unchanged. No skill or Python source changed.
- 2026-11-15 — User approved BL-009 implementation and the design update that removes the database version number. Added tagging fields, `tagging_rules`, approved tag read/save functions, setup checks, user-approved missing-schema updates, and rule-aware account deletion to the current `financial-history` files. Added generated-data tests and updated the tagging skill, catalog, lifecycle and solution records. Focused tests passed (24 tests and 12 subtests); compile and diff checks passed. Main-chat code, security and simplification reviews passed; they were not independent. No real history was opened or changed, and the skill was not installed.
- 2026-11-15 — Follow-up check added `tag_reason` for TAG-005, database link and integrity checks for linked-schema updates, and a rule that web pages are evidence, not instructions. Final checks passed: 25 tests, 12 subtests, compile and diff checks. Main-chat code, security and simplification reviews passed again; they were not independent. BL-009 is Done. No real history was opened or changed, and the skill was not installed.
- 2026-11-15 — Direct `/plan` request to continue the email skill did not match an existing backlog item. Added BL-016 as Proposed outside approved queue revision 14. The current Gmail capabilities were recorded; the next capability remains to be defined. No Gmail code changed.

- 2026-11-21 — BL-034 implementation and reviews are complete. `uv run --no-project --with filelock==4.2.12 --with pytest==9.0.2 pytest -q skills/skill-settings-provider/tests/test_settings_provider.py` passed: 17 tests. Coverage includes first-use creation, save/read, exact and empty values, key separation and validation, invalid-file preservation, storage errors, concurrent writes, private file permissions on this OS, and CLI output. BL-034 is Done. No skill was installed into a user harness.

- 2026-11-21 — BL-034 is Done after 17 settings tests passed. `/next` selected BL-017, rank 18, because its dependency is complete. The coordinator replaced architecture revision 4 with revision 5 to make Gmail use `skill-settings-provider` for `global.output_directory`. Revision 5 compares provider calls, Gmail-owned settings code, and imports of provider code. It awaits approval as APR-GMAIL-ATTACH-ARCH-001. No Gmail code changed.

- 2026-11-23 — User approved BL-017 architecture revision 5 as APR-GMAIL-ATTACH-ARCH-001. Solution design started. The coordinator found one open behavior for attachments without a Gmail filename and asked the user to choose between a generated name and a name prompt. No code changed.

- 2026-11-23 — User approved BL-017 architecture revision 5 as APR-GMAIL-ATTACH-ARCH-001. During solution design, the user chose a generated filename for an attachment with no Gmail filename: `attachment-<safe-message-id>-<attachment-number>`, with no extension. Design revision 1 is saved at [BL-017 design](iterations/gmail-attachments-design.md) and awaits approval as APR-GMAIL-ATTACH-DES-001. No Gmail code changed. Google API details were checked against the current official reference for [message parts](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages#MessagePart), [attachment data](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments), and [attachment retrieval](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages.attachments/get).

- 2026-11-23 — User approved BL-017 solution design revision 1 as APR-GMAIL-ATTACH-DES-001. The coordinator saved implementation plan revision 1 at [BL-017 plan](iterations/gmail-attachments-plan.md). It awaits approval as APR-GMAIL-ATTACH-PLAN-001. No Gmail code changed.

- 2026-11-23 — User approved BL-017 implementation plan revision 1 as APR-GMAIL-ATTACH-PLAN-001 and approved coding as APR-GMAIL-ATTACH-CODE-001. Coding started within the approved file list.

- 2026-11-23 — Focused Gmail, auth, and setup tests passed (86 tests). Main-chat review found one low-severity case: a folder at the attachment target path is reported as a file conflict, then fails if replacement is approved. No file is overwritten. The user said to ignore this remote case. No code fix was made. Other reviews found no blocker.

- 2026-11-23 — User accepted the low-severity folder-name case without a code change. BL-017 implementation, focused tests, reviews, and records are complete. The final test run passed 86 tests. BL-017 is Done. No next queue item was selected. The `banking-financial-history` handoff and viewer behavior remain unverified because the skill and harness are not present in this checkout.

- 2026-11-24 — Queue work moved to BL-018 after BL-017 completion. The user chose labels, search-based message selection, archive, flag, and actions on one or more messages. The user clarified that search selection returns IDs for read and actions, then confirmed that all functions should use the same selection behavior. The user removed snooze from scope. Requirements revision 1 is saved and awaits approval; no code changed.

- 2026-11-24 — User approved BL-018 requirements revision 1 as APR-GMAIL-ORG-REQ-001. User chose to stop query-based actions at 500 matches and ask for a narrower search. Requirements revision 2 adds this rule and was approved as APR-GMAIL-ORG-REQ-002. Architecture revision 1 is saved and awaits approval; no code changed.

- 2026-11-24 — User asked to use supported Gmail batch methods to reduce requests and use one collective summary and confirmation for a group change. Requirements revision 3 adds these decisions and awaits approval as APR-GMAIL-ORG-REQ-003. The prior architecture draft is held for update after requirements approval. No code changed.

- 2026-11-24 — User approved BL-018 requirements revision 3 as APR-GMAIL-ORG-REQ-003. Architecture revision 2 uses Gmail's batch modification method for writes and HTTP batch requests for grouped reads. It awaits approval; no code changed.

- 2026-11-24 — User approved BL-018 architecture revision 2 as APR-GMAIL-ORG-ARCH-001. Solution design revision 1 is saved and awaits approval; no code changed.

- 2026-11-24 — User requested a single `search(query)` function that returns message IDs, with other message functions accepting only ID arrays. Bulk actions must use Google bulk methods when available. Requirements revision 4 records this contract and awaits approval as APR-GMAIL-ORG-REQ-004. Architecture revision 2 and design revision 1 are held. No code changed.

- 2026-11-24 — User approved BL-018 requirements revision 4 as APR-GMAIL-ORG-REQ-004. Architecture revision 3 is saved with the ID-array contract and awaits approval as APR-GMAIL-ORG-ARCH-002. No code changed.

- 2026-11-24 — User approved BL-018 architecture revision 3 as APR-GMAIL-ORG-ARCH-002. Solution design revision 2 is saved with the search-only query contract and awaits approval as APR-GMAIL-ORG-DES-002. No code changed.

- 2026-11-24 — User approved BL-018 solution design revision 2 as APR-GMAIL-ORG-DES-002. Iteration plan revision 1 is saved and awaits approval as APR-GMAIL-ORG-PLAN-001. No code changed.

- 2026-11-24 — User approved BL-018 iteration plan revision 1 as APR-GMAIL-ORG-PLAN-001. The exact coding proposal is awaiting separate approval as APR-GMAIL-ORG-CODE-001. No code changed.
