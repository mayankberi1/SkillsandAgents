# Memory requirements — BL-039 scope 10

Date: 2026-12-11  
Epic: EP-05 scope 10  
Feature: BL-039 scope 10  
Requirements: revision 18
Backlog: revision 245, approved under queue revision 26  
Stage: revision 18 supports multiple parents and fact-text records

## Goal

Save selected, sourced facts from connected Deep Agents and OpenCode chats as nodes in a local Neo4j database. Let the user find, correct, and delete those facts from either app.

## Confirmed decisions

- Use Neo4j Community on one computer. The architecture uses local-only access.
- Use one independent Memory skill and Python client. Each harness calls the skill through its own instructions. Do not add app plug-ins or framework adapters.
- Keep the skill commands and stored settings consistent across Windows, macOS, and Linux. Let setup use each operating system's supported install, path, service, and keyring methods.
- The harness calls the Memory skill with `message_text`. The model that runs the skill evaluates that text for durable facts and possible links to existing nodes.
- The skill passes the model's structured fact and link proposals, with source references, to the shared Python client for validation and storage.
- The model uses related nodes returned by the first prompt search when it proposes links. It does not run another related-node search during the same turn.
- One `save_nodes` call stores new fact nodes and their proposed links in one Neo4j transaction. The transaction also stores source links, vectors, the replay marker, and any `UPDATES` state changes. It commits all of these writes or none of them.
- Save a candidate automatically after the Memory client checks its fields, source, and safety rules.
- Keep full messages and tool results only while the current operation runs. Save facts and source references, not full event content.
- Keep facts until the user deletes them. Do not delete the source from its original app.
- Store the fact as a node with one complete fact text, plus source, creation time, confidence, state, parent references, and vector details. Who/what/when/where/why/how guide the claim text.
- Store `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS` links in either direction between a new node and a retrieved existing node.
- When the model saves an `updates` link, mark its target as superseded automatically, regardless of when that node was stored. Keep the old node and its source for history.
- Keep both nodes active for `SUPPORTS`, `CONTRADICTS`. Search may follow every link in either direction.
- Keep readable export and database backup paths.
- Let the user request Neo4j installation and setup. Show the full plan and wait for the user's confirmation before system changes.
- Use the native operating-system keyring on Windows, macOS, and Linux. If the keyring is not available, stop and report the problem. Do not use a plain-text secret file.

## In scope

- Capture each user message that a harness passes to the Memory skill. Capture delegated messages only when the harness passes them to the skill.
- Provide a short harness-instruction file that tells each harness to call the Memory skill for every user message and pass its source reference when available.
- Report which event types each app provides and which types the integration cannot capture.
- Accept `message_text` as the capture input. Use it only for the current operation, then discard it.
- Let the model propose durable facts and links from `message_text`, and relate each new fact to suitable existing nodes when evidence supports a link.
- Offer the model only these five link types: `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`. Store each from a new node to an earlier node. Only `UPDATES` changes node status.
- Validate all model proposals before storage. Reject proposals with invalid source IDs, unsupported link types, missing required fields, or unsafe content.
- Save vectors and facts in the same database. Record the embedding model name and vector size.
- Prevent duplicate facts when an app replays an event. Prevent replay of a deleted event from restoring a fact.
- Find, correct, and delete a fact from either supported app.
- Mark a source link unavailable when its app or source cannot be opened. Do not claim that an unavailable source is verified.
- Keep the database and its service on the user's computer. Bind database access to the local computer.
- Install Neo4j Community and required Python packages after the user approves the exact setup plan. Set loopback access, keyring credentials, the Memory schema, and service startup. Check that the setup works.
- During normal capture, report when Neo4j is missing or stopped. Do not install or start it automatically.

## Approved additions in scope 8

