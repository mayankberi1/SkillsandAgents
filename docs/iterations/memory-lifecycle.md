# Memory lifecycle — EP-05 and BL-039

Date: 2026-12-09
Backlog: revision 245; approved queue revision 26
Active item: BL-039, approved scope 10
Target branch: local `main`
Execution mode: Queue; BL-039 is active at rank 1
Status: BL-039 review corrections authorised and implemented in a separate feature checkout; local verification passed at e42919d; live acceptance remains unverified; iteration plan revision 3 stays superseded

## Approval and current scope

The user approved EP-05 revision 6 and these existing items in order: BL-039 scope 6, BL-049 scope 2, BL-051 scope 1, BL-050 scope 2, and BL-048 scope 3. The first build uses Deep Agents and OpenCode on one computer. It examines all connected chats and saves selected facts and source links until the user deletes them. It does not save full messages, full tool results, passwords, tokens, or payment numbers. The user chose each app's own model to select candidate facts. The user asked for the architecture. No implementation or live access is approved by this record.

## Requirements revision 1

The main chat checked these requirements against the approved BL-039 scope and the user's stated choices. The review surrogate accepted them as direct consequences of that scope; this is a main-chat check, not an independent review.

| ID | Required result | Check |
|---|---|---|
| MEM-01 | Examine every chat event that each connected app exposes, including delegated work. Report event types and gaps per app. | Run a chat in each app and one delegated Deep Agents task; compare events received with events the app exposes. |
| MEM-02 | Use the app's own model to suggest facts. Save only selected facts and source links. Keep full event content only during the current operation. | Check saved records after a message, tool result, and a message with a sample secret. |
| MEM-03 | Find a saved fact from either app, with its source and date. Correct and delete it from either app. | Save in Deep Agents; find, correct, and delete in OpenCode; check both apps after each step. |
| MEM-04 | Keep one result when an app sends the same event twice. A deleted fact must not return from replay of its old event. | Repeat the same event before and after deletion. |
| MEM-05 | Keep the source link with a saved fact. If the source cannot be opened, mark the link unavailable without claiming that the original source is verified. | Close a source app and find its saved fact; check the link state separately. |
| MEM-06 | Keep the first build on one computer. Save facts until the user deletes them. Do not remove content from the original app when the user deletes a Memory fact. | Restart both apps and check the saved fact; delete it and check the original app separately. |

Later BL-049 owns automatic use of relevant facts in requests. BL-051 owns full action history. BL-050 owns broad change and conflict history. BL-048 owns past records and other connected sources. The BL-039 trial can check one failed action without claiming full action capture.

## Earlier SQLite architecture proposal (superseded)

**Decision update — 2026-12-10:** The user chose a separate Memory skill, harness instructions that call it for every user message, Python scripts that manage storage, and a local database. The user accepted the recommendation to use SQLite with readable export and backup. This selects the shared local database and script owner in option A. The harness-specific call method and embedding model remain open.

**Architecture decision — 2026-12-10:** At the user's request, the architecture review compared Neo4j and Memgraph and selected Neo4j Community Edition. This supersedes the SQLite choice above. Use one local Neo4j DBMS. Let the Memory Python client connect over Bolt bound to the local computer. See [Memory architecture](memory-architecture.md). This choice does not approve implementation or live event access.

**Backlog approval APR-MEM-BL-002 — 2026-12-10:** The user approved BL-039 scope 7, BL-049 scope 3, the delivery slices, and the proposed defaults. EP-05 moved to scope revision 7 and queue revision 23. The approved order did not change. See [the Memory build backlog](memory-build-backlog.md).

**Requirements decisions — 2026-12-10:** The user chose automatic superseding: when a saved `updates` link points from a new node to an earlier node, mark the earlier node superseded and keep it for history. The user also set the capture input to `message_text`; the model that runs the Memory skill evaluates it for facts and links, then passes structured proposals to the shared Python client. Requirements revision 3 for BL-039 is saved in [memory-requirements.md](memory-requirements.md) and awaits user approval. Approval would start solution design only.

**Requirements checkpoint — 2026-12-10:** The main chat read the workflow and requirements skills, checked MEM-07–MEM-17 against approved BL-039 scope 7 and the user's message-text instruction, and found no added feature. The draft includes scope, exclusions, decisions, open design choices, and observable checks. `git diff --check` passed after this update. No tests ran; this stage has no code. Files changed for this stage: `docs/iterations/memory-requirements.md`, `docs/iterations/memory-lifecycle.md`, and `docs/product-backlog.md`. BL-039 awaits requirements approval. Next step: user reviews and approves revision 3 or requests changes. Approval allows solution design only.

**Requirements approval — 2026-12-10:** The user replied “Approved. /next” after the capture sequence proposal. The main chat treated this as approval of BL-039 requirements revision 3 and began solution design. This does not approve coding or live app access.

**Superseded checkpoint — 2026-12-10:** The design paused on the embedding privacy choice. The user later approved a configurable endpoint and model, so this checkpoint no longer describes the current stage.

**Requirements revision 4 proposal — 2026-12-11:** The user approved a two-laptop setup and asked to configure the embedding service address and model. This changes the approved BL-039 scope 7, so the main chat recorded candidate scope 8. The main chat checked the current provider APIs: Ollama supports an OpenAI-compatible `/v1/embeddings` endpoint, and OpenAI uses the same route shape. Revision 4 proposes a configurable base address and model, an optional keyring credential, network limits for a private endpoint, and a safe full-vector rebuild before switching search. The main chat reviewed MEM-18 and MEM-19 against candidate scope 8 and the user's request. `git diff --check` passed after the update. No tests ran; this stage has no code. Files changed: `docs/iterations/memory-requirements.md`, `docs/iterations/memory-lifecycle.md`, and `docs/product-backlog.md`. Next step: user approves candidate scope 8 and requirements revision 4 or requests changes. Approval permits solution design only.

**Approval APR-MEM-BL-003 — 2026-12-11:** The user approved BL-039 scope 8 and requirements revision 4. Queue revision 24 records BL-039 scope 8 and keeps the existing ranks and order. This permits solution design only.

**Superseded checkpoint — 2026-12-11:** The design paused on the first model choice. The current design leaves this choice to setup and includes local and hosted options.

**Requirements and solution design update — 2026-12-11:** The user had already approved the node-save, related-node search, then link-save sequence. Requirements revision 5 records its two transactions in MEM-14 and MEM-17. It also requires a rebuild when the endpoint or text template changes. The architecture record now reflects the approved two-laptop embedding setup; Neo4j stays on the main computer. The old combined design draft now points to the current requirements and design. The main chat wrote [solution design revision 1](memory-solution-design.md). It leaves the endpoint and model configurable and recommends Qwen3-Embedding-0.6B on the second laptop. `git diff --check` passed. No tests ran; this stage changed documents only. Files changed: `docs/iterations/memory-solution-design.md`, `docs/iterations/memory-requirements.md`, `docs/iterations/memory-architecture.md`, `docs/iterations/memory-skill-functional-design.md`, `docs/iterations/memory-lifecycle.md`, `docs/iterations/memory-build-backlog.md`, and `docs/product-backlog.md`. Revision 1 awaited review.

**Solution design revision 2 — 2026-12-11:** The user said revision 1 was too wordy. The main chat shortened it from 229 to 136 lines, removed repeated explanations and the exhaustive requirement table, and kept the choices, flow, interfaces, data, safety rules, open checks, and approval limit. `git diff --check` passed. No tests ran; this stage changed documents only. The design awaits user review. Approval permits iteration planning only.

**Solution design revision 3 — 2026-12-11:** The user asked how the model creates values for Python and whether Memory needs one skill or two. The design now defines one skill. Its instructions tell the harness model how to extract fact fields and call `save_nodes`; the same model reviews related-node results and calls `save_links`. Python validates and stores the structured values. The design includes the input shape and an example. No behavior or approved scope changed. `git diff --check` passed. No tests ran; this stage changed documents only. The design awaits user review. Approval permits iteration planning only.

**Solution design revision 4 — 2026-12-11:** The user asked for the database fields and Python function parameters. The design now lists stored fields for each node and link, marks which values the model supplies and which Python creates, and defines inputs and results for capture, related search, link save, embedding setup, and maintenance calls. `git diff --check` passed. No tests ran; this stage changed documents only. The design awaits user review. Approval permits iteration planning only.

**Solution design revision 5 — 2026-12-11:** The user named the fields they expect to see and asked about `IngestEvent` and function behavior. The design now uses those visible fields, stores relation targets and types as graph links, and calls the replay record `CaptureEvent`. It explains that this internal record stops duplicate events and deleted facts from returning. The design now lists each function's inputs and action. `git diff --check` passed. No tests ran; this stage changed documents only. The design awaits user review. Approval permits iteration planning only.

**Approval APR-MEM-BL-004 — 2026-12-11:** The user approved adding `SUPPORTS`, `CONTRADICTS`, and `RELATED_TO` links. BL-039 moved to scope 9 and requirements revision 6. Queue revision 25 keeps the approved ranks and order. Broad conflict analysis stays in BL-050. This approval permits solution design only.

