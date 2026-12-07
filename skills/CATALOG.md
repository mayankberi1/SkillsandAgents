# Skill catalogue

Load skills by name when a command or task needs them. The command files name the required skills. The [software-development-coordinator agent](../agents/software-development-coordinator.md) defines shared stage, approval, record and reporting rules. Skills provide task methods; they do not grant tool access.
The coordinator assigns implementation and verification work to the [engineering subagents](../docs/PLATFORMS.md#engineering-subagents).

| Skill | Purpose | Main output | Related skills |
|---|---|---|---|
| [software-development-requirements](software-development-requirements/SKILL.md) | Clarify requirements, scope and acceptance criteria before design. | Requirements proposal, criteria, open questions and approval target | software-development-planning |
| [software-development-planning](software-development-planning/SKILL.md) | Plan small iterations from approved requirements and designs. | Reviewable iteration records and scoped approval proposal | software-development-requirements |
| [software-development-debugging](software-development-debugging/SKILL.md) | Diagnose defects and reconcile interrupted workflows safely. | Diagnosis, remediation evidence or recovery proposal | — |
| [software-development-dependencies](software-development-dependencies/SKILL.md) | Compare dependency and internal implementation options before changes. | Evidence-backed recommendation and approval target | software-development-release |
| [software-development-documentation](software-development-documentation/SKILL.md) | Reconcile concise product, design and iteration records with actual work. | Updated documentation, diagrams and discrepancies | — |
| [software-development-release](software-development-release/SKILL.md) | Assess release readiness, versions and changelog without source-control operations. | Readiness report, version and changelog proposal | software-development-debugging |
| [banking-financial-history](banking-financial-history/SKILL.md) | Import statements, answer questions from saved financial history, and tag saved transactions. | Reconcile imports; query financial data; add vendor names, categories and user tags with reusable rules. | Python, document tools and local settings pointing to the history folder |
| [gmail](gmail/SKILL.md) | Search and read messages; change labels, archive, and star selected message groups with confirmation; list and save attachments; create plain-text drafts and send one confirmed message at a time. | Message ID arrays, message details, labels, saved attachment paths, and draft or send status. | google-auth-provider, skill-settings-provider, Gmail API, and OS keyring |
| [gmail-mailbox-manager](gmail-mailbox-manager/SKILL.md) | Organise and maintain a mailbox with the user's labels: review message content, apply reading and retention labels, add topic labels to records, and prepare safe cleanup actions. | Per-message label decisions and a confirmation-gated cleanup proposal. | gmail, google-auth-provider |
| [google-auth-provider](google-auth-provider/SKILL.md) | Manage one shared Google sign-in for approved Google service skills. | Authorize, check status, refresh, prepare token access, and remove local credentials. | Google Desktop OAuth and the OS keyring |
| [google-tasks](google-tasks/SKILL.md) | Find Google task lists and read tasks from selected lists. | Task lists, task details, and per-list read errors. | google-auth-provider, Google Tasks API, and the OS keyring |
| [calendar](calendar/SKILL.md) | Read Google Calendar events and busy times for a date range. | Events, busy times, and per-calendar read errors. | google-auth-provider, Google Calendar API, and the OS keyring |
| [skill-settings-provider](skill-settings-provider/SKILL.md) | Save and retrieve non-secret settings for skills. | Shared settings such as `global.output_directory` in one user JSON file. | `uv` and `filelock`; client skills must name this provider |
