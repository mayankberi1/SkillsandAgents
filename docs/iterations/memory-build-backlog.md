# Memory system build backlog — revision 244

Date: 2026-12-11  
Status: approved as EP-05 scope updates under queue revision 26  
Epic: EP-05 Memory, approved scope revision 10  
Architecture: Neo4j Community, selected at the user's request in [memory-architecture.md](memory-architecture.md)

## Goal

Build a local memory system that captures selected facts from Deep Agents and OpenCode, keeps sources and history, and gives each reply relevant facts and connected context.

## Approved backlog decision

Keep the existing five Memory feature IDs and their approved order. The user approved BL-039 scope 10 and BL-049 scope 3 on 2026-12-11. Keep BL-051 scope 1, BL-050 scope 2, and BL-048 scope 3 at their approved scopes. Queue revision 26 preserves the approved order. The user then required OS-independent skill behavior. Requirements revision 10 and solution design revision 12 record this direction and were approved. Plan revision 4 and the subsequent review fixes are approved; BL-039 is under review. Ubuntu-only iteration plan revision 3 is superseded. Local implementation is authorised; installation and live acceptance need their own exact setup plan.

| Rank | Feature | Approved scope | Depends on |
|---:|---|---|---|
| 1 | **BL-039 · scope 10 — Store memory as nodes and connections** | Store selected facts as nodes in local Neo4j Community. Store each vector, source reference, time, current state, and six typed links: `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`, and `RELATED_TO`. Add a Memory skill and one Python client. Capture current events that Deep Agents and OpenCode expose, including delegated work where the app provides it. Let the user find, correct, and delete facts across both apps. Let the user configure the embedding service address and model. Install and set up Neo4j and required Python packages only after the user approves the exact plan. Support a private Ollama service on another laptop and an OpenAI-compatible endpoint. Keep API keys in the operating-system keyring. Rebuild all fact vectors safely when the selected model changes. Keep full messages, tool results, credentials, and payment numbers out of long-term storage. Report event coverage and source-link state. | None |
| 2 | **BL-049 · scope 3 — Use relevant memory for every message** | Before each supported harness replies, create a query vector, find close starting nodes, and follow all link types in both directions to the selected depth. Use unlimited depth by default; allow a finite depth. Compact large context and retain node IDs, sources, dates, current state, changes, and conflicts. | BL-039 |
| 3 | **BL-051 · scope 1 — Record assistant actions** | Keep the approved scope: record successful, failed, and skipped assistant actions. Link each action to its request, affected records, and result. | BL-039 |
| 4 | **BL-050 · scope 2 — Track changes and relationships** | Keep the approved scope: show later changes, supporting records, conflicts, current state, and history without losing earlier evidence. | BL-039 |
| 5 | **BL-048 · scope 3 — Capture connected sources in full** | Keep the approved scope: add past and new records from connected sources, report coverage and gaps, and select the first source in its own discovery stage. | BL-039 |

The approved queue order matches this sequence. The user approved the graph, vector, capture, configurable embedding endpoint and model, safe model changes, six link types, and confirmed Neo4j setup in BL-039 scope 10. BL-049 scope 3 sets the per-message trigger, graph depth, and context compaction details. During a full turn, search runs first and the harness adds its result to the model context. The model uses nodes from that search when it proposes links for new facts; it does not search again. After the model prepares its reply, one `save_nodes` call stores supported facts and links in one transaction before the harness returns that reply. BL-039 delivers capture first; BL-049 then adds search and context. Both are needed for the full turn. The other three feature scopes remain unchanged.

## Delivery slices

These are implementation slices under the existing feature IDs. They do not create new backlog IDs or change the approved queue.

### BL-039 — shared graph and capture

| Slice | Result | Acceptance check |
|---|---|---|
| 039-A · Local store | Present a Neo4j install plan and wait for approval. After approval, install and start the local DBMS, connect on loopback, create the node, six link types, source, event, and vector index schema, and keep the DBMS credential in the operating-system keyring. | Check that no action runs before approval. After approval, check install, startup, schema, keyring, and local-only access. Save and read a generated node, vector, source, and each link type. Confirm that only `UPDATES` supersedes an earlier node. |
| 039-B · Memory commands | Add `save`, `find`, `correct`, `delete`, `export`, and `status` operations. Keep event IDs and deletion markers so replay cannot duplicate or restore deleted facts. | Exercise each operation on generated data. Repeat an event and replay a deleted event. Confirm no duplicate or restored fact. |
| 039-C · Deep Agents use | Add harness instructions that call the Memory skill for each user message and each delegated message the harness exposes. The harness model proposes facts and links. Python checks proposals before storage. | Check that the instructions pass the message and available source reference to the skill. Note which delegated messages the harness does not pass. |
| 039-D · OpenCode use | Add the same independent Memory skill and harness instructions to OpenCode. Do not build a server plugin or package adapter. | Check that OpenCode instructions call the skill for each user message and pass available source references. |
| 039-E · Cross-harness controls | Find, correct, and delete a fact saved by either harness from the other harness. Keep original source content in its app. | Save in Deep Agents, find and correct in OpenCode, verify in Deep Agents, then delete and confirm both apps return no active fact. |
| 039-F · Embedding endpoint and model | Let the user set an OpenAI-compatible service base address and model name. Allow a private Ollama service on a second laptop or another compatible endpoint. Keep API keys in the operating-system keyring. Keep one model active and rebuild vectors before switching to a new model. | Use a private Ollama endpoint and a test compatible endpoint. Change models, verify all facts re-embed before search switches, then cause a failed rebuild and check that the prior model remains active. |