- Let the user set the embedding service base address and model name. The address can be an IP address or host name.
- Support an Ollama service on a private laptop and an OpenAI-compatible embedding endpoint. Do not send fact text to an outside endpoint unless the user sets that endpoint.
- Record the selected endpoint, model name, and vector size. Keep any API key in the operating-system keyring.
- Use one selected embedding model at a time. When the user changes it, rebuild vectors for all saved facts before Memory searches with the new model. Keep the active model usable until the rebuild succeeds.
- Limit a private Ollama service to a trusted private network and approved devices. Use HTTPS for outside endpoints.

## Approved additions in scope 9

- Add `SUPPORTS`: a new fact supports an earlier fact. Keep both active.
- Add `CONTRADICTS`: a new fact conflicts with an earlier fact. Keep both active and retain both sources.
- `RELATED_TO` was removed at the user's request on 2026-12-12.
- Keep the direction chosen by the fact relationship, either new-to-existing or existing-to-new. Do not add a mirror edge for traversal.
- Keep broad conflict analysis in BL-050. These links record model-supported relations; they do not resolve conflicts.

## Approved additions in scope 10

- Add a direct setup operation that checks the host, existing database, version, data path, and permissions.
- Show the exact version, source, packages, system changes, network settings, service actions, and credential steps before setup.
- After the user approves the plan, install and configure Neo4j Community and the required Python packages. Bind Bolt to loopback, store the password in the OS keyring, start the service, create the Memory schema, and verify the connection.
- Do not overwrite, upgrade, remove, or change an existing database without a separate plan and approval. If setup is unsupported or fails, report what happened and give next steps.
- Do not install Ollama or another embedding service on the second laptop. The user configures and checks that endpoint separately.

## Out of scope

- Search before each reply, graph expansion depth, and context compaction. BL-049 owns these requirements after BL-039.
- Full action history. BL-051 owns it.
- Broad conflict analysis. BL-050 owns it. No relation types beyond the six listed above are in scope.
- Past records and additional source connectors. BL-048 owns them.
- Cloud storage, cross-device sync, a public database endpoint, and full copies of source content.
- Installing the integration or accessing live user data during requirements work.

## Requirements and acceptance checks

