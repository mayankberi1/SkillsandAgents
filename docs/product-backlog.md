# Product backlog

**Revision 190 · 2026-12-06.** Build a digital assistant from individual skills. Memory gives it a shared record of the user’s activity and its own actions. The final epic connects skills.

**Current work:** BL-027 is first by user request. Requirements revision 1 is approved. [Architecture revision 1](#bl-027-architecture-revision-1) awaits approval. The approved queue is revision 20. The table groups work by epic. **Queue rank** records the approved rank. An em dash means the record has no rank or dependency in that column.

## Epics and features

| Epic | Feature | Description | Status | Stage | Scope rev. | Queue rank | Depends on |
|---|---|---|---|---|---:|---:|---|
| EP-06 Tasks | BL-027 Read Google Tasks | Find task lists and read their tasks. | Ready | [Architecture approval pending](#bl-027-architecture-revision-1) | 1 | 31 | — |
| EP-06 Tasks | BL-028 Create and update Google Tasks | Save a task or change its title, notes, due date, or position. | Ready | Requirements | 1 | 32 | BL-027 |
| EP-06 Tasks | BL-041 Capture tasks from several sources | Accept tasks from the user or find actions and dates in source material, starting with Gmail. Keep source references and decide when inferred tasks need review. | Proposed | Discovery | 3 | — | BL-028 for saving |
| EP-06 Tasks | BL-029 Complete and remove Google Tasks | Mark a task complete or remove a selected task. | Ready | Requirements | 1 | 33 | BL-027 |
| EP-05 Memory | BL-039 Store memory as nodes and connections | Represent source records, events, people, projects, preferences, and facts as nodes with connections. Save, find, correct, and forget items. Preserve source and time information. | Proposed | Discovery | 3 | — | — |
| EP-05 Memory | BL-048 Capture connected sources in full | Record past and new emails, chats, bills, financial records, tasks, documents, and changes from connected sources. Link facts to source records and show coverage and gaps. | Proposed | Discovery | 2 | — | — |
| EP-05 Memory | BL-049 Use relevant memory for requests and actions | Find context by meaning, source, date, and connection. Give relevant records to the assistant and other skills and respect the source’s access. | Proposed | Discovery | 2 | — | BL-039 |
| EP-05 Memory | BL-050 Track changes and relationships | Link records that update, support, or contradict each other. Keep current and past states and show the evidence for changes and inferences. | Proposed | Discovery | 2 | — | BL-039 |
| EP-05 Memory | BL-051 Record assistant actions | Record successful, failed, and skipped actions. Link actions to their requests, affected records, and results. | Proposed | Discovery | 1 | — | BL-039 |
| EP-04 Calendar | BL-020 Read Calendar | Find events and availability in a date range, including recurring occurrences. The access proposal still needs a decision. | Blocked (parked) | [Architecture](iterations/calendar-events-read-lifecycle.md) | 1 | 24 | — |
| EP-04 Calendar | BL-021 Create and change events | Add or edit events. Guest notifications, reminders, and recurrence details remain open. | Ready | Requirements | 1 | 25 | — |
| EP-04 Calendar | BL-022 Cancel events and manage invitations | Cancel selected events or respond to invitations as requested. | Ready | Requirements | 1 | 26 | — |
| EP-07 Scheduling | BL-042 Decide how scheduled work runs | Compare reminders, recurring actions, and actions that start after an event. Decide where runs happen, what access they need, and how to pause or retry them. | Proposed | Discovery | 3 | — | — |
| EP-08 Drive | BL-023 Find Drive files | Search Drive and inspect matching files. | Ready | Requirements | 1 | 27 | — |
| EP-08 Drive | BL-024 Download and export Drive files | Retrieve files in a suitable format for another skill. | Ready | Requirements | 1 | 28 | BL-023 |
| EP-08 Drive | BL-025 Add Drive files | Upload a supplied file to Drive. | Ready | Requirements | 1 | 29 | BL-023 |
| EP-08 Drive | BL-026 Organize and share Drive files | Organize files and change access when the user requests it. | Ready | Requirements | 1 | 30 | BL-023 |
| EP-09 Contacts | BL-030 Read Contacts | Find contacts and read their details. | Ready | Requirements | 1 | 34 | — |
| EP-09 Contacts | BL-031 Add and update Contacts | Add a contact or update the selected record. | Ready | Requirements | 1 | 35 | BL-030 |
| EP-09 Contacts | BL-032 Remove Contacts | Remove a selected contact. | Ready | Requirements | 1 | 36 | BL-030 |
| EP-03 Gmail | BL-037 Manage automatic Gmail label rules | Manage rules that apply labels to matching email. | Ready | Requirements | 1 | 23 | — |
| EP-03 Gmail | BL-038 Classify Gmail messages for review | Suggest the user’s reading, message type, and retention labels for selected messages. Confirm the group before applying labels. | Ready | Requirements | 1 | — | BL-018 |
| EP-03 Gmail | BL-016 Name the existing skill Gmail | Rename the Gmail skill and preserve access to the saved Google sign-in. | Done | [Complete](iterations/gmail-skill-rename-lifecycle.md) | 3 | 16 | — |
| EP-03 Gmail | BL-017 Retrieve Gmail attachments | List and save selected message attachments. | Done | [Complete](iterations/gmail-attachments-lifecycle.md) | 2 | 18 | BL-034 |
| EP-03 Gmail | BL-018 Organize Gmail messages | Search and read selected messages, then apply labels, archive, or star with confirmation. | Done | [Complete](iterations/gmail-organize-lifecycle.md) | 1 | 19 | — |
| EP-03 Gmail | BL-019 Write Gmail messages | Draft and send plain-text Gmail messages with confirmation. | Done | [Complete](iterations/gmail-compose-lifecycle.md) | 1 | 20 | — |
| EP-03 Gmail | BL-036 Manage custom Gmail labels | List, create, update, or delete custom labels within the approved confirmation flow. | Done | [Complete](iterations/gmail-labels-lifecycle.md) | 1 | 22 | — |
| EP-02 Banking | BL-001 Import statements and track coverage | Import statements, check saved transactions against the source, and track accounts, cards, and date coverage. | Done | Complete | 9 | 1 | — |
| EP-02 Banking | BL-009 Tag transactions and identify merchants | Apply vendor names, categories, and user tags with reusable rules. | Done | [Complete](iterations/bank-tagging-lifecycle.md) | 2 | 2 | BL-001 |
| EP-02 Banking | BL-015 Expose financial database operations | Let the assistant read and manage financial records through the approved database functions. | Done | Complete | 5 | 15 | BL-001 |
| Shared skills | BL-033 Provide shared Google sign-in | Manage one Google authorization for supported skills through the operating system keyring. | Done | [Complete](iterations/google-auth-provider-lifecycle.md) | 3 | 37 | — |
| Shared skills | BL-034 Provide shared settings | Save and retrieve non-secret settings for skills. | Done | [Complete](iterations/skill-settings-provider-lifecycle.md) | 1 | 17 | — |
| Shared skills | BL-035 Correct the README skill list | Align the README skill list with the repository. | Done | Complete | 1 | 21 | — |
| EP-01 Connect skills | BL-044 Call skills together | Let skills pass results to each other. Run dependent calls in order and independent calls at the same time. Show results and retry without repeating completed changes. | Proposed | Discovery | 2 | — | — |
| EP-01 Connect skills | BL-040 Send Gmail statements to Banking | Find statement attachments from an approved source, pass saved files to the existing importer, and report imports, duplicates, and files that need review. | Proposed | Discovery | 3 | — | BL-017, BL-001 |

The proposed delivery order is **Tasks → Memory → Calendar → Scheduling → Drive → Contacts → Connect skills**. Gmail maintenance, completed Banking work, and shared skills appear before the final epic for reference. See [epic outcomes and completion checks](product-backlog-history.md#proposed-epic-order) for the full descriptions.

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

**Approval pending:** BL-027 architecture revision 1. After approval, prepare the solution design.

## History and shaping notes

- **Memory:** Record available items and changes from connected sources. Keep the source records and link them to facts and assistant actions. Shape source order, access, retention, and how to test coverage and recall. [Memory research and prior decisions](product-backlog-history.md#research-to-use-during-shaping).
- **Scheduling:** Discuss which jobs should run, where they run, and their access before selecting a runner. [Scheduling research and prior decisions](product-backlog-history.md#research-to-use-during-shaping).
- **Earlier proposals:** BL-043 and BL-045 remain examples for shaping. BL-046 and BL-047 remain in draft history. [Prior drafts and approvals](product-backlog-history.md), [retired items](iterations/retired-backlog-items-revision-10.md).