**Requirements revision 6 — 2026-12-11:** The requirements now allow six link types. `SUPPORTS`, `CONTRADICTS`, and `RELATED_TO` keep both nodes active; only `UPDATES` supersedes the earlier node. Search can follow links in either direction. The main chat checked the revised MEM-10 and MEM-14 against the user's approval and BL-050 boundary. `git diff --check` passed. No tests ran; this stage changed documents only.

**Solution design approval APR-MEM-BL-005 — 2026-12-11:** The user approved solution design revision 6 and requested the next stage. This permits iteration planning only.

**Approval APR-MEM-BL-006 — 2026-12-11:** The user approved BL-039 scope 10 and requirements revision 7. Queue revision 26 keeps the approved feature order. The approved change lets Memory install and set up Neo4j and its required Python packages after the user approves each exact setup plan. This permits solution design only. No installation or system change ran.

**Solution design revision 7 — 2026-12-11:** The design includes the approved setup flow. `plan_setup` makes no changes and returns an exact plan. The skill shows the plan and waits for the user's approval. `apply_setup` checks the plan digest before it installs packages or changes the database service. Normal capture never installs or starts Neo4j. The main chat checked the design against requirements revision 7; this is not an independent review. `git diff --check` passed. No tests ran; this stage changed documents only. The design awaited review until approval APR-MEM-SD-007. No iteration plan or implementation was approved at that time.

**Solution design approval APR-MEM-SD-007 — 2026-12-11:** The user approved solution design revision 7. This permits iteration planning only. It does not approve implementation, installation, or live app access.

**Iteration plan approval APR-MEM-PLAN-001 — 2026-12-11:** The user approved iteration plan revision 2. This permits coding-plan preparation only. It does not approve code changes, tests, installation, or live app access.

**User clarification — 2026-12-11:** The user said the build is an independent skill with accompanying Python scripts. The harness calls the skill through its instructions. The skill does not need app plug-ins or LangChain code. The prior plan's OpenCode plug-in and LangChain adapter were unnecessary. This invalidates iteration plan revision 2 and coding plan revision 1. No new dependency was approved or installed.

**Requirements revision 8 — 2026-12-11:** The user clarified that the build is an independent Memory skill and Python scripts. The harness calls the skill for each user message. The updated requirements keep the approved graph, embedding, and confirmed setup scope. They remove the need for app plug-ins and framework adapters.

**Solution design revision 8 — 2026-12-11:** The design now uses a small harness instruction file to call the independent skill for each user message. It removes the app plug-ins and framework adapters. It adds no app dependency. This is a design proposal based on the user's clarification. It awaits review. No code, install, or live app access took place.

**User clarification — 2026-12-11:** When a harness receives a prompt, it must search Memory first and add related nodes to the model context. After the model uses that context, the harness must save supported new or changed facts before it returns the reply. This uses approved BL-049 scope 3 for search, graph expansion, and context compaction. Keep the approved queue order: BL-039 delivers fact capture and storage first; BL-049 then adds search before each reply. Both items are needed for the complete prompt flow.

**Solution design revision 9 — 2026-12-11:** The design now shows the full turn flow, adds the `search_context` contract, and tells harness instructions to search before the model answers and save facts and links before the final reply. It keeps the independent skill and Python scripts; it adds no app plug-in or LangChain code. The main chat checked it against BL-039 requirements revision 8 and approved BL-049 scope 3; this is not an independent review. `git diff --check` passed after the documentation update. No tests ran, no code changed, and no setup ran. Solution design revision 9 awaits review. Approval permits iteration planning only.

**User clarification — 2026-12-11:** Use the related nodes from the first prompt search when the model proposes links for new facts. Do not run a second related-node search during the same turn.

**Solution design revision 10 — 2026-12-11:** The design removes the second related-node search. `search_context` returns related node records as well as compact context. The model uses those returned node IDs for link proposals after it saves new facts. The Python contract no longer includes `find_related`. This keeps the first search as the only related-node search in the prompt flow. The main chat checked the change against approved BL-049 scope 3; no scope or feature order changed. `git diff --check` passed after the documentation update. No tests ran, no code changed, and no setup ran. Solution design revision 10 awaits review. Approval permits iteration planning only.

**User direction — 2026-12-11:** Save new facts and their links at the same time through one `save_nodes` call.

**Requirements revision 9 — 2026-12-11:** Requirements now say the first prompt search supplies link targets and one `save_nodes` call saves facts, vectors, sources, event marker, links, and any superseding state in one database transaction. A failed transaction leaves none of these writes. This replaces the earlier two-transaction capture flow.

**Solution design revision 11 — 2026-12-11:** The model now proposes facts and links together. `save_nodes` validates the relation targets, creates vectors, then commits nodes and links with sources, event marker, and update state in one database transaction. The design removes `save_links`. The main chat checked it against candidate requirements revision 9 and approved BL-049 scope 3; this is not an independent review. `git diff --check` passed after the documentation update. No tests ran, no code changed, and no setup ran. The requirements and design awaited review.

**Requirements approval — 2026-12-11:** The user approved requirements revision 9. It replaces the earlier two-transaction save sequence with one `save_nodes` call and one transaction for each capture.

**Solution design approval APR-MEM-SD-008 — 2026-12-11:** The user approved solution design revision 11. The next stage is iteration planning. No code, tests, install, or live app access is approved. Iteration planning has not started.

## Iteration plan revision 1 — superseded draft

**Feature:** BL-039 approved scope 10.  
**Requirements:** revision 7 approved.  
**Design:** revision 7 was not yet approved when this draft was written.  
**Baseline:** local `main`, commit `14bfbd0`.  
**Current stage:** This plan is superseded by revision 2 below.

### Plan

| Step | Goal and requirements | Files | Work and acceptance |
|---|---|---|---|
| 0. Confirm setup plan | Approved MEM-20. Detect supported OS, current Neo4j state, version, install source, permissions, data paths, service actions, loopback settings, keyring, schema, and pinned Python packages. | Add dependency-free `scripts/neo4j_setup.py`; update `scripts/memory.py`, `SKILL.md`, `references/setup.md`, and setup checks. | `plan_setup` shows all changes and makes none. After a direct user confirmation for that exact plan, `apply_setup` checks its digest, installs and configures the listed parts, then checks them. A canceled, changed, existing-database, or unsupported plan makes no unapproved changes. Normal capture never installs or starts Neo4j. |
| 1. Core memory | MEM-08–MEM-19. Save and find facts, create all six link types, manage sources and event markers, configure embeddings, and rebuild vectors safely. | Add `scripts/memory_store.py`, `embedding_client.py`; add tests under `tests/`; update `skills/CATALOG.md` and `README.md`. | Implement the approved JSON contracts. Keep graph rules in `memory_store.py`, endpoint rules in `embedding_client.py`, and model instructions in one skill. Check validation, duplicate events, transaction failures, link states, provider failures, and model rebuilds with generated data. No third-party package installs occur outside the confirmed plan. |
| 2. Deep Agents adapter | MEM-07, MEM-08, MEM-11, MEM-17. | Add `scripts/deepagents_adapter.py`; add adapter tests under `tests/`. | Map supported events to `message_text` and source IDs. Report event gaps. Check main and delegated event mapping with generated events; do not save full event text. |
| 3. OpenCode adapter | MEM-07, MEM-08, MEM-11, MEM-17. | Add `assets/opencode-plugin/index.js` and any required local manifest; add adapter checks under `tests/`. | Map supported events and call the same Memory command. Report event gaps. Check generated event mapping; do not use live chats. |
| 4. Cross-harness review | MEM-03, MEM-05, MEM-13, MEM-16. | Update `references/setup.md`, `README.md`, and `skills/CATALOG.md` only if the adapters change their setup or limits. | Check that one harness can find, correct, and delete facts saved by the other. Check sources, export, replay, and backup guidance. Leave installers unchanged. |

### Dependencies and decisions

- The repository has no `skills/memory/` directory. `tools/memory.py` and `tools/mcp_server.py` are empty. Build the approved self-contained skill; do not add graph rules to those empty tools.
- Each Python script will declare Python and pinned packages in its PEP 723 block. `neo4j_setup.py` uses only the standard library so it can show the install plan first. The confirmed apply plan includes the Neo4j Python driver, OS keyring, and other required packages. Use the standard library for embedding HTTP. Do not install packages at import time.
- The embedding model stays configurable. The first model does not block the code plan.
- Approved setup allows Neo4j installation and start only after the user approves the exact plan. The setup code must not act during ordinary capture. This draft's old approval gate is superseded by iteration plan revision 2.
- Check app event interfaces against selected versions before each adapter. Live access is outside this plan.
- Preserve existing untracked Memory documents. Do not edit installer scripts.

### Checks and review

For each coding step, use generated data and the approved acceptance criteria. Add or run checks only when the user authorizes testing. After coding, review every changed file for correctness, security, and unnecessary complexity. Run `git diff --check`. Use no real message text, API keys, or live app data. If Neo4j is unavailable, report the unverified integration checks.