| ID | Required result | Acceptance check |
|---|---|---|
| MEM-07 | Each harness calls the independent Memory skill for every user message. It passes the message text and available source reference. It also passes delegated messages when its instructions expose them. Report when a harness does not pass a message or source. | Read the harness instructions and confirm they require a Memory call for every user message. Check that the skill accepts the message text and source reference. Record that delegated messages remain unavailable unless the harness passes them. |
| MEM-08 | Accept `message_text` from the harness. Have the running model propose useful facts and supported links to existing nodes returned by the first prompt search. Pass both proposals to one `save_nodes` call. Save only proposals that pass Memory validation. Do not save a question, joke, temporary detail, or unsupported guess as a durable fact. | Call the skill with a direct fact, a question, a temporary detail, and an unsupported claim. Confirm that the model returns structured fact and relation proposals, links use returned existing nodes, and only valid durable facts save. |
| MEM-09 | Store each fact as a node. Include relevant known who/what/when/where/why/how details inside the fact claim, not separate fields. Store source references, learned time, confidence, current state, and vector model details. | Read saved records and confirm fields match the source. Confirm that missing source fields remain empty instead of guessed. |
| MEM-10 | Store directed `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS` links between new nodes and retrieved existing nodes in either direction, without automatic reverse copies. Keep all five links searchable in both directions. Only `UPDATES` marks the link target superseded; other links keep both nodes active. | Save a new fact for each link type. Check the link direction and type. Confirm `SUPPORTS`, `CONTRADICTS` keep both nodes active. For `UPDATES`, confirm the chosen target is superseded and the source state is unchanged by that link. |
| MEM-11 | Keep the source reference and time with every saved fact. Do not save full messages, full tool results, passwords, tokens, or payment numbers. | Inspect the database after sample events that contain each excluded data type. Confirm the fact and source reference remain, while the excluded content does not. |
| MEM-12 | Keep one result when an app sends the same event more than once. Do not restore a deleted fact when an old event is replayed. | Process one event twice, delete its fact, then replay the event. Confirm one result before deletion and no active result after deletion. |
| MEM-13 | Let the user find, correct, and delete saved facts from either supported app. A correction creates a new sourced node and keeps the earlier node as superseded. A deletion hides the fact from active use and does not delete the original source. | Save in Deep Agents. Find and correct the fact in OpenCode. Verify it in Deep Agents. Delete it in one app and confirm neither app returns it as active. Check that the original source remains. |
| MEM-14 | Store the shared graph in one local Neo4j Community database. Create vectors, then save new nodes, source references, replay markers, relations, and `UPDATES` state changes in one database transaction. Use node IDs returned by the first prompt search as existing relation endpoints. Commit all database writes together or commit none. | Cause vector creation to fail and confirm no database writes occur. Cause the database transaction to fail and confirm no node, relation, vector, source link, event marker, or status change remains. Retry the same event and confirm one complete set of nodes and relations. |
| MEM-15 | Keep the database on the user's computer. Keep database credentials out of chat, command arguments, and logs. | Check the database bind address, credential store, command arguments, and logs. Confirm that another computer cannot connect to Neo4j. |
| MEM-16 | Let the user export readable records and back up the database. Exports and backups keep links, sources, and replay markers. | Export and restore generated records. Confirm that IDs, links, source references, deletion markers, and states match. |
| MEM-17 | Report database, model, source, or write failures clearly. Do not report a fact or link as saved when its transaction did not commit. | Cause each failure. Confirm a safe error and no partial writes within the transaction. Confirm that a failed combined save reports that neither facts nor relations were saved. |
| MEM-18 | Let the user configure the embedding service base address and model name. Support an Ollama service on a private IP or host name and an OpenAI-compatible embedding endpoint. Keep API keys in the operating-system keyring. Show the active endpoint and model. Limit a private Ollama service to a trusted private network and approved devices. Use HTTPS for outside endpoints. | Configure an Ollama service on a second laptop and create a vector. Configure an OpenAI-compatible test endpoint and create a vector. Confirm the shown endpoint and model match each setting. Confirm that no API key appears in the config file, chat, command arguments, or logs. Check that the private service is not reachable from the public internet. |
| MEM-19 | Use vectors from one embedding profile for all active searches. When the user changes the endpoint, model, or text template, rebuild all saved fact vectors before switching search to the new profile. Keep the previous profile active if the rebuild fails. | Change to an endpoint or model with a different vector size. Confirm all facts are rebuilt before the new profile becomes active. Cause a rebuild failure and confirm searches still use the previous profile and vectors. |
| MEM-20 | On a direct setup request, detect the host OS and show its supported install and setup actions before making changes. Support Windows, macOS, and Linux when Neo4j supports the host version. Install Neo4j and required Python packages only after the user approves the exact plan. Set local access, credentials, schema, and service state. Do not install or start Neo4j during normal capture. | On clean supported Windows, macOS, and Linux hosts, show a matching plan and confirm that no change occurs before approval. Approve each plan and check the version, loopback access, native keyring, schema, and service. On a canceled plan, existing database, unsupported OS version, or denied permission, confirm that Memory makes no unapproved change. |
| MEM-21 | Use the same Memory commands and settings on Windows, macOS, and Linux. Store non-secret settings and data in the standard user directories for that OS. Use its native credential store. | Run the same command inputs on each supported OS. Confirm that settings and data use user-only OS paths, secrets use the native credential store, and unsupported hosts receive a clear error without a file fallback. |

## Open choices for solution design

These choices do not change the approved requirements. Resolve them before implementation:

- Choose the first embedding endpoint and model for the trial. The endpoint and model remain user-configurable.
- Select the Neo4j Community version and define how the user starts, stops, and checks the local service.
- Define how the independent Python client provides database credentials through the operating-system keyring.
- Confirm how users add the shared harness instructions to Deep Agents and OpenCode. Do not build native app adapters.
- Select the Neo4j release and the host-specific install method from the supported versions for the detected OS. The setup plan must show these before it asks the user to approve installation.

