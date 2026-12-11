# Memory architecture — Neo4j

Date: 2026-12-10; deployment update 2026-12-11  
Status: Neo4j architecture selected; configurable embedding endpoint and confirmed setup approved  
Scope: BL-039 and BL-049  
Related records: [Memory lifecycle](memory-lifecycle.md), [Memory skill requirements and functional design](memory-skill-functional-design.md)

## Decision

Use a local Neo4j Community Edition database on the main computer as the single owner of Memory nodes, links, sources, vectors, and search. Keep the Memory skill and Python scripts as the harness interface. Run one Neo4j DBMS process on the main computer. Let the scripts connect to it over Bolt on the loopback interface. The user approved a configurable embedding endpoint, which can run on a second laptop or use an OpenAI-compatible HTTPS service. The remote endpoint does not move the graph or change the database boundary. The user also approved Neo4j installation after approval of each exact setup plan. [Solution design revision 12](memory-solution-design.md) defines this flow.

This replaces the earlier SQLite proposal. It does not approve implementation. The approved first build remains local to one computer and uses Deep Agents and OpenCode.

## Why Neo4j

| Need | Neo4j | Memgraph |
|---|---|---|
| Nodes and typed links | Native property graph and Cypher queries. | Native property graph and Cypher queries. |
| Vector search | Native vector index in Community Edition. The current index uses approximate search. | Native HNSW vector search for nodes and relationships. |
| Vector search plus link traversal | Start from indexed nodes, then follow graph links in Cypher. | Search and graph traversal can run in one Cypher query. |
| Persistence | Disk-backed database with ACID transactions and transaction logs. | Supports snapshots and write-ahead logs. It also offers an on-disk storage mode. |
| Local use by two harnesses | One local DBMS accepts requests from both clients. Python driver connects to a running database. | One local service accepts requests from both clients. Its Python guide uses the Neo4j driver. |
| Main cost | Install and keep one local DBMS running. Manage its credentials and backups. | Install and keep one local DBMS running. Plan for its memory use and check its on-disk mode for this workload. |

Choose Neo4j because Memory needs durable user facts and graph traversal, while this one-user workload has no measured need for Memgraph's high-speed, memory-focused design. Neo4j provides the needed graph and vector features in Community Edition. This is a fit decision, not a claim that Neo4j is faster. Benchmark both if measured search time later fails the target.

### Evidence