### BL-049 — search and context

| Slice | Result | Acceptance check |
|---|---|---|
| 049-A · Per-message trigger | Make both supported harnesses call memory search before every reply. | Send one message in each harness and confirm search runs before the reply model. Report when a harness cannot call Memory. |
| 049-B · Vector seeds | Create a query vector and return the configured number of closest current nodes with scores and source details. | Search with generated vectors. Check the returned node IDs and scores against the selected vector model. |
| 049-C · Graph expansion | Follow all relation types in both directions. Default to unlimited depth. Support depth 0, finite depth, and unlimited depth. Visit each node once. | Use a graph with cycles, multiple paths, and each relation type. Check exact node sets at each depth. |
| 049-D · Context compaction | Compact large result sets while preserving source node IDs, dates, current state, updates, and conflicts. | Compact generated repeated, changed, and conflicting facts. Trace every compact statement to its source nodes. |
| 049-E · Retrieval failure behavior | Report missing database, unavailable embedding provider, or failed search without claiming that memory was used. | Cause each failure and confirm the reply path receives a clear status and no invented memory results. |

BL-051, BL-050, and BL-048 need their own requirements and design stages after their dependencies are complete. The approved feature order stays in force.

## Open choices for requirements and solution design

| Choice | Suggested default | Why it needs a decision |
|---|---|---|
| Embedding model | Let the user configure an OpenAI-compatible base address and model. Start with a local Qwen embedding model on the second laptop (recommended). | User has approved a configurable endpoint and model. The first endpoint/model remains for solution design. A remote API receives the fact text; a private Ollama endpoint keeps it on the user's devices. |
| Save confirmation | Save model-selected facts automatically after source and safety checks. Let the user find, correct, and delete them. | Approved on 2026-12-10. An update link marks the earlier node superseded automatically; retain it for history. |
| Starting-node count | Use a configurable top-K value separate from graph depth. | The exact default K remains for solution design. Unlimited expansion from each start can retrieve most of the graph. |
| Context budget | Use a harness-specific context limit and compact to it. | The exact limit varies by model and harness and remains for solution design. |
| Neo4j version and start/stop | Pin one supported Community version. Keep its service on loopback. | Choose the exact version and start/stop steps in solution design. The skill must report when the DBMS is unavailable. |
| Credentials | Store the Neo4j password in the operating-system keyring. | Approved as the default on 2026-12-10. Define setup and recovery in solution design. |
| Harness trigger | Use one independent skill. Each harness's instructions call it for every user message. Include delegated messages only when the harness passes them to the model. | The user clarified this approach on 2026-12-11. Do not add framework adapters or app plug-ins. |

The user approved the capture and depth defaults on 2026-12-10 and approved BL-039 scope 10 as APR-MEM-BL-006 on 2026-12-11. The user approved solution design revision 7 as APR-MEM-SD-007 and iteration plan revision 2 as APR-MEM-PLAN-001. The user later clarified that BL-039 uses an independent skill and Python scripts, without app plug-ins or LangChain code. The user approved requirements revision 9 and solution design revision 11, then required OS-independent skill behavior. Requirements revision 10 and solution design revision 12 are approved; BL-039 local implementation is under review. Neo4j setup still requires approval of the exact platform-specific plan. The first embedding model, top-K value, and context limit belong to BL-049.

## Evidence and limits

- Each harness must provide the message text and available source reference to the skill. The independent skill cannot read events that the harness does not pass to it.
- The first implementation does not use Deep Agents or OpenCode event hooks. Their native event APIs do not change the skill contract.
- Neo4j documents Community vector indexes and Cypher vector search. Its vector search uses approximate nearest neighbours. [Neo4j vector indexes](https://neo4j.com/docs/cypher-manual/current/indexes/search-indexes/vector-indexes/), [Neo4j SEARCH](https://neo4j.com/docs/cypher-manual/current/clauses/search/)
- This repository has empty `tools/memory.py` and `tools/mcp_server.py` files. No Memory implementation or caller exists to reuse. No live app event, database, model, or cross-harness flow has been tested.

## Approval

The user approved BL-039 scope 7, BL-049 scope 3, the delivery slices, and the listed defaults as **APR-MEM-BL-002** on 2026-12-10. This set EP-05 to scope revision 7 and queue revision 23. On 2026-12-11, the user approved BL-039 scope 8 as **APR-MEM-BL-003**, scope 9 as **APR-MEM-BL-004**, and confirmed setup as **APR-MEM-BL-006**. Queue revision 26 keeps the existing ranks and order. These approvals do not permit implementation, live app integration, or live data access.