**Main-chat review surrogate:** The draft follows approved requirements but predates solution design revision 7. It is paused until the design is approved and the plan is revised. The setup plan and separate user confirmation keep system changes visible and under user control. The plan keeps BL-049 search-before-reply and compaction outside BL-039.

**Status:** This draft predates approved solution design revision 7 and does not govern the work. See iteration plan revision 2 below.

## Superseded early design notes

The notes below record an earlier SQLite proposal. They do not describe the approved Neo4j architecture. Use [memory-architecture.md](memory-architecture.md) and [solution design revision 7](memory-solution-design.md).

| Option | Production parts now | Effect on later approved items | Limit |
|---|---|---|---|
| A. One local command and one database (recommended) | One Python Memory command owns validation, saving, search, correction, and deletion. A Deep Agents adapter and an OpenCode plugin call it with JSON over standard input and output. Both use one local SQLite file. | BL-049 can call the same search command before a response. BL-051, BL-050, and BL-048 can add record types through the same owner. | Each app needs its adapter installed. The command starts for each completed event group. |
| B. One local service | One Python process owns the same rules and database. Both app adapters send requests to it over a local connection. | Later items use the service API. | Adds service start, stop, access control, and recovery work now. |

Option A has fewer new parts for the approved one-computer trial. The existing `tools/memory.py` and `tools/mcp_server.py` files are empty, so neither provides code to reuse. The existing user-profile skill stores profile details in Markdown; Memory can link to a profile fact but should not silently write a second profile copy. The repository installs self-contained skill directories, so the proposed files belong in one `skills/memory/` directory. No installer edit is proposed.

```mermaid
flowchart LR
    DA[Deep Agents events] --> DP[Deep Agents adapter]
    OC[OpenCode events] --> OP[OpenCode plugin]
    DP <-->|Suggest facts| HM[Deep Agents model]
    OP <-->|Suggest facts| OM[OpenCode model]
    DP --> MC
    OP --> MC
    MC --> DB[(Local Memory database)]
    DP <-->|Find, correct, delete| MC
    OP <-->|Find, correct, delete| MC
```

### Parts and data flow for option A

1. Each adapter reads the events its app exposes. It groups events by app, chat, event ID, and delegated task when present. It reports event types it cannot read. It sends event content to its app's model for fact selection and discards that content after the operation.
2. Both adapters load one shared fact-selection rule from the installed Memory skill. Their app models return candidate facts with source IDs. The Memory command treats these candidates as untrusted data. It checks the schema, source IDs, allowed fields, and secret rules before saving.
3. The command owns one local SQLite database. It stores fact IDs, fact text, source IDs and links, dates, connections, access state, and event IDs needed to reject repeats. It does not store full events. It uses short transactions and SQLite's write-ahead log so the two apps can read while one writes. One writer at a time may wait briefly or return a clear busy result.
4. Search returns saved facts to the same local user and labels a source link unavailable when the source cannot be opened. Correction replaces the current fact while preserving its source link. Deletion removes the fact and its links from active use and keeps only the minimum non-content marker needed to stop old events from recreating it. The exact marker is a solution-design task.
5. A direct user command can list, correct, and delete Memory facts. Each app can call the same commands. The adapter must ask for user confirmation before it deletes or changes a fact on the user's behalf.

### Ownership, access, and failure rules

- The Memory command owns saved-data rules. The adapters own only app event mapping and calls to their own app models. Do not copy data rules into both adapters.
- Use the current operating-system user account and a user-only data directory. Bind Bolt to the local computer only; do not allow connections from other computers or sync data in the first build. Do not put source content or credentials in command arguments or logs.
- Treat model output, chat text, and source links as untrusted. A model must not decide source access, retention, deletion permission, or whether a value is a secret.
- If a source link cannot be opened, show an unavailable state for the link. A failed write must not claim that a fact was saved. A repeated event must not create another fact. BL-049 will decide access checks for automatic use in answers.
- The adapters must state which event types they saw and which they could not see. “All connected chats” means all chats exposed by the connected app and its granted access; the design cannot infer hidden events.

### Expected files and later change points

| File or part | Purpose |
|---|---|
| `skills/memory/SKILL.md` and `references/setup.md` | User controls, app setup, data rules, and event coverage. |
| `skills/memory/scripts/memory.py` | One command for ingest, find, correct, delete, and status. Python scripts will use the required PEP 723 package block. |
| `skills/memory/scripts/memory_store.py` | One owner for local records, link state, repeated events, and deletion. |
| `skills/memory/scripts/deepagents_adapter.py` | Read main and delegated agent events and call the Memory command. |
| `skills/memory/assets/opencode-plugin/` | Subscribe to OpenCode events, use its model, and call the Memory command. The user must install or enable this app plugin; the skill installer alone does not enable it. |
| `skills/memory/tests/`, `README.md`, `skills/CATALOG.md` | Check the shared rules and document the installed skill. |

BL-049 would add automatic search before a response. BL-051 would add action records. BL-050 would add broader relation and change rules. BL-048 would add selected source imports. All would call the same Memory command and saved-data owner. A network service, cloud sync, full source copies, a new Gmail skill, and changes to existing installers are outside BL-039.

### Evidence and limits

