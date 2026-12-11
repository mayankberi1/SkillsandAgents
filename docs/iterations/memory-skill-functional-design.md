# Memory skill requirements and functional design — BL-039 and BL-049

Date: 2026-12-10  
Status: proposal for user review  
Related record: [Memory lifecycle](memory-lifecycle.md)

**Superseded draft:** Do not use this proposal for implementation. Its interfaces and flow predate approved BL-039 scope 10 and the current design. Use [BL-039 requirements revision 10](memory-requirements.md) and [solution design revision 12](memory-solution-design.md).

## Goal

Give each supported harness a memory skill that it calls for every user message. The skill finds useful saved facts, adds their connected facts, and gives the result to the reply model. After the reply, the model can suggest new facts or changes. Python scripts use a local Neo4j Community database to save and search the records.

## Confirmed decisions

- Use a separate Memory skill with instructions for the harness.
- Require the harness to call the skill for every user message.
- Use Python scripts that ship with the skill to read and write memory.
- Use one local Neo4j Community database. Provide a readable export and database backup path.
- Store facts as nodes, vectors with nodes, and typed links between nodes.
- Search vectors for starting nodes, then follow every link type in both directions.
- Use a depth setting. The default is unlimited; a number limits the number of links followed.
- Compact the retrieved context when needed. Keep node IDs and source details in the compact result.
- The model proposes changes. The Memory scripts check and save them.

## Requirements

| ID | Required result | Acceptance check |
|---|---|---|
| MEM-07 | Run memory search for every user message in each supported harness. | Send a normal message and confirm the harness calls search before it asks the reply model to answer. |
| MEM-08 | Search for close nodes, then follow all link types in both directions to the selected depth. | Use a graph with several link types and directions. Confirm each reachable node appears once at the requested depth. |
| MEM-09 | Use unlimited depth by default. Allow a caller to set a finite depth. | Omit depth and confirm all reachable nodes appear. Set depth to 1 and confirm only direct neighbours appear. |
| MEM-10 | Compact large results without losing source node IDs, dates, current status, or links that explain changes. | Compact repeated, changed, and conflicting facts. Check that each statement points to its source nodes. |
| MEM-11 | Let the model suggest a new node, vector, and links after it reads the message and retrieved context. | Submit a message with a durable fact and inspect the accepted node and its links. |
| MEM-12 | Keep temporary messages and unsupported guesses out of saved memory. Preserve the message source for each saved fact. | Submit a question, a short-lived detail, and a direct fact. Confirm only the selected durable fact is saved with its source. |
| MEM-13 | Keep fact history when a new node changes an old node. | Save a changed fact. Confirm both nodes remain and search marks the new fact as current. |
| MEM-14 | Avoid duplicate nodes when a harness repeats the same event. Do not restore a deleted node from an old event. | Submit one event twice, then delete its fact and replay the event. Confirm no duplicate or restored fact appears. |
| MEM-15 | Let the user find, correct, and delete saved facts. | Exercise each action through the skill and confirm the database reflects the result. |
| MEM-16 | Keep full messages and full tool results out of long-term storage. Keep source IDs or links and the saved fact. | Inspect the database after capture. Confirm it contains no full message or tool result. |

## Scope

This design adds per-message retrieval and graph expansion to the approved first build for Deep Agents and OpenCode. The harness must call the skill. The skill cannot force a harness to call it. Each supported harness needs a small adapter or instruction file that makes the call and passes the current message and source details.

The existing scope remains in force: save selected facts and source links from events the connected app exposes; do not save full messages, full tool results, passwords, tokens, or payment numbers; keep facts until the user deletes them; and do not delete the original source when a Memory fact is deleted.

Keep the database in a user-only local data folder. Bind its Bolt connection to the local computer only. Do not allow access from other computers or sync data in this first build. Keep private data out of logs and command arguments.

## User and model flow

```mermaid
flowchart TD
    A[User sends a message] --> B[Harness calls Memory skill]
    B --> C[Create query vector]
    C --> D[Find close nodes]
    D --> E[Follow all links both ways to chosen depth]
    E --> F{Context needs compaction?}
    F -->|Yes| G[Compact nodes and retain source IDs]
    F -->|No| H[Use retrieved nodes]
    G --> I[Give query and memory context to reply model]
    H --> I
    I --> J[Reply model proposes memory changes]
    J --> K[Python checks sources, fields, duplicates, and links]
    K --> L[Save accepted nodes, vectors, and links]
```

1. Before the reply model answers, the harness calls `search` with the current message and its source details.
2. The search script creates a query vector, finds close nodes, and expands through every link type in both directions. It visits each node once.
3. The script returns the nodes and links. If the result is large, the skill asks the model to compact it. The compact form keeps source node IDs, source references, dates, current status, and changes or conflicts.
4. The reply model receives the message and memory context.
5. The model may return proposed memory changes. The script checks the proposal and saves valid changes after the reply. It does not save every message as a fact.

## Data model

### Memory node

