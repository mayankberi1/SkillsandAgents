# Memory solution design — BL-039 scope 10

Date: 2026-12-11  
Revision: 20
Backlog: revision 245; approved queue revision 26  
Requirements: [BL-039 revision 18](memory-requirements.md), user direction recorded 2026-12-12
Status: revision 20 supports multiple parents and fact-only content

## Purpose

Define the full prompt flow. BL-049 searches and returns context before the answer model responds. BL-039 saves new or changed facts after the model reads that context and before it returns the final answer.

## Main choices

| Part | Design |
|---|---|
| Graph store | Neo4j Community on the main computer. Bolt listens on loopback. |
| Embeddings | Configurable URL and model. Setup asks the user to choose. Support OpenAI-compatible `/v1/embeddings`. |
| First model | No fixed default. Recommend Qwen3-Embedding-0.6B with Ollama on the second laptop for local use. OpenAI `text-embedding-3-small` is a hosted option. |
| Skill count | Use one Memory skill. Its instructions cover fact extraction, relation proposals, storage, and link saving. |
| Operating systems | Use the same skill commands on Windows, macOS, and Linux. Setup uses each host's supported install, path, service, and keyring methods. |
| Harness trigger | The user adds one short instruction to each harness. It calls the independent Memory skill for each user message. Do not add app plug-ins or framework adapters. |
| Turn order | Search and return related memory first. The model uses that context to prepare its reply. Then it saves supported new or changed facts and links before it returns the final reply. |
| Fact selection | The harness model follows the skill and creates fact proposals. Python checks and stores them; it does not call a chat model. |
| Save order | The model proposes facts and links together. One `save_nodes` call saves both in one Neo4j transaction. |
| Model link choices | Use `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`. |
| Update link | Save `UPDATES` and mark the earlier fact superseded in one transaction. Other link types do not change node status. |
| Model change | Build and check a new vector set. Keep the current set active until the new one is ready. |

