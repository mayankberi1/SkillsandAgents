# Hierarchy and context search

Store one small independent fact per node. For example, a preferred name, a location, and a preferred language are three facts. Put relevant known qualifiers for one claim inside its fact text. Do not bundle a whole profile, event, or paragraph into one memory.

## Parent references

A fact may supply `parent_node_ids` (saved IDs) and `parent_fact_keys` (keys in the same save request). Both lists can be used together. Each fact may have multiple parents and multiple children, but the links must not form a cycle. Repeated parent IDs are stored once. Shared ancestors are valid. The entire save rolls back if an assignment fails.

The database stores child-to-parent `HAS_PARENT` links. Children are the inverse of those links, not another stored list. Hierarchy is separate from the five semantic relation types. Do not infer a parent solely from a semantic relation or create HAS_PARENT through link_nodes; the validated parent operations own it. Traversal still follows only parents upward and only children downward, without centre-node checks or changes of direction.

For an existing node, use:

```json
{"node_id": "child-id", "parent_node_ids": ["parent-a", "parent-b"]}
```

Pass it to `set_parents --input parents.json`. This explicitly replaces the full parent set; an empty list detaches all parents. New capture adds its supplied parents to a reused fact without removing existing parents. The old single-parent input fields and set_parent command remain compatible; set_parent replaces the set with one parent, so use the plural operation for multiple parents. Old parent_node_id data remains readable; a touched assignment converts that node's old reference to a hierarchy link. There is no broad migration.

For a corrected micro fact, include all known parent references in the replacement proposal. No command automatically moves an old node's children. Use only intended assignments; do not replace the parent set to remove a valid branch merely because another branch applies.

## Build the tree before saving

1. Split the supported message into one independent claim per node. Who, what, when, where, why, and how guide the wording of that claim; they are not separate required fields. Name the subject clearly enough to distinguish the user, device, component, place, or project. Do not rely only on words such as "it" or on matching model names. Put relevant known qualifiers inside the fact text.
2. Check the initial search result and known saved records for each fact and its suitable parent. Reuse the same supported fact instead of making a second copy. A high vector score alone does not prove that two facts describe the same device or subject.
3. Choose each most specific relevant parent: a filter-model detail belongs under the fact that this vacuum uses that filter, which belongs under the fact that the user owns that vacuum. Do not attach the model detail directly to the user profile when that branch applies. Do not choose a parent merely because it is the latest node or has similar words.
4. If a needed parent is absent, work back through one or more broader supported facts until the chain reaches an existing connected branch or the first profile fact. A saved node with no parent is not a connected anchor unless it is that first profile fact. Add every missing parent as its own micro fact. For example, "My vacuum uses a filter whose model is ExampleFilter1" supports ownership of that vacuum, its use of a filter, and the filter model. It does not support a guessed vacuum brand, purchase date, or model.
5. Do not treat a missing vector match as proof that the parent does not exist. If the available context cannot establish this, inspect one new private supported export for the batch, reuse that read for all parent checks, and remove it after the check, including on failure. Do not dump the export or run direct database queries. Do not run another vector search solely to add links.
6. Ask a focused question if a needed parent claim or the identity of the device/subject is unknown. Defer that affected branch rather than inventing a fact or saving an orphan. Do not create empty category labels, tautologies, or unknown `<model>` placeholders to fill the chain. The first profile fact may parent a broad user fact; it is not a shortcut around a meaningful supported branch.
7. For facts from the same source, put missing parents before their details in one `save_nodes` batch. Use unique fact keys and `parent_fact_keys` for new parents. Use `parent_node_ids` for saved parents. Include both lists if the fact has both kinds of parent. Resolve the complete chain before submitting it; the command saves facts, parent assignments, sources, and known semantic links together or rolls back the batch.
8. If the missing parents and details come from different sources, retain each actual source and save the source groups in parent-before-child order. Wait for the earlier result and use its returned IDs. Keep stable distinct event IDs for those groups and reuse them on retries. Do not attribute an earlier sourced parent to the current message.

Retain an existing node's valid parents. If a required saved parent is unconnected, first save its supported missing ancestors, then attach that saved node with `set_parents` before saving new details beneath it. Use distinct stable event IDs for any separate capture batches. Add another supported parent when a fact belongs to another branch; do not remove an existing valid parent to fit it into one branch. For newly created facts, include the parent in the initial save instead of adding it later. Do not perform a broad reorganization of old records. The parent reference itself makes the tree connection; add semantic relations only when their meanings and supported command inputs justify them. Do not add automatic reverse links or reintroduce RELATED_TO.

### Example: two missing parents

This is fictional input for the example user: "My vacuum uses a filter whose model is ExampleFilter1." Assume the first profile fact already exists. Replace the example profile/source IDs with real references when using the skill; do not save this demonstration as user data.

```json
{
  "facts": [
    {
      "fact_key": "vacuum",
      "fact": "The example user owns a vacuum.",
      "parent_node_ids": ["profile-id-from-context"]
    },
    {
      "fact_key": "filter",
      "fact": "The example user's vacuum uses a filter.",
      "parent_fact_keys": ["vacuum"]
    },
    {
      "fact_key": "filter_model",
      "fact": "The filter in the example user's vacuum has model ExampleFilter1.",
      "parent_fact_keys": ["filter"]
    }
  ],
  "relations": [],
  "source": {"harness": "example", "conversation_id": "example-chat"},
  "event_id": "example-message:tree"
}
```

If the ownership or filter parent already exists, omit that new parent proposal and use its saved ID for the child. If only ownership exists, create the filter parent and model detail together. The supplied `fact` text is stored and embedded directly. This is an instruction flow; Python validates references and transactions but cannot prove that a sentence contains one supported claim.

## Search parameters

`search_context(query_vector, limit, generation, graph_depth=None, min_score=None)` uses the configured embedding model through its command:

```text
uv run --script scripts/memory.py search_context --query "Project A" --limit 10
uv run --script scripts/memory.py search_context --query "Project A" --limit 10 --depth 2 --min-score 0.8
```

- `limit`: maximum initial vector matches, from 1 to 1000.
- `min_score`: optional minimum score from 0 to 1. It filters only the initial matches. Omitted means no score filter. Tune it using useful and irrelevant examples; the example value is not a universal default.
- `depth`: optional nonnegative hop count for each traversal from each original match. Omitted means continue as far as possible. Zero returns only initial matches.

Follow children downward from each original match. Separately follow all parent references upward from those same matches. Never turn downward from an ancestor or restart traversal from a semantic neighbor. Stop only at missing links, the selected depth, or already visited nodes; do not inspect text to detect a profile or centre. A root that is itself an initial match can therefore return its descendants.

Include direct semantic neighbors of initial matches and descendants when the extra hop fits the depth. Do not expand those neighbors or read semantic neighbors from ancestor-only nodes. Do not use the retired RELATED_TO type for context expansion. Multiple original matches can independently select several branches.

Results contain each stored node ID once, with its sources, status, relation direction, and `context_roles` (`seed`, `ancestor`, `descendant`, or `linked`). A repeated initial match keeps its highest score. Reached nodes do not need to meet the initial score threshold. Different node IDs are not merged merely because their text is similar. Deleted content is excluded; superseded ancestors and explicit semantic neighbors remain marked as history. Vector arrays are omitted from context results. Only relations between returned nodes appear in that result.

The command returns structured records. The model can compact them for its context while retaining relevant facts, IDs, and sources. This change does not add a separate summarization model or automatic script budget. Existing nodes need explicit parent assignments for hierarchy traversal; no historical reorganization runs automatically.