- [Neo4j vector indexes](https://neo4j.com/docs/cypher-manual/current/indexes/search-indexes/vector-indexes/) are available in Community Edition. They use approximate nearest-neighbour search. The design must check the index and result quality for the chosen embedding model.
- [Neo4j transactions](https://neo4j.com/docs/operations-manual/current/database-internals/) provide ACID transactions and use a write-ahead transaction log.
- [Neo4j Python driver setup](https://neo4j.com/docs/python-manual/current/install/) requires a running Neo4j instance. The guide lists a local Docker instance as one option.
- [Memgraph vector search](https://memgraph.com/vector-search) uses HNSW and supports a combined vector search and graph query. Its [installation guide](https://memgraph.com/docs/getting-started/install-memgraph) lists 16 GB RAM as recommended hardware. This is a vendor recommendation, not a measured requirement for our small personal-memory workload.
- [Memgraph storage](https://memgraph.com/docs/fundamentals/storage-memory-usage) documents on-disk storage, snapshots, and write-ahead logs. Memgraph remains a valid alternative if later measurements show that Neo4j does not meet the required search time.

No workload benchmark has run. The design makes no performance claim for either database.

## Boundaries

| Part | Owns |
|---|---|
| Memory skill | Per-message search instructions, context rules, user controls, and the memory proposal format. |
| Deep Agents harness instructions | Pass exposed messages and source IDs to the same independent skill. |
| OpenCode harness instructions | Pass exposed messages and source IDs to the same independent skill. |
| Memory Python client | Input checks, vector provider call, Neo4j query calls, safe results, and user commands. It does not own or duplicate graph rules. |
| Neo4j Community DBMS | Durable nodes, links, source references, vectors, indexes, graph traversal, and atomic writes. |
| Harness model | Proposes candidate nodes and links. It does not choose source access, retention, or deletion policy. |

The Python client is the only owner of Memory query rules. Harness instructions call its commands; they do not send Cypher or duplicate validation rules.

## Data flow

```mermaid
flowchart LR
    U[User message] --> H[Deep Agents or OpenCode harness]
    H --> S[Memory skill instructions]
    S --> P[Memory Python client]
    P -->|vector search, graph walk, save, find, edit, delete| N[(Local Neo4j Community DBMS)]
    N --> P
    P -->|ranked nodes and source IDs| S
    S --> H
    H --> M[Harness model]
    M -->|reply and proposed memory changes| H
    H --> P
```

1. Before a reply, the harness calls the Memory client with the message and source details.
2. The client gets a query vector from the selected embedding provider and asks Neo4j for the closest starting nodes.
3. A Cypher query follows all relationship types in both directions to the requested depth. The default depth is unlimited. The client removes duplicate node IDs from the result.
4. The skill compacts large results and keeps source node IDs, dates, current state, and relation details.
5. The harness model writes its reply and may propose memory changes.
6. The client checks the proposal and writes accepted nodes, vectors, sources, and links in one Neo4j transaction.

## Storage and query rules

- Use one `Memory` node label for fact nodes. Store `what`, `who`, `why`, `when_valid`, `learned_at`, `how_known`, confidence, current state, source references, embedding model name, and vector dimensions as properties.
- Store links as directed relationships with one of six types: `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`, or `RELATED_TO`. A new node links to an earlier node. Only `UPDATES` supersedes it.
- Keep source event IDs and deleted-event markers to prevent duplicate capture and replay after deletion. Do not store full messages, full tool results, passwords, tokens, or payment numbers.
- Store the node vector as a float list property. Keep the vector index on that property. Use a stable model and dimension. A model change requires re-embedding and index rebuild.
- Search the closest `K` starting nodes. Keep `K` separate from graph depth. Depth 0 returns the starts; depth 1 follows one link; unlimited depth visits all reachable nodes.
- For graph traversal, follow every relation type in both directions. Track visited node IDs so cycles and multiple paths do not return duplicate nodes.
- Keep the database user-only. Bind Bolt to loopback only. Do not expose a network listener to other hosts. Store database credentials in the operating-system keyring.
- Keep a JSON export for portability and a Neo4j database backup for recovery. Do not copy live database files as a backup.

## Changes from the SQLite proposal

| Area | SQLite proposal | Neo4j decision |
|---|---|---|
| Database owner | Python scripts open a shared SQLite file. | One Neo4j process owns the database; Python scripts connect as clients. |
| Vector search | Add and package a SQLite vector extension or scan vectors. | Use the Neo4j Community vector index. |
| Link traversal | Python or recursive SQL follows link rows. | Cypher follows typed graph relationships. |
| Concurrent harness access | SQLite WAL allows readers beside one writer. | Neo4j accepts client transactions from both harnesses. |
| Setup | One local file. | Install, configure, and run a local DBMS; manage authentication and backups. |

## Files and components

| File or component | Change |
|---|---|
| `docs/iterations/memory-architecture.md` | New architecture decision, alternatives, data flow, and constraints. |
| `docs/iterations/memory-skill-functional-design.md` | Replace SQLite storage contracts with Neo4j node, relationship, vector index, and Python driver contracts. |
| `docs/iterations/memory-lifecycle.md` | Record that the Neo4j decision supersedes the SQLite proposal. Keep earlier approval history. |
| `skills/memory/SKILL.md` | New; instruct every supported harness to search before replies and propose changes after replies. |
| `skills/memory/scripts/memory.py` | New; JSON CLI for search, capture, find, correction, deletion, export, and status. Use the Neo4j Python driver. |
| `skills/memory/scripts/memory_store.py` | New; one owner for Neo4j schema, vector queries, graph traversal, transactions, and source-event replay rules. |
| `skills/memory/references/neo4j-setup.md` | New; install, start, loopback binding, credentials, backup, export, and status checks. |
| Harness instructions | Call the same independent skill and report missing message/source fields. No plugin or adapter is built. |

No public database endpoint, cloud database, cross-device graph sync, separate vector database, or database-specific code in adapters is in scope. The local Neo4j DBMS accepts connections from the same computer only. The configured embedding endpoint is the only approved remote service in this design. A private Ollama endpoint must use a trusted private network and a firewall that limits access to the Memory computer. Do not expose the local model service to the public internet.

## Risks and limits

- Neo4j is a long-running local service. The user must start it or the harness setup must start it. Searches fail when it is unavailable; the skill must report that it did not use memory.
- Bolt credentials and local DBMS startup need safe setup. Bind only to loopback and do not put credentials in command arguments or logs.
- Vector search is approximate. Measure whether its starting nodes are useful for the chosen model.
- Unlimited traversal can touch most of the graph when links form one large connected component. A starting-node limit and compaction control context size, but they do not make a full graph walk free.
- The target search time and expected node count are not yet set. Set them and benchmark with representative data before claiming performance.
- App-specific event fields and automatic call hooks still need a live check in Deep Agents and OpenCode.

## Deployment update — 2026-12-11

The user approved BL-039 scope 10 as APR-MEM-BL-006. Keep Neo4j on the main computer and keep its Bolt port on loopback. Allow the embedding endpoint to use a configurable address and model. The user can run Ollama on a second laptop over a private network or choose an OpenAI-compatible HTTPS endpoint. Ollama's local API has no authentication, so restrict the private endpoint with a firewall and do not expose it to the public internet. Neo4j and required Python packages can be installed only after the user approves the exact setup plan. This does not add database sharing, graph sync, or other remote services.

## Next stage

Use this architecture with [solution design revision 12](memory-solution-design.md). Plan revision 4 and the review fixes authorise the independent skill implementation. Confirm the exact setup plan before installation. Check both harnesses separately; do not build adapter hooks. This architecture decision does not approve coding or live event access.

**Current implementation state — 2026-12-11:** Approved local code and review corrections are in a separate feature checkout. No live installation, database, or harness acceptance is claimed. The lifecycle records checks and delivery status.