BL-049 will define the starting-node count, search depth input, context budget, and compaction limits in its own requirements stage after BL-039.

## Evidence and limits

- The approved EP-05 scope and first check are recorded in [the product backlog](../product-backlog.md#ep-05-memory-discovery-draft-4).
- The architecture selects Neo4j Community and a local Python client in [memory-architecture.md](memory-architecture.md). Neo4j documents Community vector indexes and ACID transactions. [Vector indexes](https://neo4j.com/docs/cypher-manual/current/indexes/search-indexes/vector-indexes/), [transactions](https://neo4j.com/docs/operations-manual/current/database-internals/).
- Neo4j documents installation paths for Linux, macOS, and Windows. Python `keyring` documents native stores for Windows, macOS, and Linux. [Neo4j installation guide](https://neo4j.com/docs/operations-manual/current/installation/), [Python keyring backends](https://keyring.readthedocs.io/en/latest/).
- The Memory skill receives only the message and source details that the harness passes to it. It cannot capture hidden events or events that the harness does not pass.
- `tools/memory.py` and `tools/mcp_server.py` are empty. No current Memory code or caller exists to reuse. No app event, model call, database, or live data was tested in this stage.
- Ollama supports the OpenAI-compatible `/v1/embeddings` route. OpenAI uses the same request route. This permits one configurable request format for both endpoints. [Ollama API compatibility](https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx), [OpenAI embeddings API](https://developers.openai.com/api/reference/resources/embeddings/methods/create).

## Approval history

**Approval APR-MEM-BL-004 — 2026-12-11:** The user approved adding `SUPPORTS`, `CONTRADICTS`, and `RELATED_TO` to BL-039. This sets BL-039 scope 9 and requirements revision 6. Queue revision 25 keeps the approved feature order. Broad conflict analysis remains in BL-050. This approval permits solution design only; it does not approve coding, Neo4j installation, live app access, or release.

**Earlier approvals:** The user approved BL-039 scope 8 and requirements revision 4 as APR-MEM-BL-003. Requirements revision 5 recorded the approved two-transaction capture sequence. These decisions remain in force except where revision 6 adds the three link types.

**Approval APR-MEM-BL-006 — 2026-12-11:** The user approved confirmed Neo4j installation and setup. This sets BL-039 scope 10 and requirements revision 7. Queue revision 26 keeps the approved feature order. Setup requires approval of each exact plan before system changes. This approval permits solution design only; it does not approve coding, live app access, or release.

**User direction — 2026-12-11:** The user clarified that BL-039 builds one independent skill and its Python scripts. Harness instructions call the skill for each user message. Do not build LangChain tool wrappers or an OpenCode plug-in. Requirements revision 8 records this direction. It keeps the approved graph, embedding, and confirmed setup scope.

**User direction — 2026-12-11:** Reuse the related nodes from the first prompt search when proposing relations. Save facts and relations together through one `save_nodes` call and one database transaction. Requirements revision 9 records this direction and replaces the prior two-transaction save sequence.

**User direction — 2026-12-11:** The Memory skill must work across operating systems. Requirements revision 10 keeps one OS-independent command interface and adds platform-specific setup for Windows, macOS, and Linux. It replaces the Ubuntu-only host limit proposed in iteration plan revision 3.

**Approval — 2026-12-11:** The user approved requirements revision 9. This allows the approved design to guide iteration planning. It does not approve implementation, installation, or live app access.

**Earlier approvals:** The user approved BL-039 scope 8 and requirements revision 4 as APR-MEM-BL-003, then approved scope 9 and requirements revision 6 as APR-MEM-BL-004. Requirements revision 5 recorded the approved two-transaction capture sequence. These decisions remain in force except where revision 6 adds three link types and revision 7 adds confirmed setup.

## Approved extension — 2026-12-12

The user approved either-direction links within the same atomic `save_nodes` call, with no duplicate reverse copies. Exactly one of `from_fact_key` or `to_fact_key` names the new fact; `relation_with` names the existing node. `UPDATES` supersedes the actual target of the chosen direction. This replaces insertion-order wording about which node is superseded. The five model choices and event replay protection remain required.

The user also requested `link_nodes` for later links between saved nodes. It accepts source and target node IDs, type/evidence, harness, and event ID; stores the batch and its replay marker atomically; creates no fact or vector; reuses an identical existing edge; and rejects a reverse copy of the same type. Initial known links must still save with their new facts. Both commands reject self/duplicate or ambiguous pairs as applicable before writes. Find/export must preserve direction and link replay markers. This adds no permission for direct model/database access.


## Duplicate-memory prevention — 2026-12-12

The user requested that duplicate memories are not created. For an active fact with equal normalized `fact`, `what`, `why`, `who`, `when`, and `how`, reuse its node ID within a batch and across events. Ignore confidence, source, and embedding model for this comparison. Preserve case and punctuation; normalize Unicode and spacing; use `fact` when `what` is empty. Preserve the original node and vector and add the new source once per node per event. Return created/reused counts and the node ID for every request fact key.

Use the existing first search result to recognize equal meaning with different wording. The model submits the saved canonical text only when meaning and details match. Without a result, use one safe `find` before capture. Similarity is a candidate check, not proof. Do not merge different people, times, or claims. Exact normalized matches are storage-enforced; reworded matches depend on retrieval and model judgment.

Use the existing transaction lock and a unique active duplicate key. Handle older active nodes without a key on lookup miss, choosing the earliest matching node. Do not delete old duplicates. Do not reuse deleted or superseded nodes. Remove the active key on superseding. Skip a relation if reuse makes both ends the same node; reuse an exact existing relation and reject a reverse copy of the same type. All source, key, link, marker, and state changes remain in the capture transaction. Exercise failures at every transaction call.


## Error reporting — 2026-12-12

The user requested proper function error messages. Keep library validation exceptions and successful command results compatible. Both command entry points return a nonzero exit status and a JSON failure with a stable error code, failed operation, safe explanation, and next step. Preserve the existing `error` string. Distinguish input/JSON/options, file/access, database access/connection/query/constraint/retry exhaustion, and embedding HTTP/access/model/limits/connection/timeout errors. Unknown failures must still report no confirmed success. Setup failures preserve completed actions and identify the failed apply step; they do not authorize recovery. Never expose raw input, secrets, paths, driver statements, server response bodies, or program output in error results. Retry uncertain fact/link writes with the same event ID. Test error output and nonzero exit behavior without causing failures in the user's database.

## Remove loose relation type — 2026-12-12

The user's removal request supersedes RELATED_TO as an LLM choice. Offer only `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, and `CONTRADICTS` for new model proposals. Do not rename a loose association to force another link. Keep storage/read compatibility with older RELATED_TO inputs; do not add a new rejection rule. Provide `remove_links(relation_type, node_ids=None)` to remove existing links of a required known fact-link type atomically, returning a count, without changing facts, sources, node status, other link types, or event markers. An omitted node list selects all nodes. A supplied set selects only links with both endpoints in that set, in either direction. Require at least two distinct valid IDs; reject an empty or invalid set. The command has no default all-types removal. Repeating it is safe. Old export files stay unchanged.


## User profile first — 2026-12-12

Before ordinary memory capture, establish the first profile node with one known identity or demographic fact; store additional details as separate micro facts. Use known or confirmed information and ask once for missing preferred name, location, timezone, language, and optional age range/pronouns. Allow fields to be skipped. Do not infer demographic data. Save a new profile alone as the first Memory node on an empty database, then wait for confirmation before ordinary saves. Reuse the first profile fact and correct only the micro fact that changes. Honor profile deletion/refusal and continue the user's task without capture when profile storage is declined.

For an existing database, reuse/create the profile before subsequent captures; do not rewrite history or delete old nodes. Use existing fields/commands with the stable `User profile:` prefix in `fact` and the supported demographic summary in `what` and actual source references. A private supported export can establish absence; vector misses cannot. Distinct stable event IDs keep profile and ordinary saves from suppressing each other. This is a skill/harness flow; no new database constraint, profile schema, or direct database access is introduced.


## Directional hierarchy retrieval — 2026-12-12

The user requests separate upward/downward traversal, with no centre/profile detection. A parent reference defines hierarchy independently of semantic relations. From each initial vector match, follow children downward and parents upward; do not turn downward at ancestors or expand semantic neighbors. No depth means full reachable traversal in each direction; zero means initial matches only. Allow an optional finite 0..1 score threshold on initial matches only and a maximum initial match count. Return unique stored node IDs, highest repeated seed score, origin roles, sources/status, and only links between returned nodes. Exclude vector arrays and deleted content from context. Direct semantic neighbors may be included once within the depth; old RELATED_TO links do not expand context.

Save one independent fact per node. Parent metadata can use a saved ID or a same-batch fact key, never both, and commits with facts/links. Reject invalid endpoints and cycles. A separate set_parent operation assigns/moves existing parents without changing fact meaning or other links. Do not infer old hierarchy, rewrite combined nodes, or move children automatically. The CLI provides structured search_context results for model/harness use; automatic summarization/budget and live harness acceptance remain separate.


## Complete micro-fact trees — 2026-12-12

For each new fact, choose the most specific relevant parent and reuse existing facts. Create one or more missing source-supported parent facts so the detail connects to the existing tree. Do not place every detail directly under the profile. Each parent and child remains one self-contained micro fact; qualifiers identify the actual subject without adding unrelated claims. Do not infer missing ownership/brands/models or use empty category nodes. If a needed fact or subject identity is unknown, ask and defer that branch.

Check potential parent duplicates through the existing context or a private supported export, not a second link-target vector search. Save same-source missing parents and details in one parent-first batch with parent_fact_key; use parent_node_id for existing parents. Separate different source groups without false attribution. Initial parent assignments commit with facts and known links. If a needed saved parent is unconnected, create its supported missing ancestors and use set_parent to connect it before capturing new details. Keep an existing valid parent. No Python/API change or broad historical migration is required.


## Multiple parents and fact text — 2026-12-12

A node can have several parents and children, with no cycles. Accept saved parent_node_ids and local parent_fact_keys lists together, deduplicate parent IDs, and store parent IDs on the child. Children are found from these IDs. Capture adds supported parents to a reused node. Explicit set_parents replaces its full set; empty means detach. Keep singular inputs/old parent properties readable for compatibility, with no broad live migration. Shared-ancestor paths must not be mistaken for cycles or duplicate returned nodes.

New nodes store one claim in fact and do not store separate what/why/who/when/how fields. Those words instruct the model to include relevant supported details in that claim. Legacy input/record qualifiers are folded into fact text instead of lost. Identity v2 uses normalized final text and can reuse prior keys/records. Preserve source/status/created-on metadata.

The user chose vector-only normal output while retaining versioned database fields. Normal reads hide internal vector_gen properties and expose only vector; context still omits arrays and raw exports retain version data. Use text template2 and require safe reembed before capture into a template1 generation. Old reads remain available until the new vector set commits. No model or live-data operation is authorized by the source change.

## Current directed link requirement

Memory has no parent or child fields. The five directed fact links are the only links between memories. Search starts from vector matches and follows outgoing and incoming links in separate passes without changing direction. Omitted depth means full traversal. A save can link two new facts or a new and saved fact in one transaction. No porting, migration, or compatibility path is required.

The first user profile fact is the central user node. Each user topic has a supported directed path to it. Details link through the most specific relevant fact, without a direct link from every detail to the central node. The model selects and saves these links with the facts; the database does not add automatic links.
