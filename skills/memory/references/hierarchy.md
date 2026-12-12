# Hierarchy and context search

Store one small independent fact per node. For example, a preferred name, a location, and a preferred language are three facts. Keep qualifiers for one claim in its existing detail fields. Do not bundle a whole profile, event, or paragraph into one memory.

## Parent reference

A fact may supply `parent_node_id` (a saved node ID) or `parent_fact_key` (a fact key in the same save request). Omit both for a node with no parent. Never supply both. A node has at most one parent. A parent cannot be missing, deleted, the node itself, or a descendant of the node. The entire save rolls back if its parent assignments fail.

The parent defines hierarchy. It does not change `EXTENDS`, `DERIVES`, `SUPPORTS`, `CONTRADICTS`, or `UPDATES`, which retain their fact meanings. Do not derive a parent from a semantic link alone. Use a parent only when the facts support that grouping. The user profile can be a parent, with topic or project facts between it and more specific facts. Do not add a special centre-node rule.

For an existing node, use:

```json
{"node_id": "child-id", "parent_node_id": "parent-id"}
```

Pass it to `set_parent --input parent.json`. A reused fact keeps its assigned parent; a save that requests another parent reports an error instead of moving it silently. Use `set_parent` for an intended move. This moves only that parent reference and checks for cycles. For a corrected micro fact, preserve its known parent in the new fact proposal. No command automatically moves the old node's children or assigns parents to old unstructured records.

## Search parameters

`search_context(query_vector, limit, generation, graph_depth=None, min_score=None)` uses the configured embedding model through its command:

```text
uv run --script scripts/memory.py search_context --query "Project A" --limit 10
uv run --script scripts/memory.py search_context --query "Project A" --limit 10 --depth 2 --min-score 0.8
```

- `limit`: maximum initial vector matches, from 1 to 1000.
- `min_score`: optional minimum score from 0 to 1. It filters only the initial matches. Omitted means no score filter. Tune it using useful and irrelevant examples; the example value is not a universal default.
- `depth`: optional nonnegative hop count for each traversal from each original match. Omitted means continue as far as possible. Zero returns only initial matches.

Follow children downward from each original match. Separately follow parent references upward from those same matches. Never turn downward from an ancestor or restart traversal from a semantic neighbor. Stop only at missing links, the selected depth, or already visited nodes; do not inspect text to detect a profile or centre. A root that is itself an initial match can therefore return its descendants.

Include direct semantic neighbors of initial matches and descendants when the extra hop fits the depth. Do not expand those neighbors or read semantic neighbors from ancestor-only nodes. Do not use the retired RELATED_TO type for context expansion. Multiple original matches can independently select several branches.

Results contain each stored node ID once, with its sources, status, relation direction, and `context_roles` (`seed`, `ancestor`, `descendant`, or `linked`). A repeated initial match keeps its highest score. Reached nodes do not need to meet the initial score threshold. Different node IDs are not merged merely because their text is similar. Deleted content is excluded; superseded ancestors and explicit semantic neighbors remain marked as history. Vector arrays are omitted from context results. Only relations between returned nodes appear in that result.

The command returns structured records. The model can compact them for its context while retaining relevant facts, IDs, and sources. This change does not add a separate summarization model or automatic script budget. Existing nodes need explicit parent assignments for hierarchy traversal; no historical reorganization runs automatically.
