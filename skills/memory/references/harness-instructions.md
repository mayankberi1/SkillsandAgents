# Harness instructions

Add this text to the instructions of each harness (Deep Agents, OpenCode). The harness calls the independent Memory skill for every user message. Do not build app plug-ins or framework adapters.

Use only the Memory skill's supported commands for memory reads, writes, setup, and checks. The model must not query Neo4j directly, use a database connector or custom driver script, read database files, or extract database credentials. If the skill lacks an operation, report that limit instead of using another database access path.

## Instruction text

For every user message:

1. Call the Memory skill. Pass the user message text and the source reference when one is available. Pass delegated messages only when this harness exposes them to the skill. If setup is missing, follow the skill's setup flow: show the needed plan, offer to run it, execute it after confirmation, give exact manual steps only where user action is required, verify readiness, and resume this request. If the user declines, continue without memory and report the gap.
2. Before saving ordinary memories, follow the Memory skill's [profile-first flow](user-profile.md). Reuse a saved profile or ask once for missing identity and demographic details and save that profile first. Wait for success. If the user declines profile storage, continue their task without memory capture. Do not recreate a forgotten profile from old context.
3. Before the reply, call `search_context` with a short safe query for context related to the message. Omit depth for full directional traversal; pass an explicit depth to restrict it. An optional `min_score` filters only the initial vector matches. Add the returned context and related node records to the model context. If the search fails, continue without memory and do not claim that memory was used.
4. After the model prepares its reply, select durable facts supported by the user message. Use one independent fact per node, including demographic facts. Who/what/when/where/why/how guide the fact wording; do not send separate fields for them. Build each detail under its most specific relevant parent or parents using the skill's [tree capture procedure](hierarchy.md#build-the-tree-before-saving). Reuse existing parents and create supported missing parent chains before saving the details; do not use the profile as a shortcut. Keep parent references separate from semantic links. Compare them with active memories in the first result. For the same meaning and details, submit the saved fact text with the current source so storage reuses the node. Keep changed details separate. A close vector score alone does not prove a duplicate. If no result is available, use one supported `find` with a short safe fact query before saving and reuse that result for links. Propose links between new facts and existing node IDs that the first search returned. Use `from_fact_key` for new-to-existing or `to_fact_key` for existing-to-new; never both in one relation. Allowed link types: `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`.
5. Propose missing parent facts, details, and their known relations together. Use parent-first ordering and parent_fact_keys for new parents; use parent_node_ids for saved parents. Both lists may be present. Keep each source group separate. Send one `save_nodes` call with the facts, relations, source, and event ID; it commits them together. Do not save the facts and then add their already-known relations in another call. Do not add an automatic reverse link. Wait for the result before the final reply. If there are no supported facts to save or confirm, skip the call. Repeated facts can add a new source without adding another memory node.
6. If later information establishes links between already-saved nodes, send one `link_nodes` batch with saved source/target IDs, harness, and event ID. This does not replace the initial combined save.
7. Report capture failures plainly. If commit is not confirmed, report an unknown result and retry the same event ID. Never claim a fact is saved without confirmation.

## Limits

- The skill cannot start itself. The harness must follow this instruction in order.
- The skill receives only what the harness passes. Hidden events and events the harness does not pass cannot be captured.
- If this harness does not expose a source reference, omit the optional source URI and report the gap. If the harness name or conversation ID is missing, skip capture and report the gap.
- `search_context` returns unique node IDs with origin roles, sources, and relation direction. Parent traversal keeps upward and downward frontiers separate and makes no special profile check. Model/harness instructions still control when commands run and how context is compacted.


Create a link only when the facts support one of the five allowed meanings.

Use `uv run --script scripts/memory.py remove_links --relation-type TYPE` to remove existing fact links of one selected type, using a supported relation type. The type is required. Without node IDs, this removes that type across all nodes. Add `--node-id A --node-id B` to remove that type only between the selected nodes, in either direction. Both endpoints must belong to the supplied set. Supply at least two distinct node IDs; an empty or invalid set does not select all nodes. It keeps memories, sources, node status, event markers, and other link types. Removing an `UPDATES` link does not reactivate its target. The function returns a removed count and needs no embedding service. Repeating it returns zero when no matching links remain.
