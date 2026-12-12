# Hierarchy and context search

Store one small independent fact per node. For example, a preferred name, a location, and a preferred language are three facts. Keep qualifiers for one claim in its existing detail fields. Do not bundle a whole profile, event, or paragraph into one memory.

## Parent reference

A fact may supply `parent_node_id` (a saved node ID) or `parent_fact_key` (a fact key in the same save request). Omit both only for the first profile fact that starts the tree. New detail facts need a parent chain. Existing unstructured records remain readable without an automatic migration. Never supply both. A node has at most one parent. A parent cannot be missing, deleted, the node itself, or a descendant of the node. The entire save rolls back if its parent assignments fail.

The parent defines hierarchy. It does not change `EXTENDS`, `DERIVES`, `SUPPORTS`, `CONTRADICTS`, or `UPDATES`, which retain their fact meanings. Do not derive a parent from a semantic link alone. Use a parent only when the facts support that grouping. The user profile can be a parent, with topic or project facts between it and more specific facts. Do not add a special centre-node rule.

For an existing node, use:

```json
{"node_id": "child-id", "parent_node_id": "parent-id"}
```

Pass it to `set_parent --input parent.json`. A reused fact keeps its assigned parent; a save that requests another parent reports an error instead of moving it silently. Use `set_parent` for an intended move. This moves only that parent reference and checks for cycles. For a corrected micro fact, preserve its known parent in the new fact proposal. No command automatically moves the old node's children or assigns parents to old unstructured records.

## Build the tree before saving

1. Split the supported message into one independent claim per node. Name the subject clearly enough to distinguish the user, device, component, place, or project. Do not rely only on words such as "it" or on matching model names. Keep qualifiers for the same claim in its detail fields.
2. Check the initial search result and known saved records for each fact and its suitable parent. Reuse the same supported fact instead of making a second copy. A high vector score alone does not prove that two facts describe the same device or subject.
3. Choose the most specific relevant parent: a filter-model detail belongs under the fact that this vacuum uses that filter, which belongs under the fact that the user owns that vacuum. Do not attach the model detail directly to the user profile when that branch applies. Do not choose a parent merely because it is the latest node or has similar words.
4. If a needed parent is absent, work back through one or more broader supported facts until the chain reaches an existing connected branch or the first profile fact. A saved node with no parent is not a connected anchor unless it is that first profile fact. Add every missing parent as its own micro fact. For example, "My vacuum uses a filter whose model is ExampleFilter1" supports ownership of that vacuum, its use of a filter, and the filter model. It does not support a guessed vacuum brand, purchase date, or model.
5. Do not treat a missing vector match as proof that the parent does not exist. If the available context cannot establish this, inspect one new private supported export for the batch, reuse that read for all parent checks, and remove it after the check, including on failure. Do not dump the export or run direct database queries. Do not run another vector search solely to add links.
6. Ask a focused question if a needed parent claim or the identity of the device/subject is unknown. Defer that affected branch rather than inventing a fact or saving an orphan. Do not create empty category labels, tautologies, or unknown `<model>` placeholders to fill the chain. The first profile fact may parent a broad user fact; it is not a shortcut around a meaningful supported branch.
7. For facts from the same source, put missing parents before their details in one `save_nodes` batch. Use unique fact keys and `parent_fact_key` for each new parent. Use `parent_node_id` when the parent is already saved. Resolve the complete chain before submitting it; the command saves facts, parent assignments, sources, and known semantic links together or rolls back the batch.
8. If the missing parents and details come from different sources, retain each actual source and save the source groups in parent-before-child order. Wait for the earlier result and use its returned IDs. Keep stable distinct event IDs for those groups and reuse them on retries. Do not attribute an earlier sourced parent to the current message.

Reuse an existing node's parent. If a required saved parent is unconnected, first save its supported missing ancestors, then attach that saved node with `set_parent` before saving new details beneath it. Use distinct stable event IDs for any separate capture batches. Do not move a node that already has a valid parent merely to fit a new detail. For newly created facts, include the parent in the initial save instead of adding it later. Do not perform a broad reorganization of old records. The parent reference itself makes the tree connection; add semantic relations only when their meanings and supported command inputs justify them. Do not add automatic reverse links or reintroduce RELATED_TO.

### Example: two missing parents

This is fictional input for the example user: "My vacuum uses a filter whose model is ExampleFilter1." Assume the first profile fact already exists. Replace the example profile/source IDs with real references when using the skill; do not save this demonstration as user data.

```json
{
  "facts": [
    {
      "fact_key": "vacuum",
      "fact": "The example user owns a vacuum.",
      "parent_node_id": "profile-id-from-context"
    },
    {
      "fact_key": "filter",
      "fact": "The example user's vacuum uses a filter.",
      "parent_fact_key": "vacuum"
    },
    {
      "fact_key": "filter_model",
      "fact": "The filter in the example user's vacuum has model ExampleFilter1.",
      "parent_fact_key": "filter"
    }
  ],
  "relations": [],
  "source": {"harness": "example", "conversation_id": "example-chat"},
  "event_id": "example-message:tree"
}
```

If the ownership or filter parent already exists, omit that new parent proposal and use its saved ID for the child. If only ownership exists, create the filter parent and model detail together. Missing `what` values use the supplied fact text through the existing command. This is an instruction flow; Python validates references and transactions but cannot prove that a sentence contains one supported claim.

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
