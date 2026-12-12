# Harness instructions

Add this text to the instructions of each harness (Deep Agents, OpenCode). The harness calls the independent Memory skill for every user message. Do not build app plug-ins or framework adapters.

Use only the Memory skill's supported commands for memory reads, writes, setup, and checks. The model must not query Neo4j directly, use a database connector or custom driver script, read database files, or extract database credentials. If the skill lacks an operation, report that limit instead of using another database access path.

## Instruction text

For every user message:

1. Call the Memory skill. Pass the user message text and the source reference when one is available. Pass delegated messages only when this harness exposes them to the skill. If setup is missing, follow the skill's setup flow: show the needed plan, offer to run it, execute it after confirmation, give exact manual steps only where user action is required, verify readiness, and resume this request. If the user declines, continue without memory and report the gap.
2. Before the reply, search memory for context related to the message. Add the returned context and related node records to the model context. If the search fails, continue without memory and do not claim that memory was used.
3. After the model prepares its reply, select durable facts supported by the user message. Propose links only to node IDs that the first search returned. Allowed link types: `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`, `RELATED_TO`.
4. Propose the facts and their known relations together. Send one `save_nodes` call with the facts, relations, source, and event ID; it commits them together. Do not save the facts and then add their already-known relations in another call. Do not add an automatic reverse link. Wait for the result before the final reply. If there are no supported facts, skip the call.
5. Report capture failures plainly. If commit is not confirmed, report an unknown result and retry the same event ID. Never claim a fact is saved without confirmation.

## Limits

- The skill cannot start itself. The harness must follow this instruction in order.
- The skill receives only what the harness passes. Hidden events and events the harness does not pass cannot be captured.
- If this harness does not expose a source reference, omit the optional source URI and report the gap. If the harness name or conversation ID is missing, skip capture and report the gap.
- Step 2 (search before the reply) is delivered by BL-049. Until then, steps 1, 3, 4, and 5 apply, and link proposals use node IDs the model already knows from an explicit `find` call.