- [Deep Agents documents streams for main and delegated agents](https://docs.langchain.com/oss/python/deepagents/event-streaming). [OpenCode documents server-plugin event subscriptions](https://opencode.ai/docs/build/plugins/server/#events). Actual event fields and model-call support still need a live check in the selected app versions.
- [Neo4j documents vector indexes in Community Edition](https://neo4j.com/docs/cypher-manual/current/indexes/search-indexes/vector-indexes/) and a [Python driver that connects to a running database](https://neo4j.com/docs/python-manual/current/install/).
- No app adapter, model call, database, or two-app flow was built or tested in this stage. Neo4j version, local startup, credentials, exact data path, embedding model, and harness call methods belong in solution design.

## End of superseded draft

The plan below is the current plan.

## Iteration plan revision 2 — superseded

**Feature:** BL-039, approved scope 10.  
**Requirements:** revision 7, approved.  
**Design:** revision 7, approved as APR-MEM-SD-007.  
**Backlog:** revision 236; queue revision 26.  
**Baseline:** local `main`, commit `14bfbd0`.  
**Current stage:** iteration planning.  
**Status:** Proposed. No code, test, installation, or live app access is approved.

### Host and limits

The first setup target is the current Ubuntu 26.04 x86_64 computer. Neo4j lists Ubuntu 26.04 as supported and documents a Debian package for Ubuntu. Before implementation, check the current Neo4j Community release, package source, Java version, and required system packages. The setup plan must show exact versions and all system changes before it asks for approval. Support other operating systems in a later approved scope.

The current Git workspace has tracked and untracked Memory documents. Keep them. Start code only in a separate feature worktree from commit `14bfbd0` after the user asks to implement. Do not copy those unrelated documents into the code change. The repository has no `skills/memory/` directory; existing `tools/memory.py` and `tools/mcp_server.py` are empty and remain unchanged.

### Delivery steps

| Step | Goal and requirements | Files | Work and acceptance |
|---|---|---|---|
| 1. Setup plan and apply | MEM-20; approved setup flow. | Add `skills/memory/scripts/neo4j_setup.py`; add `skills/memory/scripts/memory.py`; add `skills/memory/SKILL.md` and `skills/memory/references/setup.md`. | `plan_setup` checks Ubuntu, permissions, current Neo4j state, paths, package sources and versions, Java, `uv`, keyring, service, network, schema, and required Python packages. It makes no changes. The skill shows the exact plan and waits for direct approval. `apply_setup` checks the plan digest before it installs or changes anything. It stops if the host, plan, or system state changed. Normal capture never installs or starts Neo4j. The plan must list how the database secret enters the keyring without putting it in command arguments, chat, or logs. |
| 2. Store and manage facts | MEM-08–MEM-17; MEM-14 and MEM-15. | Add `skills/memory/scripts/memory_store.py` and `skills/memory/scripts/embedding_client.py`; update `memory.py`, `SKILL.md`, and `references/setup.md`. | Implement node, source, event, link, and embedding-generation records. Save facts and vectors in one transaction. Search related earlier nodes after save, then save links in a second transaction. Keep `UPDATES` and superseding state in one transaction. Add find, correct, delete, export, status, embedding configuration, and safe re-embedding operations. Keep full messages and secrets out of durable storage. |
| 3. Connect Deep Agents | MEM-07, MEM-08, MEM-11, MEM-17. | Add `skills/memory/scripts/deepagents_adapter.py`; update `SKILL.md` and `references/setup.md`. | Map only event fields the supported Deep Agents version exposes. Include delegated events where available. Pass `message_text` and source references to the Memory skill. Report event types and gaps. Do not store full event text. |
| 4. Connect OpenCode | MEM-07, MEM-08, MEM-11, MEM-17. | Add `skills/memory/assets/opencode-plugin/` files; update `SKILL.md` and `references/setup.md`. | Use the supported OpenCode event hook. Map exposed event and source fields to the same Memory skill and Python client. Report event types and gaps. Do not store full event text. |
| 5. Publish skill instructions | MEM-03, MEM-05, MEM-13, MEM-16. | Update `skills/CATALOG.md`, `README.md`, and the setup reference. | Document installation, the one-skill flow, supported host, setup confirmation, embedding configuration, event coverage, source state, export, backup, and known limits. Do not change installer scripts. |

### Shared rules and dependencies

- Keep graph and storage rules in `memory_store.py`, embedding calls in `embedding_client.py`, and fact selection and link instructions in one `SKILL.md`. Both adapters call the same Python client.
- Every Python script uses a PEP 723 block. The setup planner uses only the standard library. Pin `neo4j`, `keyring`, and other required packages in the script metadata. Use `uv run --offline` when packages are cached. Install `uv` only if the approved setup plan lists it.
- Keep Neo4j on loopback. Do not run a broad system upgrade. Install only the packages named in the approved plan. Never import a Python module that installs packages or changes the system.
- Before each adapter, check official documentation for the selected Deep Agents and OpenCode versions. Do not use live user chats or credentials.
- The first embedding model remains configurable. BL-049 owns per-message search, graph depth, and context compaction; keep these out of this feature.

### Reviews and checks

After coding, review the changed files for correctness, security, and unnecessary complexity. Check `git diff --check`. Do not add or run tests unless the user asks for testing or verification. If tests are not requested, report the acceptance criteria that remain unverified. Do not install Neo4j during implementation. The runtime setup action still needs the user's approval of its exact plan.

### Risks

- The first setup supports Ubuntu 26.04 x86_64 only. On another host, the planner makes no changes and reports that setup is unsupported.
- Package installation needs network access and user system permission. A denied permission or changed plan stops setup without continuing other changes.
- Deep Agents and OpenCode can expose different event fields. The adapters must report gaps and must not claim full capture of events they do not expose.
- The current workspace has unrelated uncommitted Memory documents. A separate worktree keeps them outside the implementation.

### Decision and next action

The review surrogate accepts this plan within approved BL-039 scope 10. Ubuntu is the current development host, Neo4j lists Ubuntu 26.04 as supported, and the first trial targets one computer. Linux-only setup keeps the first install path narrow and keeps unsupported hosts safe. No new dependency, architecture choice, or feature is added.

**Approval needed:** Approve iteration plan revision 2 or request changes. This approval permits preparation of the coding plan. It does not authorize code edits, tests, database installation, or live app access. Keep BL-049 at requirements until BL-039 is complete.

**Sources:** [Neo4j supported systems](https://neo4j.com/docs/operations-manual/current/installation/requirements/), [Neo4j Debian and Ubuntu install](https://neo4j.com/docs/operations-manual/current/installation/linux/debian/).

## Coding plan revision 1 — superseded

**Feature:** BL-039, approved scope 10.  
**Requirements:** revision 7, approved.  
**Design:** revision 7, approved as APR-MEM-SD-007.  
**Iteration plan:** revision 2, approved as APR-MEM-PLAN-001.  
**Baseline:** local `main`, commit `14bfbd0`.  
**Status:** Superseded after the user clarified that the build uses an independent skill. No code changes, installs, tests, or live app access are approved.

### Proposed files

| File | Change |
|---|---|
| `skills/memory/SKILL.md` | Add the one-skill workflow for fact selection, node save, related-node search, link proposals, setup approval, and user commands. |
| `skills/memory/scripts/neo4j_setup.py` | Add `plan_setup()` and `apply_setup(plan_id, approved_plan_digest)`. Use only the standard library. |
| `skills/memory/scripts/memory.py` | Add the Python command and tool functions with PEP 723 package declarations. |
| `skills/memory/scripts/memory_store.py` | Add Neo4j node, source, event, link, index, transaction, correction, deletion, search, and export rules. |
| `skills/memory/scripts/embedding_client.py` | Add configurable HTTP embedding requests, endpoint checks, vector checks, and keyring access. Use the standard library for HTTP. |
| `skills/memory/scripts/deepagents_adapter.py` | Add LangChain tool wrappers that call the shared Memory commands. The Deep Agents app must add these tools when it creates its agent; this repository has no Deep Agents application to edit. |
| `skills/memory/assets/opencode-plugin/index.ts` | Add a V2 OpenCode plugin. Register the Memory skill and tools. Attach the skill to each user prompt. Call the shared Python command without a shell. |
| `skills/memory/assets/opencode-plugin/package.json` | Declare the OpenCode SDK dependency at the version matched to the installed OpenCode app. |
| `skills/memory/assets/opencode-plugin/package-lock.json` | Lock the SDK's full package tree for repeatable setup. |
| `skills/memory/references/setup.md` | Document Ubuntu setup, exact-plan confirmation, embedding setup, harness connection, backup, and limits. |
| `README.md`, `skills/CATALOG.md` | Add the new Memory skill and its setup needs. Do not change installer scripts. |

### Function ownership

| File | Functions |
|---|---|
| `neo4j_setup.py` | `plan_setup()` and `apply_setup(plan_id, approved_plan_digest)`. |
| `memory_store.py` | Own `save_nodes`, `find_related`, `save_links`, `find`, `correct`, `delete`, and `export`. Keep node writes, source links, event markers, and vector metadata atomic. |
| `embedding_client.py` | Own embedding requests, endpoint checks, vector checks, and `configure_embedding`, `set_embedding_key`, and `reembed` support. |
| `memory.py` | Expose the shared commands, including `status` and `set_source_status`, to the CLI and adapters. |
| `deepagents_adapter.py` | Wrap the shared commands as LangChain tools. It owns no graph or embedding rules. |
| OpenCode `index.ts` | Register matching tool schemas and the skill. Add a prompt hook that selects Memory for each user prompt. It calls the same Python command as Deep Agents. |

### Required packages

- `neo4j` and `keyring` support the approved database and credential design. The confirmed setup plan will list their exact Python versions and sources.
- `langchain-core` supports LangChain tool wrappers for Deep Agents. The plan will pin a version compatible with the Deep Agents runtime.
- `@opencode/plugin` provides the official V2 plugin types and runtime helpers. This host runs OpenCode 2.5.0. The matching `@opencode/plugin@2.5.0` package is MIT licensed and has seven direct package dependencies. The approved setup plan will show the full locked package tree before install.
- The OpenCode plugin can use the current server API to register a skill, register tools, and add the skill to each user prompt. The Deep Agents stream exposes coordinator and delegated messages. Check whether Node and npm exist; list their exact install steps if the setup plan must add them. See [OpenCode server plugin API](https://opencode.ai/docs/build/plugins/server/), [OpenCode plugin setup](https://opencode.ai/docs/plugins/), and [Deep Agents event streaming](https://docs.langchain.com/oss/python/deepagents/event-streaming).

### Coding order

1. Build the standard-library setup planner and the shared command entry point. The planner makes no changes until the user approves its exact plan.
2. Add Neo4j storage and the embedding client. Keep graph writes and `UPDATES` status changes atomic as defined in solution design revision 7.
3. Add the single Memory skill and LangChain tool wrappers. Keep fact extraction in the harness model and storage validation in Python.
4. Add the OpenCode plugin. It attaches the Memory skill to each user prompt and exposes the shared Python commands. It uses argument arrays and standard input; it does not invoke a shell with message text.
5. Add setup and install notes to the catalog and README. Keep unrelated Memory design documents outside the code commit.

### Checks, safety, and limits

- The current workspace has a modified product backlog and untracked Memory documents. Preserve them. After a separate implementation request, use a new feature worktree from `14bfbd0` and include only approved code files in the change.
- The setup planner reports the exact Neo4j release, system packages, Python packages, SDK packages, service changes, paths, keyring actions, and OpenCode plugin changes. `apply_setup` checks the plan digest before it acts. It does not install or upgrade unrelated system packages.
- The OpenCode plugin uses the current V2 API. The Deep Agents adapter requires a one-time tool hookup in the user's Deep Agents application. Do not access or change that application in this work.
- Never log user text, facts, vectors, or passwords. Never put a password in command arguments. A canceled, changed, unsupported, or failed setup plan makes no further changes.
- Do not add or run tests unless the user asks for testing or verification. Check `git diff --check` and review the changed files. Report acceptance criteria that remain unverified.

### Dependency decision

The review surrogate recommends the two named integration packages because the approved feature needs native Deep Agents tools and an OpenCode plugin that adds tools and prompt instructions. The existing standard library cannot provide either framework interface. Keep these dependencies out until the user approves them. Their exact versions and full package list appear in the separate runtime setup plan before any install.

**Status:** This coding plan is withdrawn. It proposed app-specific code and dependencies that the user did not request. Do not use it. Requirements revision 9 and design revision 11 were later approved, then replaced by the current OS-independent proposals in requirements revision 10 and design revision 12. Review the current revisions before preparing another plan.

## Iteration plan revision 3 — superseded

**Status:** The user rejected the Ubuntu-only setup limit and required an OS-independent skill. This plan was not approved. Do not use it. Requirements revision 10 and solution design revision 12 replace its platform limit.

**Feature:** BL-039, approved scope 10.  
**Requirements:** revision 9, approved.  
**Design:** revision 11, approved as APR-MEM-SD-008.  
**Backlog:** product revision 243; approved queue revision 26.  
**Execution mode:** Queue. BL-039 remains rank 1; BL-049 follows it.  
**Baseline:** local `main`, commit `14bfbd0`.  
**Prior status:** Proposed. It never permitted code changes, tests, installation, or live app access.

### Current state

- The repo has no `skills/memory/` folder. `tools/memory.py` is empty and belongs to the repo's LangChain tool collection; leave it unchanged.
- The installer copies each skill folder and its contents. No installer changes are needed.
- The workspace has a modified product backlog and untracked Memory records. Preserve them. Do not include them in a code worktree.
- The current host is Ubuntu 26.04 x86_64. `uv` and Docker are present. Neo4j is not installed. Use the official Ubuntu/Debian package route for the first setup. At runtime, the setup plan must show the exact available Community release and all changes before the user approves it. Neo4j documents its Debian package for Ubuntu and lists current releases in its [operations manual](https://neo4j.com/docs/operations-manual/current/installation/linux/debian/).

### Proposed delivery slices

| Slice | Goal and requirements | Files | Work and acceptance |
|---|---|---|---|
| 039-A · Setup and commands | MEM-20, MEM-07 | Add `skills/memory/scripts/neo4j_setup.py`, `skills/memory/scripts/memory.py`, `skills/memory/SKILL.md`, and `skills/memory/references/setup.md`. | `plan_setup` checks the Ubuntu host, existing Neo4j state, source, exact package version, permissions, service, paths, keyring, schema, and Python packages. It makes no changes. `apply_setup` rechecks the approved plan digest, then performs only its listed actions. Normal memory use never installs or starts Neo4j. Use argument arrays; do not pass user or model text to a shell. The model can call only the published commands. |
| 039-B · Embedding and graph storage | MEM-08–MEM-12, MEM-14, MEM-15, MEM-17–MEM-19 | Add `skills/memory/scripts/embedding_client.py` and `skills/memory/scripts/memory_store.py`; update `memory.py`. | Use the configurable OpenAI-compatible embedding endpoint and OS keyring. Validate vectors, endpoint, and proposals. `save_nodes(facts, relations, source, event_id)` creates vectors before the database transaction, then saves nodes, vectors, sources, event marker, relations, and `UPDATES` state changes in one transaction. It does not search. It accepts relation targets from its caller; it may receive an empty relation list until BL-049 supplies prompt search results. A failed transaction leaves no partial graph writes. Reuse this save path for `correct`. Add find, delete, export, status, embedding configuration, and safe re-embedding commands. |
| 039-C · Skill and harness use | MEM-07, MEM-08, MEM-11, MEM-13 | Add `skills/memory/references/harness-instructions.md`; update `skills/memory/SKILL.md`. | Tell each harness to pass the message and source reference to the independent skill. The model selects facts and, when it has valid node IDs, proposes relations in the same call. Do not add an app adapter, plug-in, or LangChain code. State that BL-049 adds search-before-answer and context enrichment later. |
| 039-D · Publish and setup guide | MEM-15, MEM-16, MEM-18, MEM-20 | Update `README.md` and `skills/CATALOG.md`; update `skills/memory/references/setup.md`. | Explain skill installation, confirmed Neo4j setup, embedding settings, key storage, backups, source limits, and failure behavior. Keep installer scripts unchanged. |

### Shared rules and checks

- Use the Neo4j driver and keyring only. Use the Python standard library for HTTP. Each script declares its Python version and pinned packages in a PEP 723 block. Add `#!/usr/bin/env -S uv run --script` when direct execution is useful. Use `uv run --offline` when packages are cached and `uv run` when they need download. Do not use bare `python`, install packages at import time, or keep a separate requirements file.
- Limit embedding URLs to loopback or private addresses over HTTP; require HTTPS for public addresses. Check redirects and resolved addresses as required by the approved design. Do not print API keys, facts, vectors, or full messages in logs.
- Use the existing installer behavior to copy the complete skill folder. Do not add changes to `tools/memory.py`, installer scripts, app plug-ins, or framework adapters.
- Keep the code, skill instructions, and setup commands within the files listed above. Do not include BL-049 search or context compaction in BL-039.
- Check each acceptance point against the approved design. Do not add or run tests under the current repo instruction. Ask for testing approval before coding if tests are needed. Do not install Neo4j or access live app data during implementation.
- Preserve the current worktree. A later coding plan must use a separate feature worktree from `14bfbd0`, then confirm its file list, dependencies, checks, and risks before any code change.

### Risks and open decision in this superseded plan

- This first setup plan supports the current Ubuntu 26.04 x86_64 host. It reports other operating systems as unsupported. Approve this limit or request other host support before coding.
- The Neo4j release can change. The setup planner must select and show the exact available version at runtime; it must not silently upgrade or change an existing database.
- BL-039 can save relations only when its caller supplies target node IDs. BL-049 will later provide the per-prompt search result. Do not claim the full prompt flow works until BL-049 is complete.
- The repo instruction bars test creation and runs unless the user asks. This leaves test evidence open until the user requests it.

### Review and next action

The main chat reviewed this plan against BL-039 scope 10, requirements revision 9, design revision 11, queue revision 26, repo state, and the approved one-skill boundary. The current Ubuntu host supports the official Debian package route. A host-native package is the smallest path to the approved local service; Docker is present but adds no required behavior. No new dependency or application adapter is proposed. This review is not independent.

**Review-surrogate decision:** The code boundary and delivery order fit the approved scope. Recommend the official Ubuntu package path and no Docker dependency. The Ubuntu-only setup limit changes supported-host coverage, so the user must approve or change that limit with the plan. No coding plan can proceed until the user approves iteration plan revision 3.

This plan is retained as history. Do not approve or implement it.

## OS-independent requirement update

**User direction — 2026-12-11:** The user said the Memory skill must work independently of the operating system. The Ubuntu-only setup limit in iteration plan revision 3 was a mistake and is withdrawn.

**Requirements revision 10 — 2026-12-11:** The same skill commands and settings now apply on Windows, macOS, and Linux. Setup detects the host and uses its supported Neo4j installation, service, path, and keyring methods. An unsupported host makes no changes. Revision 10 awaits user review.

**Solution design revision 12 — 2026-12-11:** The design now defines OS-neutral skill commands with setup steps for Windows, macOS, and Linux. It uses each OS's user paths and native keyring. It does not require Docker. Neo4j's official documentation covers these OS families, and Python keyring documents native credential stores for them. The main chat checked the proposal against candidate requirements revision 10; this is not an independent review. `git diff --check` passed after the documentation update. No tests, code, installs, or live app access took place. Design revision 12 awaits user review.

**Approval APR-MEM-SD-009 — 2026-12-11:** The user approved requirements revision 10 and solution design revision 12. The next stage is a new OS-independent iteration plan for BL-039. This approval permits iteration planning only; it does not approve coding, tests, installation, or live app access.

**Next step:** Prepare the new OS-independent iteration plan. BL-039 stays at requirements until that plan is approved. Coding, tests, installation, and live app access remain unapproved.

## Review checkpoint — 2026-12-11 — BL-039, plan revision 4

**Remediation approval — 2026-12-11:** The user replied APPROVED to the review fixes and repeat checks. This approves C1–C9, S1–S4, T1, and P1/P2 within BL-039. The main chat recorded the coding plan: correct the four modules, add `skills/memory/scripts/memory_common.py` for shared paths/protected files/native keyring and `setup_runtime.py` for setup steps that need the pinned packages, extend tests under `skills/memory/tests/`, and reconcile the existing guides and Memory records. Keep `README.md` and `skills/CATALOG.md` in scope. Do not change installers, tools, app plugins, or the MCP record. Separate worktree `/tmp/skillsandagents-bl-039-memory`, branch `codex/bl-039-memory`, starts at `f710d5b`. The root checkout retains its prior files. Tests use generated data and fakes; no live install or app access is approved. The surrogate accepts these routine file choices as the smallest shared owners for the approved corrections. This is not an independent decision.

**Request:** `/review`, with no iteration ID. BL-039 is the only active Memory feature. The main chat used its current files and plan revision 4. This checkpoint replaces the earlier next-step statement for this review. It does not change prior approvals.

**Stage and result:** Reviews, Blocked. The main chat performed Testing, Code review, Security review, and Simplification review as separate passes. None was independent. Read-only checks ran together where possible. No source code changed. No install, live database, embedding service, or app check ran.

**State found:** The actual checkout is `main` at `f710d5b08ff7f91574061c157a850af4549a4909`. Plan revision 4 records user approval for coding slices 039-A to 039-D, requirements revision 10, and design revision 12. The older lifecycle and backlog still describe requirements or planning. The Memory code is new and untracked. There is no recorded separate feature checkout or verified Memory commit. The plan identifies the repository baseline, but no complete approved implementation snapshot is saved. This review covers the current files; it cannot certify a reviewed commit or a complete approval history.

### Files and comparison

Compared tracked changes with local HEAD `f710d5b`; read each new file as a full addition. `git status --short --untracked-files=all` listed 19 changed files: four modified files and 15 added files. No deleted or renamed file appeared. The unrelated MCP-client record change only records its prior merge; keep it outside a Memory code commit. The security table below lists every file. Shared records and the new checkpoint are not implementation changes.

### Testing

**Action:** Done. **Result:** Partial; acceptance not verified. **Performed by:** main chat, not independent.

- `uv run --offline --no-project --with pytest==9.0.2 pytest skills/memory/tests/test_memory.py -q`: **29 passed**, 0 failed, in 0.09 seconds. These tests import modules for validation checks. They do not establish database, service, model, or cross-OS behavior.
- `uv tool run --offline ruff check skills/memory`: **Failed, 20 findings**. These include four shebang/file-mode errors, broad exception handling, import order, unused suppressions, and small code errors. No fixes applied.
- `uv tool run --offline ruff format --check skills/memory`: **Failed**; five Python files need format changes. No files changed.
- `git diff --check`: **Passed** for tracked changes. This command does not cover new untracked files.
- MEM-07/08: instructions inspected; model behavior and source coverage not verified. MEM-09/10/12/13/14/16/17: database acceptance not verified. MEM-11/15/18/19/20/21: code inspection found gaps below. No Windows or macOS execution occurred. No integration success is claimed.
- Test gap T1, Medium, **Open**: no failure tests for transaction rollback, repeated concurrent events, missing link targets, rebuild failure, separate plan/apply processes, native keyring refusal, or cross-OS setup. The existing plan test assumes the user's data folders do not exist; it does not isolate its host state or prove that planning made no changes. Add isolated tests for these paths after approval of the fixes. Live checks still need a separately approved setup plan.

### Code review

**Action:** Done. **Result:** Failed. **Performed by:** main chat, not independent. All findings below are **Open**; none has been fixed or accepted as a risk.

| ID | Severity | Location | Evidence and proposed correction |
|---|---|---|---|
| C1 | High | `skills/memory/scripts/memory_store.py:215` | `save_nodes` uses separate `session.run` calls, not one database transaction. Earlier queries can commit before a later failure. The error then says nothing was saved. The event check also runs before the writes, so two callers can both create facts before the event constraint rejects one. Use one explicit or managed write transaction for the replay check, nodes, sources, links, marker, and state changes; consume results before reporting success. Test rollback and concurrent replay. |
| C2 | High | `skills/memory/scripts/memory.py:203`, `memory.py:250`, `memory_store.py:145` | Configuration switches the endpoint/model before rebuild. Rebuild writes over each node's only vector. Failure leaves mixed vectors and cannot preserve the old set. No `EmbeddingGeneration` record, template version, active-size check, or generation-specific vector storage exists. Keep a pending profile and a separate new vector set; verify its index and coverage, then switch once. Preserve the old set on failure. Include all saved facts required by MEM-19. |
| C3 | High | `skills/memory/scripts/memory_store.py:128` | Index creation calls `db.createVectorIndex`, uses label `memory` instead of `Memory`, and targets `node_id` instead of `vector`. It cannot create the required search index. Use supported Neo4j vector-index syntax over the correct generation's vectors and wait for the index to become ready. |
| C4 | High | `skills/memory/scripts/neo4j_setup.py:73`, `neo4j_setup.py:290`, `neo4j_setup.py:507` | Plans exist only in the process-local `_plans` dictionary. The documented `plan` command exits; a later `apply` starts with an empty dictionary and always rejects its ID. Save a non-secret plan in a protected user path, or provide one supported plan/confirm/apply process. Bind approval to the full plan and recheck current paths, service, data, Java, permissions, and keyring before changes. |
| C5 | High | `skills/memory/scripts/neo4j_setup.py:406`, `neo4j_setup.py:427`, `neo4j_setup.py:418` | Setup writes `server.listen_address` instead of the documented connector setting. It passes literal `neo4j` as the initial password argument; sending the chosen password to stdin does not implement the documented password interface. It does not register the promised Windows service/account. It installs keyring into a child environment but imports it in the standard-library-only parent. Java is only located, not checked or installed. Complete the setup and credential path for each supported OS, using a method that keeps the password out of arguments. Do not weaken the approved secret rule. |
| C6 | High | `skills/memory/scripts/memory_store.py:253` | The target `MATCH` can return no row without an error; save still creates an event marker and reports success. A later `UPDATES` can also change a deleted target back to superseded, which export includes. Check target existence and allowed state within the same transaction. Reject invalid targets and keep deleted facts hidden. |
| C7 | Medium | `skills/memory/scripts/memory.py:214`, `memory.py:184`, `memory_store.py:316` | `set-embedding` never creates `api_key_ref`, so the documented key command cannot work after normal configuration. Status calls `verifyConnectivity`, not the Python driver's `verify_connectivity`, and hides that error. Correction omits the caller's source/event fields and invents a stable event ID, which can reject later corrections. Restore the approved command contracts and safe errors. Check invalid JSON, wrong field types, and connection failures. |
| C8 | Medium | `skills/memory/scripts/memory_store.py:287`, `memory_store.py:347` | Find results omit source references and other promised fields. Export omits all source records and detail/vector fields and includes links to deleted nodes. Return the promised sourced records and export the stated data without deleted content. Verify against MEM-09/13/16. |
| C9 | Medium | `docs/iterations/memory-lifecycle.md`, `docs/product-backlog.md`, `docs/iterations/memory-build-backlog.md`, `docs/iterations/memory-architecture.md` | Current stage records disagree with plan revision 4 and actual code. The architecture still calls for adapters and a plugin despite the approved independent skill. Reconcile current statements, keep superseded history clearly marked, and record the approved baseline/file list before delivery. The functional-design file already marks itself superseded. |

The driver documents `Session.run` as an auto-commit call; a session is not one transaction. See [Neo4j Python driver API](https://neo4j.com/docs/api/python-driver/current/api.html). For C3, see [Neo4j vector indexes](https://neo4j.com/docs/cypher-manual/5/indexes/search-indexes/vector-indexes/). For C5, see [network connector settings](https://neo4j.com/docs/operations-manual/current/configuration/connectors/) and [initial password syntax](https://neo4j.com/docs/operations-manual/current/configuration/set-initial-password/). These are documentation checks, not a live Neo4j test.

### Security review

**Action:** Done. **Result:** Failed. **Performed by:** main chat, not independent. No critical finding assigned. High findings block acceptance. All findings below are **Open**.

| ID | Severity | Location | Evidence and proposed correction |
|---|---|---|---|
| S1 | High | `skills/memory/scripts/memory.py:108`, `memory.py:144`, `memory_store.py:71` | Save/correct sends detail text to the configured embedding endpoint before fact and secret checks run. Source fields and event identifiers have no comparable secret/type checks. A rejected proposal can disclose a password or token before rejection. Validate all fields before any network call; reject unsafe source values and return safe errors without content. Do not treat a few regular expressions as proof that all secrets or full messages are excluded. |
| S2 | High | `skills/memory/scripts/neo4j_setup.py:112`, `memory.py:60`, `memory.py:85` | Any returned keyring backend counts as secure; this accepts a plain-text backend or a failing backend object. `_api_key` converts read failures to no key and continues. Enforce native backends and a safe access check for the same OS user. Return `storage_unavailable` on failure. The MCP skill's native-backend checks provide a local comparison; do not add a dependency on that skill. |
| S3 | Medium | `skills/memory/scripts/embedding_client.py:30`, `embedding_client.py:112` | DNS checks and connection use separate lookups. Redirect checks compare only host, so a same-host redirect can change scheme or port without applying the original endpoint rules. Recheck each destination and protect the checked address through connection. Reject HTTPS downgrade and unapproved origin changes. Use local tests; do not contact an untrusted endpoint. |
| S4 | Medium | `skills/memory/scripts/memory.py:54`, `memory_store.py:377`, `neo4j_setup.py:274` | Config/export creation relies on inherited permissions, with no user-only mode/ACL check. Export can replace an existing file. Setup rechecks only part of host state and does not enforce the named service account. Protect files on each OS, require an explicit overwrite choice, and match applied paths/accounts/actions to the approved plan. |

#### Per-file security table

Paths are relative to `/home/mayank/PycharmProjects/SkillsandAgents`. Pass covers document contents only where stated; it does not establish runtime security.

| File | Change | Result | Reason |
|---|---|---|---|
| `README.md` | Modified | Pass | Catalog text only; no secret or execution change. |
| `skills/CATALOG.md` | Modified | Pass | Catalog text only; no secret or execution change. |
| `docs/iterations/mcp-client-lifecycle.md` | Modified | Pass | Merge-history text only; unrelated to Memory. |
| `docs/product-backlog.md` | Modified | Not Verified | Current approval/stage statements conflict; C9. |
| `docs/iterations/memory-architecture.md` | Added | Not Verified | Old adapter/plugin instructions remain; C9. |
| `docs/iterations/memory-build-backlog.md` | Added | Not Verified | Old current-stage statements remain; C9. |
| `docs/iterations/memory-iteration-plan.md` | Added | Not Verified | Delivery claims exceed the current checks; C1–C8, S1–S4. |
| `docs/iterations/memory-lifecycle.md` | Added | Not Verified | Prior status conflicts with code; this checkpoint records the limit. |
| `docs/iterations/memory-requirements.md` | Added | Pass | States the intended privacy and setup controls; no implementation proof. |
| `docs/iterations/memory-solution-design.md` | Added | Pass | States the intended controls; runtime enforcement fails elsewhere. |
| `docs/iterations/memory-skill-functional-design.md` | Added | Pass | Explicitly marked superseded; do not use to implement. |
| `skills/memory/SKILL.md` | Added | Fail | Claims atomic save and secure storage that code does not enforce; C1, S1/S2. |
| `skills/memory/references/setup.md` | Added | Fail | Claims protected setup, credentials, safe rebuild, complete export; C2/C4/C5/C8, S2/S4. |
| `skills/memory/references/harness-instructions.md` | Added | Fail | Claims failed save means no commit; C1. Missing-source fallback also disagrees with required source fields. |
| `skills/memory/scripts/embedding_client.py` | Added | Fail | Destination validation gaps; S3. |
| `skills/memory/scripts/memory.py` | Added | Fail | Validation after data transfer, keyring failure handling, file access; S1/S2/S4. |
| `skills/memory/scripts/memory_store.py` | Added | Fail | Partial writes, deleted-target changes, unchecked source data, export access; C1/C6, S1/S4. |
| `skills/memory/scripts/neo4j_setup.py` | Added | Fail | Native keyring not enforced, setup approval/state checks incomplete; C4/C5, S2/S4. |
| `skills/memory/tests/test_memory.py` | Added | Not Verified | No secrets observed; tests do not cover required security failure paths; T1. |

### Simplification review

**Action:** Done. **Result:** Changes proposed. **Performed by:** main chat, not independent.

- P1, Low, **Open**: OS paths exist in both `memory.config_dir` and `neo4j_setup._host_dirs`; package pins exist in PEP 723 blocks and `PYTHON_PACKAGES`. A path or package change needs several edits. Use one standard-library path owner and read install pins from the approved script metadata. Keep each entry script's required metadata. Do not add a framework.
- P2, Low, **Open**: `memory_store.event_seen`, `STATUSES`, and `_check_vector`'s `expected_model` parameter are unused. Remove them if the corrected flow does not need them. Remove stale suppressions and use the required `uv` execution header, or omit a direct-execution header.
- Existing alternatives checked: the empty `tools/memory.py` has no reusable implementation; the MCP skill has native-keyring validation; the shared settings skill has its own storage contract. The approved independent skill and platform paths do not justify adding an MCP dependency or silently switching settings ownership. Keep graph rules in `memory_store`, endpoint rules in `embedding_client`, and setup approval in `neo4j_setup`. Correction should reuse the same save transaction. No new wrapper or plugin is needed.

### Functions and methods inspected

All definitions in the four new modules were inspected. None changed during this review.

- `embedding_client.py`: `EmbeddingError`, `_private_network`, `check_base_url`, `fact_text`, `_check_vector`, `_NoCrossHostRedirects.redirect_request`, `embed` — endpoint, request, and vector rules.
- `memory_store.py`: `StoreError`, `FactInput`, `RelationInput`, `SourceInput`, `_now`, `_contains_excluded`, `validate_fact`, `validate_relations`; `MemoryStore.__init__`, `close`, `_session`, `ensure_vector_index`, `active_facts`, `set_vector`, `set_source_availability`, `event_seen`, `save_nodes`, `find`, `get`, `correct`, `delete`, `export` — input records and graph operations.
- `memory.py`: `config_dir`, `load_config`, `save_config`, `_driver`, `_embedding_config`, `_api_key`, `cmd_save_nodes`, `cmd_find`, `cmd_correct`, `cmd_delete`, `cmd_export`, `cmd_status`, `cmd_set_embedding`, `cmd_set_embedding_key`, `cmd_reembed`, `cmd_set_source_status`, `build_parser`, `main` — settings and command entry points.
- `neo4j_setup.py`: `SetupError`, `HostInfo`, `SetupPlan`, `_detect_os`, `_linux_distro`, `_host_dirs`, `_keyring_ok`, `detect_host`, `_install_steps`, `_network_steps`, `_service_steps`, `_credential_steps`, `_blocked`, `_digest`, `plan_setup`, `_recheck`, `apply_setup`, `_install_root`, `_download_and_extract`, `_install_packages`, `_hidden_password`, `_store_key`, `_configure_and_start`, `_set_initial_password`, `_create_schema`, `_verify`, `plan_view`, `main` — setup plan, apply, and result handling.
- `tests/test_memory.py`: 29 test cases for URL rules, vector checks, fact/link validation, and setup-plan refusal. No graph or service test exists.

### Surrogate decision, blockers, and next action

**Surrogate decision:** Reject completion of this implementation. Preserve the independent skill, Neo4j choice, one save call, and Windows/macOS/Linux requirement. Routine naming and formatting do not need a new design choice. High findings, missing acceptance evidence, and missing delivery records prevent acceptance. This decision grants no risk exception and does not approve the proposed edits.

**Delivery:** Current checkout `main`; repository baseline `f710d5b`; separate Memory branch/worktree not verified; Memory local commit absent; Memory merge not complete. No push or commit made during this review.

**Next action:** Ask the user to approve corrections C1–C9, S1–S4, T1, and P1/P2 within BL-039. Before edits, reconcile the file list and approved plan in a feature checkout without including the MCP record change. Then repeat affected tests and all four review passes. Keep live install and app checks behind their separate approvals. BL-039 remains incomplete; do not advance the dependent features.

## Approved review fixes — local verification, 2026-12-11

**Stage:** Reviews. **Feature:** BL-039 scope 10. **Overall result:** In Progress; live acceptance is not verified. The user approved the fixes and repeat checks. The main chat performed each pass below separately; none was independent.

**Checkout and comparison:** `/tmp/skillsandagents-bl-039-memory`, branch `codex/bl-039-memory`, baseline `f710d5b08ff7f91574061c157a850af4549a4909`. The reviewed staged tree is `bf3da9d376bffb1fea20f6b72773107b3153d76e`. It contains exactly 12 implementation files: `README.md`, `skills/CATALOG.md`, and the ten files under `skills/memory/` listed below. No installer, tools module, plugin, or MCP lifecycle change is included. The root checkout retains its earlier uncommitted code. It is not the corrected delivery copy. Shared task records remain in the root checkout and are not part of the code commit.

### Testing

**Action:** Done. **Result:** Passed for local checks; live acceptance remains Not Verified.

- `uv run --offline --no-project --python 3.12 --with pytest==9.0.2 pytest skills/memory/tests -q`: **115 passed**, 0 failed, 0.10 seconds.
- Same command with `--python 3.13`: **115 passed**, 0 failed, 0.13 seconds. These are the same 115 cases on two interpreters, not 230 different cases.
- `uv tool run --offline ruff check skills/memory`: Passed.
- `uv tool run --offline ruff format --check skills/memory`: Passed, all ten text/Python inputs already formatted.
- `git diff --cached --check`: Passed, including the full added-file inventory.
- Package import check through `uv` confirmed `neo4j==5.27.0` and the `verify_connectivity` method. The first offline attempt found missing cached packages. The approved pinned packages were then downloaded to the uv test environment. No database or product service was installed.
- Read-only checks confirmed HTTP 200 for the official Unix/Windows archive checksum URLs and read the Eclipse Adoptium JDK 21 metadata. No archive was installed.
- Preserved failure evidence: one newly added test failed because its plain `Mock` did not support a context manager. Replaced that test object with `MagicMock`; the affected test and both full local runs passed. Initial 73/95/111-case runs preceded the final 115-case set.
- Tests use generated text and fake transactions/services/sockets. They cover validation before embedding, each save failure boundary, invalid/deleted targets, duplicate-event refusal, profile/index mismatch, rebuild failure and changed graph state, staged model settings, credential refusal, checked-address connections, TLS name checks, redirect refusal, source/correction fields, private exports, plan changes, all three OS setup branches, and stop-after-failure behavior.
- T1: **Fix pending verification** for the full acceptance requirement. Local regression coverage is implemented and passed. Real concurrent Neo4j events, replay after real deletion, live vector search, real rebuild rollback, Windows/macOS access controls, and both harnesses remain unverified. Fakes establish use of transaction interfaces, not actual database behavior. No critical end-to-end result is claimed.

### Code review

**Action:** Done. **Result:** Local corrections pass inspection and regression checks; integration acceptance remains open.

| Finding | Status | Correction and evidence |
|---|---|---|
| C1 | Fixed and verified locally | One `execute_write` transaction locks the shared state, checks the event, validates targets/profile, and saves nodes, sources, six typed links, event marker, and update state. Failure-boundary tests confirm no transaction commit by the fake. Unknown commit acknowledgement is reported without claiming no writes. Live rollback/concurrency still need acceptance checks. |
| C2 | Fixed and verified locally | Separate generation properties and indexes preserve old vectors. `MemoryState` owns the active profile. Config changes remain pending. Rebuild checks the graph revision before its atomic switch and includes active/superseded facts. Failed rebuild and profile-change tests pass. |
| C3 | Fixed and verified locally | Uses `CREATE VECTOR INDEX` on `Memory` and the generation's vector property, checks the returned schema/dimension, and waits for readiness. Wrong-size tests pass. Live Cypher remains unverified. |
| C4 | Fixed and verified locally | Apply recreates the full plan instead of reading an in-process dictionary. Digest includes host, package metadata, script hashes, artifacts, and actions. Changed-plan and no-write plan tests pass. |
| C5 | Fix pending verification | Implemented a private JDK, correct connector/service setting, native-store worker in the approved environment, parameterized password change over Bolt, Windows LocalService configuration, and failed-start cleanup. All three fake OS flows pass. No real host installation or native service check ran. |
| C6 | Fixed and verified locally | Targets must exist and be active/superseded inside the save transaction. Deleted targets fail. Deletion removes content and links while minimal node/event markers remain. Missing/deleted-target and rollback tests pass. |
| C7 | Fixed and verified locally | Key commands create their own reference; status uses the current driver method; correction uses one sourced JSON payload and the caller's event ID. JSON and unknown-commit errors do not expose input. Tests and the driver import check pass. |
| C8 | Fixed and verified locally | Find returns sources, relations, and the selected vector. Export includes detail/vector properties, sources, links, event markers, profiles, and state, excludes deleted facts/links, and refuses overwrite by default. No real export/restore check ran. |
| C9 | Fixed and verified locally | Current backlog, requirements, architecture, design, iteration plan, and lifecycle now identify approved implementation/review. Adapter/plugin instructions were removed from the current architecture. Earlier decisions stay as history. The older functional design remains marked superseded. |

No additional unresolved code defect was confirmed in the final pass. This is a local inspection result, not a live acceptance result.

### Security review

**Action:** Done. **Result:** Local controls pass inspection and tests; native OS and live-service checks remain Not Verified. The main chat inspected the corrected files again after changes. This was not independent.

| Finding | Status | Correction and limit |
|---|---|---|
| S1 | Fixed and verified locally | Facts, details, identifiers, sources, and evidence are type/size/pattern checked before any embedding call. Unsafe source URL data is refused. Tests confirm rejected text never reaches the embedding call. The model must still omit secrets and full source content; pattern checks cannot prove that arbitrary text is safe. |
| S2 | Fixed and verified locally | Native backend allowlist and access checks reject plain-text/failing stores. Credential read failures stop the call. No file fallback exists. Fake backend tests pass; actual desktop keyring access remains unverified. |
| S3 | Fixed and verified locally | Connects to the checked numeric address, retains the original TLS name, ignores proxy settings, and refuses all redirects. Address/redirect/TLS tests pass. No private endpoint was contacted. |
| S4 | Fix pending verification | Private files, atomic complete-file creation, explicit overwrite choice, shared OS paths, native Windows ACL replacement/checks, and plan-bound setup actions are implemented. Local POSIX file and fake Windows ACL/service tests pass. Real Windows/macOS permissions and service accounts remain unverified. |

Per-file results below cover the current local contents. Pass is limited to inspection/local tests. Not Verified is not a risk exception.

| File | Result | Evidence or remaining limit |
|---|---|---|
| `README.md` | Pass | Catalog addition only. |
| `skills/CATALOG.md` | Pass | Catalog addition only. |
| `skills/memory/SKILL.md` | Pass | Same frontmatter; sourced proposals, early safety checks, and honest failure/BL-049 limits. |
| `skills/memory/references/harness-instructions.md` | Pass | No plugin; missing required sources skip capture; unknown commit outcomes are reported. |
| `skills/memory/references/setup.md` | Pass | Exact-plan approval, partial setup reporting, native credential and live-check limits documented. |
| `skills/memory/scripts/embedding_client.py` | Pass | Address pinning, TLS name checks, no redirects/proxy, finite/ordered vector checks; tests pass. |
| `skills/memory/scripts/memory.py` | Pass | Validate before network; hidden credentials; sourced correction; pending settings and graph-owned active profile. |
| `skills/memory/scripts/memory_store.py` | Pass | One save transaction, generation checks, target validation, content deletion, complete export. Live Neo4j checks remain open. |
| `skills/memory/scripts/memory_common.py` | Not Verified | POSIX file and fake native-store/Windows ACL tests pass; native Windows/macOS checks remain open. |
| `skills/memory/scripts/neo4j_setup.py` | Not Verified | Read-only plan and confirmed apply inspected; fake OS paths pass; real install/account checks remain open. |
| `skills/memory/scripts/setup_runtime.py` | Not Verified | Password uses stdin and Bolt parameters; no secret arguments/environment. Real initial password change/keyring/schema is unverified. |
| `skills/memory/tests/test_memory.py` | Pass | Generated values; live socket/download access is denied by default. Test failures do not print user data. |
| `docs/product-backlog.md` | Pass | Current review status; no completion claim. Shared record excluded from code commit. |
| `docs/iterations/memory-architecture.md` | Pass | Independent skill boundary corrected; old decisions preserved. |
| `docs/iterations/memory-build-backlog.md` | Pass | Current approval/review status; queue order unchanged. |
| `docs/iterations/memory-iteration-plan.md` | Pass | Approval and review correction evidence reconciled; old 29-test result is historical. |
| `docs/iterations/memory-lifecycle.md` | Pass | Full finding history, limits, checks, and delivery record. |
| `docs/iterations/memory-requirements.md` | Pass | Current approval status; acceptance rules retained. |
| `docs/iterations/memory-solution-design.md` | Pass | Approved correction details and unknown-commit behavior documented. |
| `docs/iterations/memory-skill-functional-design.md` | Pass | Superseded proposal, not the implementation contract. |
| `docs/iterations/mcp-client-lifecycle.md` | Pass | Existing unrelated record; no edits made in this remediation and excluded from the branch. |

### Simplification review

**Action:** Done. **Result:** Passed locally. P1/P2 are **Fixed and verified locally**.

One shared path/file/native-store module replaces the duplicated paths and credential handling. Setup reads package pins from entry-script metadata rather than a second install list. Required per-script PEP 723 metadata remains. The setup worker is required because the planner imports only standard-library code. Removed the process-local plan cache, unused event helper/state constant, unused vector parameter, and duplicate unused correction method. The same save transaction owns correction writes. No app adapter, LangChain wrapper, generic provider framework, or installer change was added.

### Functions and methods changed

- `memory.py`: configuration, profile, key, input, save/correction, find, export/delete/source-state, status, rebuild, parser, and safe error functions were corrected. `correct` now shares `cmd_save_nodes` with a correction flag and sourced payload.
- `memory_store.py`: input validators, schema/index checks, profile reads, one save transaction, snapshot/rebuild, find, delete, source state, and export were corrected. Removed unused `correct`, `event_seen`, `get`, `active_facts`, and `set_vector` paths. `snapshot`/`replace_vectors` own the rebuild checks.
- `embedding_client.py`: endpoint/address checks, fact template, vector checks, and `embed` corrected; removed redirect-handler/private-DNS helpers. No redirects are followed.
- `memory_common.py` added: `host_dirs`, `_windows_acl`, `protect`, `private_dir`, `read_json`, `write_json`, `native_keyring`, `read_key`, `write_key`, `hidden_input`, and the shared safe error.
- `neo4j_setup.py`: replaced cached plan records with plain full-plan values; added artifact/checksum/host/package checks and confirmed archive/environment/service flow. `plan_setup` and `apply_setup` retain their purpose.
- `setup_runtime.py` added: `run` handles native-store checks, credential storage, initial password change, schema, and connection verification in the approved environment.
- `tests/test_memory.py`: replaced host-dependent tests with 115 isolated regression cases. No test claims actual service/database success.

### Surrogate decision and remaining work

The surrogate accepts the local code corrections and checkpoint for a local commit. It does **not** accept completion of BL-039 or readiness for release/manual merge. No risk exception is granted. C5, S4, and T1 retain pending-verification status for their real-system parts. MEM-07–MEM-21 retain the live acceptance gaps listed above.

The next required evidence is an approved exact setup plan, real Neo4j save/replay/delete/rebuild/failure checks on generated data, native setup checks on the target OS families, and a sourced cross-harness capture/find/correct/delete check. Do not install Neo4j or access live apps under this review approval. Do not advance BL-049 while BL-039 is incomplete.

**Verified local checkpoint commit:** `e42919de4edbe558b6ddf2375f47c396d594fcf6` on `codex/bl-039-memory`. Its tree is `bf3da9d376bffb1fea20f6b72773107b3153d76e`, exactly the reviewed/tested staged tree. The feature checkout is clean. Its comparison with `f710d5b` lists exactly the 12 approved implementation files. Target branch: local `main`. Merge and push have not occurred. This is a code checkpoint; live acceptance remains open and the feature is not marked Done.