| Field | Meaning |
|---|---|
| `node_id` | Stable unique ID. |
| `what` | One short statement of the fact. |
| `who` | Person or thing that the fact concerns. |
| `why` | Why the system kept the fact, if known. |
| `when_valid` | Time or date range when the fact was true, if known. |
| `learned_at` | Time when Memory learned the fact. |
| `how_known` | Direct statement, source record, or model inference. |
| `confidence` | Model estimate used for review and ranking. |
| `state` | Current, superseded, or deleted. |
| `source_ref` | App, chat, event, and link or locator for the source. |
| `vector` | Numeric representation used for meaning search. Store its model name and size. |

Fields can be empty when the source does not provide the value. Store source references, not full source messages. Keep a minimal deletion marker with the source event ID so replay cannot restore a deleted fact.

### Link

Each link has `from_node_id`, `to_node_id`, `type`, and `created_at`. The type is `derives`, `extends`, or `updates`. A new node links to the previous node it derives from, extends, or updates. Search follows every link in both directions. It must not infer that a link proves the facts are true.

## Python script contract

The skill uses one script entry point. Each request and result uses one JSON object. Message text goes through standard input, not command arguments. Scripts return safe JSON and use a nonzero exit code for an error. Do not log message text, vectors, or source content. The script uses the Neo4j Python driver to connect to the local DBMS. It does not open or edit database files directly.

| Operation | Input | Result |
|---|---|---|
| `search` | Message text, source details, optional `max_depth`, and optional context budget. Omitted depth means unlimited. | Close nodes, expanded links, and node IDs for any compacted statements. |
| `save` | Candidate nodes, links to prior nodes, source details, and vectors. | IDs of accepted, skipped, or rejected changes with a safe reason. |
| `find` | Text or node ID. | Matching nodes, source links, dates, and current state. |
| `correct` | Node ID and corrected fields. | New node linked by `updates`; old node retained as superseded. |
| `delete` | Node ID. | Node and links removed from active search; deletion marker retained for replay protection. |
| `export` | Optional output destination. | Readable JSON export with nodes, links, and source references. |
| `status` | No content. | Connection state, schema version, and readiness. Do not show private node content. |

Save a node, its vector, its source references, and its links in one Neo4j transaction. Use the Neo4j vector index to find starting nodes. All database queries go through the local Bolt connection. Do not silently replace old nodes. The export and backup must preserve links, source references, and deletion markers.

## Depth and graph expansion rules

- Search starts from the closest matching nodes.
- Depth 0 returns only the starting nodes.
- Depth 1 adds every node linked directly to a starting node.
- A finite depth follows every link type for that many steps.
- Unlimited depth returns every node reachable from the starting nodes.
- Follow links in both directions.
- Visit each node once, even when the graph has cycles or several paths to one node.
- Preserve link direction and type in the result.
- When compacting, represent repeated facts once. Keep changes, conflicts, dates, and source node IDs.

## Files and code structures for implementation

| File | Status | Purpose and main structures |
|---|---|---|
| `skills/memory/SKILL.md` | New | Harness instructions; when to search, how to add results to context, how to propose changes, and how to handle user memory commands. |
| `skills/memory/scripts/memory.py` | New | CLI entry point and JSON input/output for `search`, `save`, `find`, `correct`, `delete`, `export`, and `status`. Declare Python version and dependencies in a PEP 723 block. |
| `skills/memory/scripts/memory_store.py` | New | Neo4j node and relationship queries, vector search, graph expansion, transactions, and deletion markers. |
| `skills/memory/references/neo4j-setup.md` | New | Local DBMS setup, loopback access, credentials, backup, export, and readiness checks. |
| `skills/memory/references/harness-setup.md` | New | Per-harness call instructions and known event coverage. |
| `skills/memory/tests/` | New | Tests for node validation, links, depth, cycles, duplicate events, corrections, deletion, and safe output. |
| `docs/iterations/memory-skill-functional-design.md` | New | Requirements and contracts for this design. |
| `docs/iterations/memory-lifecycle.md` | Existing | Record this design decision and link this revision without removing earlier decisions or evidence. |

The embedding model and starting-node count remain open. The design requires one stable embedding model and vector size. A model change needs new vectors and an index update; vectors from different models must not be compared. Neo4j's vector search is approximate, so test search quality with the selected model.

## Errors and recovery

- If the database is missing or unreadable, return a clear error. Do not report an empty memory as a successful search.
- If a vector cannot be created, report that search is incomplete. Do not silently use a different vector model.
- If one source reference is unavailable, return the fact and mark its source link unavailable.
- If a proposed link names a missing node or an unsupported type, reject that proposal and report a safe reason.
- If a write fails, roll back the whole node and link change. Do not leave a node without its required vector or source reference.
- If the harness cannot call the skill before the reply, report the gap during setup. Do not claim that every message uses memory.

## Open decisions

1. Which embedding model should create query and node vectors? The reply model should not invent raw vector values. A dedicated embedding model should create them.
2. Should the harness save a new fact automatically when the model passes checks, or ask the user to approve each proposed fact? The earlier Memory scope allows selected facts, but this chat has not set the confirmation rule.
3. How should compaction fit the harness context budget? The script contract accepts a budget, but the default value needs a harness-specific check.
4. Which harness adapters will call the skill before every reply? The first approved set is Deep Agents and OpenCode. Their event fields and call hooks still need a live check.

## Stage boundary

This file records the requirements and functional design proposal. It does not add the skill, scripts, database, or harness adapters. Do not start implementation until the user accepts this design and resolves the open decisions that affect it.
