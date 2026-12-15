# Harness instructions

Add this text to the instructions of each harness (Deep Agents, OpenCode). The harness calls the independent Memory skill for every user message. Do not build app plug-ins or framework adapters.

Use only the Memory skill's supported commands for memory reads, writes, setup, and checks. The model must not query Neo4j directly, use a database connector or custom driver script, read database files, or extract database credentials. If the skill lacks an operation, report that limit instead of using another database access path.

## Instruction text

For every user message:

1. Call the Memory skill. Pass the user message text and the source reference when one is available. Pass delegated messages only when this harness exposes them to the skill. If setup is missing, follow the skill's setup flow: show the needed plan, offer to run it, execute it after confirmation, give exact manual steps only where user action is required, verify readiness, and resume this request. If the user declines, continue without memory and report the gap.
2. Before saving ordinary memories, follow the Memory skill's [profile-first flow](user-profile.md). Reuse a saved profile or ask once for missing identity and demographic details and save that profile first. Wait for success. If the user declines profile storage, continue their task without memory capture. Do not recreate a forgotten profile from old context.
3. Before the reply, call `search_context` with a short safe query for context related to the message. Omit depth for full directional traversal; pass an explicit depth to restrict it. An optional `min_score` filters only the initial vector matches. Add the returned context and related node records to the model context. If the search fails, continue without memory and do not claim that memory was used.
4. After the model prepares its reply, select durable facts supported by the user message. Use one independent fact per node. Add `fact_date` to each fact: use the ISO 8601 event date or date-time when known, or `""` when unknown. Do not use the save time. Who/what/when/where/why/how guide the wording. Compare proposed facts with active memories from the first search. A close vector score alone does not prove a duplicate. Give every fact except the central profile fact a directed path to it. A direct link or a path through other facts is valid. Link each detail to the most specific relevant fact. Use a relation type only when its meaning fits. Do not save a fact without a supported path. A relation may connect two facts in the same save request or a new fact and a saved node.
5. Send one `save_nodes` call per source group with its facts, supported relations, source, and event ID. The command saves them together. Do not add reverse links only for search. If there are no supported facts, skip the save call.

6. If a new dated fact belongs between two saved nodes that have one direct link, use `insert_node` to replace that exact link with two links. Choose a relation type for each new link; use each type only when the source supports its meaning. Do not save the fact first or remove the old link in a separate call. `insert_node` does not sort dates or infer links.
7. If later information establishes a link between already-saved nodes without inserting a new fact, send one `link_nodes` batch with saved source/target IDs, harness, and event ID. This does not replace the initial combined save.
8. Report capture failures plainly. If commit is not confirmed, report an unknown result and retry the same event ID. Never claim a fact is saved without confirmation.

## Limits

- The skill cannot start itself. The harness must follow this instruction in order.
- The skill receives only what the harness passes. Hidden events and events the harness does not pass cannot be captured.
- If this harness does not expose a source reference, omit the optional source URI. The harness name is required. If the harness does not expose a conversation ID, leave it empty and continue capture.
- `search_context` returns unique node IDs with origin roles, sources, and relation direction. Parent traversal keeps upward and downward frontiers separate and makes no special profile check. Model/harness instructions still control when commands run and how context is compacted.


Create a link only when the facts support one of the five allowed meanings.

Use `uv run --script scripts/memory.py remove_links --relation-type TYPE` to remove existing fact links of one selected type, using a supported relation type. The type is required. Without node IDs, this removes that type across all nodes. Add `--node-id A --node-id B` to remove that type only between the selected nodes, in either direction. Both endpoints must belong to the supplied set. Supply at least two distinct node IDs; an empty or invalid set does not select all nodes. It keeps memories, sources, node status, event markers, and other link types. Removing an `UPDATES` link does not reactivate its target. The function returns a removed count and needs no embedding service. Repeating it returns zero when no matching links remain.