Qwen's Ollama download is 639 MB. OpenAI lists `text-embedding-3-small` at USD 0.02 per million input tokens. Benchmarks do not show which model will work best for this user's facts. [Qwen model](https://ollama.com/library/qwen3-embedding:0.6b), [OpenAI embeddings](https://developers.openai.com/api/docs/guides/embeddings).

## Parts and flow

Before this ordinary-turn flow saves facts, complete the [profile-first instructions](../../skills/memory/references/user-profile.md). On an empty database, save and confirm the profile before the ordinary fact batch.

```mermaid
sequenceDiagram
    participant U as User
    participant H as Harness model
    participant P as Memory Python commands
    participant E as Embedding service
    participant G as Neo4j
    U->>H: User prompt
    H->>P: search_context(query, limit, depth, min_score)
    P->>E: Create query vector
    E-->>P: Query vector
    P->>G: Find seeds; follow parents and children separately
    G-->>P: Nodes and sources
    P-->>H: Context and related node records
    H->>H: Prepare reply using prompt and memory context
    H->>P: save_nodes(facts, relations, source, event ID)
    P->>E: Embed accepted fact fields
    E-->>P: Fact vectors
    P->>G: Save micro facts, parent references, vectors, sources, event marker, and relations together
    G-->>P: Fact IDs and saved relations
    H-->>U: Final reply
```

1. The harness passes the new prompt and available source reference to `search_context` before the reply model answers.
2. The command embeds the safe query and selects active vector matches using the optional score threshold. It follows child and parent references separately to the selected depth, and includes direct semantic endpoints without expanding them. It returns structured context records for model compaction. It returns the context and the related node records, including node IDs and source references. BL-049 owns these search settings.
3. The harness gives the original prompt and returned context to the model. The model uses both to prepare its reply. If search fails, it continues without memory and does not claim that it used memory.
4. Before the final reply, the same model selects durable facts supported by the user's prompt and proposes links to suitable earlier nodes from the first search result. It passes both proposals and the source reference to one `save_nodes` call. It does not pass raw prompt text to Python for fact extraction.
5. `save_nodes` accepts `facts`, `relations`, `source`, and `event_id`. Each fact has a unique request-local fact_key and one complete fact claim. Who/what/when/where/why/how guide that text; they are not new fields. Each relation has exactly one of `from_fact_key` (new source) or `to_fact_key` (new target), `relation_with` (the existing node ID from the first search result), `relation_type`, and `evidence`. Example:

```json
{
  "facts": [
    {
      "fact_key": "f1",
      "fact": "The Memory project uses Neo4j Community.",
      "confidence": 0.98,
      "parent_node_ids": [
        "project-id-from-context"
      ]
    }
  ],
  "relations": [],
  "source": {
    "harness": "example",
    "conversation_id": "example-chat"
  },
  "event_id": "example-message:facts"
}
```

6. Python validates fields, unique fact keys, allowed link types, targets, and excluded data. It creates vectors before the database transaction. It then saves fact nodes, vectors, sources, event marker, relations, and any superseded states in one transaction. The transaction commits all of them or none of them.
7. The harness returns the final reply only after Memory finishes the capture step. If there are no supported facts to save or confirm, the model skips the save call.

If embedding or the database transaction fails, report that no facts or relations were saved. Retry the same event ID after a failure. The event marker prevents duplicate writes after a successful commit.

## Harness instructions

The user installs the same independent skill in each harness and adds the text from `references/harness-instructions.md` to that harness's instructions. For each prompt, the instruction first calls `search_context`; the harness adds its result to the model context. After the model prepares its reply, the instruction calls the capture flow before the final reply. The model proposes facts and links together, using node IDs from the first search result. One `save_nodes` call stores both. Run the PEP 723 scripts through `uv` on each OS; do not require a Unix shell or shebang. The Python scripts do not use LangChain and do not call a chat model.

The approved backlog keeps the delivery order: BL-039 builds fact capture and storage first. BL-049 then adds search-before-reply, graph expansion, and context compaction. The complete turn flow requires both features.

Search and capture depend on the harness following this instruction in order. The skill cannot start itself. The build does not install or change Deep Agents or OpenCode plug-ins. If search fails, the model answers without memory. If save fails, report that memory did not update. If a harness does not expose a message or source reference to its model, Memory cannot use that information.

## Neo4j setup

Setup is a direct user action. `plan_setup` detects Windows, macOS, or Linux and checks the host version and CPU type against the selected Neo4j release. It prepares the matching install and service steps. Normal capture does not install or start Neo4j. If the database is missing or stopped, capture reports `database_unavailable` and points to setup. If the host is not supported, setup makes no changes and explains why.

| Function | Parameters | Action |
|---|---|---|
| `plan_setup()` | None | Check the OS and version, CPU type, Java, existing Neo4j service and data, install source, paths, permissions, and OS keyring. Select an official method for the host: Linux package or archive, macOS archive or supported package manager, or Windows archive and service. Return a plan ID, digest, exact actions, sources, versions, packages, network changes, service account, paths, and credential steps. Make no changes. |
| `apply_setup(plan_id, approved_plan_digest)` | The ID and digest from the displayed plan. Call only after the user explicitly approves that plan. | Recheck the host, plan, and digest. If any action changed, stop and show a new plan. Otherwise install Neo4j Community and the listed Python packages using the selected OS method, bind Bolt to loopback, store the database password in the native OS keyring, start the service with least privilege, create the Memory schema, and check the connection. Stop on failure and report completed actions. |

The skill shows the plan in plain language and asks for approval before calling `apply_setup`. Approval applies only to the displayed plan. Do not overwrite, upgrade, remove, or change an existing database without a separate plan and approval. Do not run a Windows service as `LocalSystem`. If the OS, version, keyring, or required permission is unsupported or missing, make no changes and give the user the next step.

The setup check uses only Python's standard library. The approved plan lists pinned Python packages; `uv` installs them only during the confirmed apply step. The package list is also declared in each script's PEP 723 block. Setup must not install packages when Python imports a script. Do not install Ollama or another embedding service on the second laptop; the user sets up that service separately. Use the same command interface on each OS. Only path lookup, keyring access, and setup steps may vary by OS.

The setup plan must name the official source and exact release for the detected OS. Neo4j documents installation on Linux, macOS, and Windows, with OS-specific package or archive methods. See the [Neo4j installation guide](https://neo4j.com/docs/operations-manual/current/installation/), [macOS installation](https://neo4j.com/docs/operations-manual/current/installation/osx/), and [Windows installation](https://neo4j.com/docs/operations-manual/current/installation/windows/).

Never place the Neo4j password in command arguments, chat, or logs. Use a hidden prompt or a protected input channel supported by the chosen install method. Do not pass the password as a command-line option.

## Embedding configuration

Save non-secret settings in a user-only config file:

```json
{
  "embedding": {
    "base_url": "http://192.168.1.25:11434/v1",
    "model": "qwen3-embedding:0.6b",
    "api_key_ref": "memory-embedding"
  }
}
```

Use the standard per-user config and data directories: `%APPDATA%\Memory` and `%LOCALAPPDATA%\Memory` on Windows, `~/Library/Application Support/Memory` on macOS, and `$XDG_CONFIG_HOME/memory` / `$XDG_DATA_HOME/memory` on Linux, defaulting to `~/.config/memory` and `~/.local/share/memory`. Store API keys in the native OS keyring, never in config, arguments, or logs. Python `keyring` uses Windows Credential Locker, macOS Keychain, and Linux Secret Service or KWallet. If no secure Linux backend is available, report `storage_unavailable`; do not use a plain-text backend. See the [Python keyring backends](https://keyring.readthedocs.io/en/latest/). Ollama on a second laptop needs no key. The client adds `/embeddings` to the base URL.

Send `model`, `input`, and `encoding_format: "float"`. Reject empty, non-finite, or wrong-size vectors and an unexpected model name. Use this same fact text for indexing and queries:

```text
{fact}
```

Record the text-template version with each vector set. Rebuild vectors when the endpoint, model, vector size, or template changes.

Commands: `config set-embedding`, `config set-embedding-key`, `status`, and `reembed`. Status never shows keys. Re-embedding creates a new set, checks all active facts and its index, then switches to it. On failure, keep the old set active.

## Neo4j records

| Record | Stored fields |
|---|---|
| `Memory` node | `node_id` (text); `fact` (complete claim text); `created_on` (UTC time); `status` (`active`, `superseded`, `deleted`); active `vector` (list of floats); `confidence` (0–1); no dedicated five-question fields on new nodes. |
| `SourceRef` node | `source_ref`, harness, conversation ID, optional source link, event time, and availability. It stores the memory node ID that it describes. |
| Fact relation | A graph link from one `Memory` node to another. Its target is `relation_with`; its type is one of the five listed above. Store a link ID, creation time, and short evidence. One node can have several links. |
| `CaptureEvent` marker | Harness, event ID, status, and creation time. Unique on `(harness, event_id)`. This is an internal replay marker, not a memory. Keep a minimal marker after deletion. |
| `LinkEvent` marker | Harness, event ID, link IDs, status, and creation time. Unique on `(harness, event_id)` separately from capture. Retained after deletion and included in export for replay protection. |
| `EmbeddingGeneration` record | Model, endpoint, vector size, template version, vector and index names, state, and creation time. Never store API keys. This record supports safe model changes. |

The model returns a concise `fact` and the five detail fields. It leaves unsupported details empty. `confidence` is the model's estimate that the fact follows from the message. Python creates `node_id`, `created_on`, `source_ref`, and the vector. `when` describes the fact; `event_time` describes the source message.

Links can point from new to existing, or existing to new. Request-local fact keys distinguish new facts from saved node IDs. `SUPPORTS` means the new fact supports the earlier fact. `CONTRADICTS` means they conflict; keep both active. Only `UPDATES` supersedes the actual link target, regardless of when its node was stored. Hierarchy traversal uses parent references; semantic link direction does not define parenthood.

In normal results, show the user's fields: node ID, fact, created time, status, relation targets and types, vector, and source reference. Store each generation's vector with its own index. Do not compare vectors from different generations. Neo4j documents vector indexes in Community Edition. [Neo4j vector indexes](https://neo4j.com/docs/cypher-manual/current/indexes/search-indexes/vector-indexes/).

`CaptureEvent` records which message event Memory processed. It prevents a repeated event from saving the same facts twice. It also prevents a deleted fact from returning when its old message arrives again. Keep it separate because one message can produce several facts, or no facts. It stores no message or fact text.

## Safety and failure rules

- Allow HTTP only for loopback or private network addresses. Require HTTPS for public endpoints. Reject URL credentials, queries, fragments, public DNS results for private host names, and cross-host redirects.
- Do not expose Ollama port `11434` to the public internet. Limit access to the Memory computer with a firewall or private VPN. [Ollama network settings](https://github.com/ollama/ollama/blob/main/docs/faq.mdx).
- Keep Neo4j local. Do not log messages, facts, vectors, source contents, or secrets.
- Treat message text and model proposals as untrusted. They cannot change endpoint, retention, or deletion rules.
- If the keyring or active embedding service is unavailable, stop the affected call. Do not use a plain text key file.

## Python command contracts

The skill sends structured values. It does not send `message_text` to Python.

| Function | Parameters | What it does and returns |
|---|---|---|
| `save_nodes` | `facts: list[FactInput]`, `relations: list[RelationInput]`, `source: SourceInput`, `event_id: str`. `FactInput` proposals use fact_key, fact, and confidence. `RelationInput` has two fact keys for a same-request link, or one fact key and `relation_with` for a saved node, `relation_type`, and `evidence`. `SourceInput` has `harness`, `conversation_id`, optional `source_uri`, and optional `event_time`. | Checks inputs, creates vectors, then saves fact nodes, source links, event marker, relations, and `UPDATES` status changes in one database transaction. Any database write failure rolls back all of them. Returns the fact-key to node-ID map, created/reused and skipped-self-link counts, or event duplicate status. Does not accept the full message. |
| `link_nodes` | `relations: list[ExistingRelationInput]`, `harness: str`, `event_id: str`. Each relation has `from_node_id`, `to_node_id`, `relation_type`, and optional `evidence`. | Validates saved endpoints and commits the requested link batch, update target states, and replay marker atomically. Reuses exact existing links and rejects reverse copies of the same type. Returns link IDs, created/reused counts, or duplicate status. Creates no memories or vectors. |
| `search_context` | `query_vector`, `limit`, `generation`, optional `graph_depth`, optional `min_score`. CLI takes query text and creates one vector. | Returns unique seed/outgoing/incoming records with sources and origin roles. Separate outgoing/incoming traversals never change direction. No depth means unlimited; min_score filters only seeds. No vector arrays or automatic summarization. |
| `configure_embedding` | `base_url: str`, `model: str`. | Checks and saves the endpoint and model. Returns whether vectors need rebuild. |
| `set_embedding_key` | No parameters; prompts for a hidden key. | Saves the key in the OS keyring and returns success or a safe error. |
| `reembed` | `base_url: str`, `model: str`. | Creates and checks vectors for the new model. Switches the active vector only when all checks pass. Returns progress. |
| `status` | No parameters. | Returns active model, vector size, and service state. Never returns the key. |
| `set_source_status` | `source_ref: str`, `availability: available or unavailable`. | Updates source availability. |
| `find` | `query: str`, `limit: int = 10`. | Finds saved facts by vector and returns facts with source references. |
| `correct` | `node_id: str`, `fact: FactInput`, `source: SourceInput`, `event_id: str`. | Saves a new node and an `UPDATES` link. Marks the old node superseded. |
| `delete` | `node_id: str`. | Removes the fact from active results and keeps the replay marker. |
| `export` | `destination: str`. | Writes readable fact nodes, links, sources, and replay markers to the chosen destination. |

The harness calls `search_context` before the reply model answers. The model receives the returned context and related node records with the prompt. After it prepares a reply, it passes structured fact and relation proposals to `save_nodes`; Python does not infer them. It returns the final reply after that call succeeds.

The one Memory skill owns extraction and link instructions. `memory.py` exposes the Python functions as commands. `memory_store.py` owns Neo4j rules and transactions. `embedding_client.py` owns endpoint checks, requests, and vector checks. Harness instructions call the skill and its commands; there is no app adapter.

## Files after design approval

- `skills/memory/SKILL.md` — capture instructions and proposal format.
- `skills/memory/scripts/memory.py`, `memory_store.py`, `embedding_client.py` — command, graph, and embedding logic.
- `skills/memory/scripts/neo4j_setup.py` — setup plan and confirmed apply actions.
- `skills/memory/references/harness-instructions.md` — text for each harness to call the skill on every user message.
- `skills/memory/references/setup.md` — install, network, backup, recovery, and model setup.

Python scripts will use the required PEP 723 package block. Pin only the packages needed for Neo4j and the OS keyring. The design does not approve implementation, installation, or live app access.

## Review

**Initial review of revision 1:** The main chat checked the earlier design against BL-039 scope 10, requirements revision 8, and approved BL-049 scope 3. This was not an independent review. Later revisions record the user's changes.

**Approval APR-MEM-BL-005 — 2026-12-11:** The user approved solution design revision 6. That approval preceded the setup scope change and does not approve implementation.

**Approval APR-MEM-BL-006 — 2026-12-11:** The user approved BL-039 scope 10 and requirements revision 7, including setup after approval of each exact plan. This permits solution design only.

**Approval APR-MEM-SD-007 — 2026-12-11:** The user approved solution design revision 7. This permits iteration planning only. It does not approve implementation, installation, or live app access.

**User clarification — 2026-12-11:** The user clarified that the deliverable is an independent skill and Python scripts. The harness model calls the skill using harness instructions. Do not add LangChain code or an OpenCode plug-in. This revision removes both adapters and their dependencies. It does not change the approved fact, graph, embedding, or setup requirements.

**Superseded review note:** Solution design revision 8 awaited review. The user then clarified the full prompt flow. Revision 9 replaced it.

**User clarification — 2026-12-11:** Before the model answers a prompt, the harness must search Memory and provide related nodes as context. After the model uses that context, it must save supported new or changed facts before it returns the final reply. This uses approved BL-049 scope 3 for search and context. It does not add app plug-ins or framework code.

**User clarification — 2026-12-11:** The initial prompt search already returns the related nodes. Reuse those node IDs when the model proposes links for new facts; do not run a second related-node search during the same turn.

**User clarification — 2026-12-11:** Save the new facts and their relations at the same time with the same `save_nodes` function.

**Approval APR-MEM-SD-008 — 2026-12-11:** The user approved solution design revision 11. An iteration plan based on it later proposed Ubuntu-only setup support. The user rejected that limit. Revision 12 now defines the same skill commands with platform-specific setup for Windows, macOS, and Linux.

**User direction — 2026-12-11:** The user said the skill must work independently of the operating system. This revision keeps the skill command interface the same and uses platform-specific setup paths for Windows, macOS, and Linux.

**Review:** The main chat checked revision 12 against candidate BL-039 requirements revision 10 and approved BL-049 scope 3. Neo4j and Python keyring document support for these OS families. This was not an independent review. `git diff --check` passed. Solution design revision 12 awaits user review. Approval permits a new iteration plan only.

## Approved review fixes — 2026-12-11

The user approved the review corrections. The command input and independent-skill boundary remain unchanged, except that `correct` now takes the same JSON payload as save, one fact, no supplied relations, the real source and event ID, and `node_id` for its target. Keep private content out of arguments.

Each embedding generation uses a separate `vector_gen_<id>` property on `Memory` with its own vector index. Find exposes the selected property as `vector`. `EmbeddingGeneration` stores profile fields; `MemoryState.active_generation` is the sole active-profile owner. A graph revision and one locked state node serialize saves and detect a graph change during rebuild. Rebuild includes active and superseded facts. Old vectors remain intact until the new profile commits. Config changes remain pending.

Setup recreates its complete plan for apply and compares the digest, including scripts, artifacts and host state, before it changes anything. It uses the official Neo4j archive and a private Temurin JDK 21 with approved versions and checksums. The plan names these system needs. The standard-library planner uses `setup_runtime.py` in the approved package environment for native keyring and database steps. Keyring failure after package bootstrap reports those completed actions. It does not claim no files changed after apply began. `uv` is the entry prerequisite.

Setup binds Bolt to loopback and disables HTTP/HTTPS. It changes the initial password over Bolt with parameters, using hidden input and no secret arguments or environment values. Windows service setup uses LocalService before start; Linux/macOS use the desktop user. Failed initialization attempts to stop the service. No live install has verified these paths.

Deletion removes fact content, vectors, source links, and relations while retaining minimal node/event markers. Export uses private files and refuses overwrite by default. A lost commit acknowledgement has an unknown outcome; retry the same event ID instead of claiming that nothing was saved.

## Approved relation extension — 2026-12-12

`RelationInput(from_fact_key="", relation_with="", relation_type="", evidence="", to_fact_key="")` retains old positional/new-to-existing inputs and adds the reverse direction. Exactly one fact key must identify a fact in this capture. A new/existing pair appears at most once per request, including reverse copies. Fields and pairs validate before embedding. The existing transaction validates the existing node, creates all facts, resolves the selected source/target, and stores only the supplied directed relations. The common relation writer applies `UPDATES` to its actual target. A confirmed failure rolls back memories, sources, links, marker, and state changes; an unknown commit result still requires the same event ID on retry.

`ExistingRelationInput(from_node_id, to_node_id, relation_type, evidence="")` supports `link_nodes(relations, harness, event_id)`. Both endpoints must already exist and be non-deleted. The function locks the same Memory state, checks the separate `LinkEvent` marker, checks existing edges, and writes its batch using the same relation writer as capture. Exact existing links are reused without replacing evidence. Reverse same-type copies are rejected. The link batch and `LinkEvent` commit together. Replay returns the saved IDs without recreating deleted links. Link events are unique on `(harness, event_id)` separately from capture events.

`memory.py link_nodes` takes a JSON object with only `relations`, `harness`, and `event_id`. No embedding configuration or model call is needed. `find` returns adjacent links from either direction with both stored endpoints. Export includes `link_markers` so later-link replay records are preserved. This command is for later discovery; it does not split the initial save into two stages.

Changed owners: `memory_store.py` — relation inputs/validators, shared `_save_relation`, capture and later-link transactions, schema, find, and export; `memory.py` — strict link payload/command/parser; skill/harness/setup references — formats and atomicity rules; tests — input, direction, duplicate/replay, rollback, and read/export contracts. No second Cypher owner, graph store, or direct model database path is added.


## Duplicate-memory extension — revision 14

Keep the public save inputs unchanged. `_fact_identity(values)` computes `v1:` plus a SHA-256 value from a JSON list of the six fact fields. Use Unicode NFC and collapsed spaces without changing case or punctuation. Use `fact` for empty `what`. Store the result as `Memory.dedup_key` and add its unique constraint in `ensure_schema`.

Within the existing state lock, `save_nodes` checks the active indexed key and reuses its node. A request-local map also reuses matches inside the same batch. On a miss, load active legacy nodes without keys once for that transaction, order them by creation time and node ID, and use the earliest match. Assign its key in the same transaction. Do not clean up old duplicates. New facts retain the existing create path. Keep original vectors and detail fields on reuse. Add one source per resolved node per event and return all request keys mapped to node IDs. Successful new events return `created`, `reused`, and `skipped_self_links` in addition to `status` and `fact_ids`; event replay keeps its existing result.

Resolve relations after the fact IDs. Skip a resolved self-link, including an update to the same node. `_save_relation` owns exact-edge reuse and reverse-copy rejection for both capture and later links. An `UPDATES` write removes its target's active duplicate key as it sets the superseded state. Deletion already clears all properties other than the ID and deleted state.

The first context result supplies candidates for facts with different wording. The model submits an existing active fact's saved fields only when meaning and details match. One safe explicit `find` supplies candidates if no context result exists. No second search is needed for links. Vector similarity alone never merges nodes. Storage enforces normalized text equality; semantic duplicate detection remains dependent on model and retrieval quality. No new model, database, service, package, or direct database access path is added.


## Error reporting — revision 15

`memory_common.error_result(exception, operation, safe=False)` owns the JSON error contract: `status`, `operation`, `code`, `error`, and `next_step`. Safe Memory/Embedding exceptions retain their existing fixed explanation. Other exceptions map to fixed messages by type and known Neo4j error category. Unknown exceptions keep a safe fallback. Do not serialize raw exception details or causes. JSON syntax errors expose only numeric line/column locations. Fact/link errors add same-event retry guidance without claiming no writes after an uncertain commit.

`CommandParser.error` converts invalid commands/options to a safe input exception; help remains normal. `memory.main` parses inside its error handler and writes errors to standard error with exit 1. `_records` checks list/object input shapes and converts missing or unknown dataclass fields to an input error before embedding/database work. `embedding_client.embed` raises safe errors for HTTP status categories, timeout, connection, or malformed response, without reading error bodies or following redirects. Existing response/vector checks remain intact.

`setup_runtime.main` also uses the shared formatter. Its parent `_runtime` accepts only an allowlisted code from the last JSON error line, replaces the message with fixed text, and otherwise retains a safe program error. `neo4j_setup.main` uses the same formatter while retaining its standard-output JSON and blocked state. `apply_setup` records a fixed failed step alongside completed steps and preserves its stop-on-failure attempt. No automatic recovery, install, credential replacement, or direct model/database path is added. No new runtime package is required; tests use the already pinned Neo4j driver to check actual error types without a database connection.


## Retire RELATED_TO — revision 16

The skill and harness offer five meanings for model proposals. Keep `LINK_TYPES` and saved reads compatible with older RELATED_TO records and inputs; do not add a type-specific rejection rule. `MemoryStore.remove_links(relation_type, node_ids=None)` accepts one required known fact-link type, validates it against the existing storage allowlist, and deletes only those Memory-to-Memory edges under the state lock. It returns `status: removed` and `removed: int` in one transaction. An omitted node list selects all nodes; a list of at least two distinct valid IDs restricts both endpoints with parameterized IDs, without restricting direction. Empty/one-node/invalid lists fail rather than expanding to all nodes. `memory.py remove_links --relation-type TYPE [--node-id A --node-id B]` reuses `cmd_store`; no arbitrary query, source-link deletion, node deletion, or embedding is accepted. Missing or unknown type fails rather than deleting every type. The operation is idempotent and keeps sources, node status, and capture/link event markers. Removing UPDATES does not undo its old state change. Export/read remain faithful to stored links. Model instructions forbid substituting another relation for a loose association.


## Profile-first instructions — revision 17

The skill and harness run `references/user-profile.md` after setup and before ordinary capture. Use available saved records or a private temporary supported export to establish whether the user's profile exists. Reuse an active profile or ask once for missing details, then submit one identity or demographic micro fact through `save_nodes` before other facts. Additional demographic claims have separate nodes. Start a new profile's `fact` with `User profile:` and copy that one supported claim into `what` so `fact_text` embeds it; the request-local fact key is not a persistent lookup marker. Keep true source references and distinct stable event IDs for profile/ordinary batches. Await save success; preserve duplicate and unknown-commit retry rules.

Skipped details remain unknown. A refusal to store the profile pauses capture while the user's normal task continues. Deletion takes priority; do not recreate forgotten details from context. Use `correct` only for the changed micro fact, preserving its known parent. New stores receive the profile first. Existing stores keep their creation history and establish the profile before new ordinary captures. No Python/schema/installer change, automatic historical migration, forced profile link, or new profile-storage service is needed. Enforcement remains in model/harness instructions.


## Hierarchy/search implementation — revision 18

FactInput adds optional `parent_node_id` and `parent_fact_key`, excluded from identity and mutually exclusive. validate_capture checks local references/cycles before embedding. save_nodes resolves IDs after creating/reusing nodes and calls the shared `_set_parent` before semantic links and event commit. Parent fields are not written before validation. `_set_parent` validates the chain under the existing state lock; explicit set_parent can move a node, while capture preserves a reused node's existing parent. Index parent_node_id for child lookup. No centre text/flag test exists.

find keeps its existing contract and shares `_CONTEXT_QUERY`/`_node_results` with search_context. search_context calls find once, filters seeds by optional min_score, and runs independent downward and upward frontiers. Visited IDs prevent loops. Downward visits active children; upward allows explicitly marked superseded ancestors and stops naturally at no parent. It reads semantic endpoints only from seeds/descendants within depth, without recursive expansion or ancestor-side branch expansion. Results omit vectors, collapse repeated IDs, preserve highest seed scores, and filter links to returned nodes. A generic root seed can expand its full subtree just like any seed. No depth is a real unlimited traversal, not a hidden cap.

memory.py adds search_context arguments and set_parent input using existing embedding/driver/error paths. Shared validate_search_options runs before embedding and for direct store calls. Skill/harness use search_context before replies and reuse results for subsequent capture. Each node holds one independent claim; source/detail qualifiers describe that claim. Existing combined data and unassigned hierarchy are not migrated. Graph reads are ordinary supported queries, not a claimed snapshot/concurrency proof. LLM compaction and broader BL-049 budget/installed-app acceptance remain open.


## Tree capture instructions — revision 19

The model runs `references/hierarchy.md` before capture: split claims, select the narrowest suitable existing parent, and build any missing source-supported parent chain back to an existing anchor/profile. Reuse saved facts and check uncertain parent existence through one private supported export for the batch. Unknown claims or ambiguous subjects require a question, not invented parent nodes. A parent is a fact about the relevant subject, not an empty category label.

The existing FactInput parent_node_id/parent_fact_key fields and validate_capture/save_nodes already support the full contract. Same-source new parents and details use one parent-first batch; existing parents use saved IDs. Different source groups retain provenance and save in dependency order. A needed old unparented fact is connected through supported ancestors and set_parent before new details are saved; valid existing parents are not silently moved. The hierarchy reference includes a three-node JSON example validated with the current input validators. No new parser, field, method, migration, semantic link type, database check, or traversal rule is added. Single-claim/most-specific-parent selection remains the model's instructed responsibility; Python checks references/cycles and atomic storage.


## Multi-parent and fact-text implementation — revision 20

FactInput adds parent_node_ids/parent_fact_keys with independent default lists; singular inputs and five old detail inputs remain compatibility adapters only. New model proposals contain fact text, confidence, and parent lists. embedding_client.fact_text is the single formatter for new claims and legacy qualifiers. New storage strips the five fields and request-local parent references. Identity v2 hashes normalized final claim text; legacy active v1/no-key records are compared through that same formatter without deleting history.

_set_parents owns shared cycle-safe hierarchy writes for capture and explicit parent changes. Parent IDs are stored on the child node and validated separately from semantic links. Capture merges new parents with existing parents; set_parents replaces the full set, and set_parent remains a single-parent replacement wrapper. A path-aware DFS distinguishes cycles from shared ancestors. Normal reads combine plural and old singular parent references, expose plural parent IDs, and hide dedicated detail/raw vector-version fields. Child queries find nodes that list a parent ID or use an old singular reference; upward queries collect all parents. Frontiers remain direction-specific and node IDs remain unique.

New claim embedding uses TEMPLATE_VERSION2. The CLI and store reject captures into an old template before writes; the CLI rejects before embedding. Status flags old templates. Reembed explicitly creates a new generation with template2, uses fact_text on snapshots, and retains the prior safe index/profile transaction switch. The user selected stable vector alias output while keeping internal vector_gen fields and raw backups. No vector schema migration, graph reorganization, or live rebuild is run by this change.


## Current directed link design

Memory nodes use only directed links of the five allowed types. There are no parent fields or parent commands. `save_nodes` links new facts to saved facts or to other new facts in the same transaction. `search_context` follows outgoing links and incoming links in separate passes from each vector match. Each pass keeps its direction, includes all five types, and stops at the selected depth or when no more nodes exist. No porting or migration is provided.

The first user profile fact is the central user node. Each user topic has a supported directed path to it. Details link through the most specific relevant fact, without a direct link from every detail to the central node. The model selects and saves these links with the facts; the database does not add automatic links.
