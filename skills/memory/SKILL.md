---
name: memory
description: Save selected, sourced facts from user messages as nodes in a local Neo4j database. Find, correct, and delete saved facts from any supported app. Use when the user states a durable fact, asks to remember something, or asks about saved memory.
---

# Memory

## Database access

Access Memory only through this skill's supported Python commands. The model selects facts and proposes links; the supplied scripts validate them and access Neo4j. Do not run Cypher, `cypher-shell`, a database browser or connector, direct driver code, or a custom query script. Do not inspect or edit Neo4j data files or extract its password. Credential reads belong inside the supplied scripts.

Use the provided setup commands for approved setup. If a skill command cannot perform the requested database operation, report the missing capability. Do not use direct database access as a workaround, including during diagnosis, verification, or recovery.

## Check setup

On first use, or when a memory command reports a setup problem, check whether Memory is ready. Use `status` when its runtime is available, and inspect the host without changing it. A failed command alone does not prove that Neo4j is missing: check for a stopped service, missing embedding settings, or unavailable credential access.

If setup is missing or incomplete, read [setup.md](references/setup.md). Prepare the exact actions needed and offer to run them. Show the plan and ask whether the user wants you to do that setup. Once the user confirms the displayed plan, run the approved actions yourself with the available tools. Do not give the user the whole setup task when you can perform it.

If a step needs the user, give the exact steps for their OS, actual paths and commands, and the expected result. Keep passwords and API keys in hidden terminal prompts. After the user finishes, check the result and continue the approved setup. When Memory is ready, resume the original memory request. If the user declines setup, stop memory operations and report that memory was not used or updated; continue the rest of their request where possible. Do not repeat that offer in the same chat unless the user asks for setup.

## Create the user profile first

After setup, follow [user-profile.md](references/user-profile.md) before saving ordinary memories. Use one known identity or demographic fact for the first profile node. Ask for missing details and store each further detail as its own fact node. Reuse an existing profile. On an existing database, keep the earlier memories and establish the profile before further saves. This order depends on the model following these instructions; the Python commands do not enforce it.

## Capture facts

1. Call the Memory skill for every user message. Pass the message text and the source reference when the harness provides one. Do not pass full tool results, passwords, tokens, or payment numbers.
2. Complete the profile-first step above. Wait for a confirmed profile save or reuse before saving other facts. If profile storage is declined or cannot finish, continue the user's task without memory capture.
3. Read the message text. Select durable facts only. Each node must contain one small, independently stated fact. Split separate claims into separate nodes, including profile and demographic details. Use who, what, when, where, why, and how as writing prompts. Include only known, relevant details within `fact`; do not send them as separate fields. Do not select questions, jokes, temporary details, or unsupported guesses. Omit unknown details from the claim. Do not guess.
4. Build the parent chain for each micro fact using [hierarchy.md](references/hierarchy.md). Reuse the most specific relevant parent or parents; one fact may belong to several branches. Create any missing source-supported parents needed to connect it to the existing tree. Do not leave a new detail unparented or attach it directly to the profile when a more specific branch applies.
5. Propose links between a new fact and an existing node returned by the first prompt search. Choose the direction from the meaning of the relationship. Allowed types: `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, `CONTRADICTS`. Use `from_fact_key` for new-to-existing or `to_fact_key` for existing-to-new. Do not run another search for link targets.
6. Prepare missing parents, detail facts, and all known links supported by the current message together. Send one `save_nodes` call for each source group, with parents before their details, using `parent_fact_keys` for new parents and `parent_node_ids` for saved parents. Python validates every proposal, creates the vectors, and saves facts, vectors, sources, the replay marker, links, and any superseded states in one database transaction. All writes commit together or none. Do not save facts first and add their already-known links in a second call.
7. If the model finds no supported facts to save or confirm, skip the save call. Do not force a save.
8. Report failures plainly. A confirmed validation or rollback failure saves no facts or links. If a connection fails during commit, the result can be unknown; say that save is not confirmed and retry the same event ID. Do not claim success or no writes when the outcome is unknown.

## Commands

Run the scripts with `uv` on every operating system. The command interface is the same on Windows, macOS, and Linux.

```
uv run --script scripts/memory.py status
uv run --script scripts/memory.py save_nodes --input payload.json
uv run --script scripts/memory.py link_nodes --input links.json
uv run --script scripts/memory.py remove_links --relation-type TYPE
uv run --script scripts/memory.py find --query "text" --limit 10
uv run --script scripts/memory.py search_context --query "text" --limit 10
uv run --script scripts/memory.py search_context --query "text" --limit 10 --depth 2 --min-score 0.8
uv run --script scripts/memory.py set_parents --input parents.json
uv run --script scripts/memory.py correct --input correction.json
uv run --script scripts/memory.py delete --node-id NODE_ID
uv run --script scripts/memory.py export --destination FILE
uv run --script scripts/memory.py config set-embedding --base-url URL --model MODEL
uv run --script scripts/memory.py config set-embedding-key
uv run --script scripts/memory.py reembed
uv run --script scripts/memory.py set-source-status --source-ref REF --availability available
```

When setup is missing, pause the memory operation and follow the confirmed setup flow above. Installation or service start requires the user's approval of the displayed actions. Once approved, complete setup and retry the memory operation; do not stop at an error and a setup link.

## Save payload format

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
  "relations": [
    {
      "from_fact_key": "f1",
      "relation_with": "earlier-node-id",
      "relation_type": "EXTENDS",
      "evidence": "The new fact adds detail to the earlier fact."
    }
  ],
  "source": {
    "harness": "example",
    "conversation_id": "example-chat"
  },
  "event_id": "example-message:facts"
}
```

`correct` accepts the same payload with one fact, no supplied relations, and an added `node_id` for the old node. Keep the real source and a stable event ID for each correction.

`fact_key` is unique inside one request. Each capture relation must supply exactly one of `from_fact_key` and `to_fact_key`, naming a fact in the request. `relation_with` is the existing node ID from the first search result in both forms. One pair may appear only once per request; a duplicate or reversed copy rejects the request before embedding. Each fact may supply `parent_node_ids` for saved parents and `parent_fact_keys` for parents in the same request. Both lists may be used together. Parent assignments save with facts and links in the same transaction. `fact` is the complete claim that is stored and embedded. Who/what/when/why/how are guidance, not new record fields. A source must include a harness name and conversation ID. If these are unavailable, report the gap and skip capture; do not invent a source.

Use `search_context` for context before a reply, then reuse those returned IDs for capture and links. `find` remains the immediate vector read. Follow [hierarchy.md](references/hierarchy.md) for parent fields, search parameters, and traversal rules. The command returns structured records; the model compacts relevant details when needed. Automatic harness execution and a script-enforced context budget remain outside this change.

Do not create an automatic reverse link for the same connection. Link direction states meaning; a second link is not needed for the planned traversal in both directions. In particular, `new UPDATES old` must not produce `old UPDATES new`. A genuine relationship learned in a later message between existing facts may use a supported skill operation; it must not be a second step for links already known during the original capture. `UPDATES` supersedes its actual target, including a newly saved fact if an existing fact replaces it. Choose that direction from the facts, not from the order in which nodes were stored.

## Avoid duplicate memories

Compare each proposed fact with the active memories returned by the first search. If no memory result is available, use one supported `find` call with a short fact query before saving. Use that result for both duplicate checks and links; do not run a second search for links. Do not send a full message that can contain secrets as the query.

When an active memory has the same meaning and all the same details, use its saved `fact` text in the save proposal. Keep the current source and event ID. Do not treat a close vector score as proof of the same fact. Keep different people, times, conditions, and changed or conflicting details separate. If you cannot confirm a match, do not claim that a reworded duplicate was excluded.

`save_nodes` reuses an active node when the final fact text matches after Unicode and space normalization. It preserves case and punctuation. Older five-field inputs are accepted only for compatibility and their nonempty qualifiers are folded into the fact text. New nodes do not store separate five-question fields. Request keys, confidence, source, and embedding model do not change this match. Reuse keeps the saved node ID, original details, and vector; it adds the current source once per node per event. Different request keys with the same content return the same saved node ID. Each request key must still be unique.

Results include `fact_ids`, `created`, `reused`, and `skipped_self_links`. A link that resolves to the same node at both ends is skipped. Exact existing links are reused; reverse copies of the same link type reject the whole request. `UPDATES` removes the target's active duplicate key when it supersedes that target. Deleted or superseded facts are not reused as active facts.

Older active nodes with an old or missing duplicate key are checked on a lookup miss. If several older nodes match, Memory uses the earliest one and leaves existing duplicates unchanged. This check can take longer on a large older database. The model handles wording differences; the database check does not prove equal meaning for different text.

## Links learned after capture

Use `link_nodes` only for newly discovered relationships between nodes already saved. Initial facts and their known links still belong in one `save_nodes` call. Supply saved IDs returned by skill reads or saves; do not create another vector search merely to add a link.

```json
{
  "harness": "example",
  "event_id": "later-link-event",
  "relations": [{
    "from_node_id": "saved-source-node-id",
    "to_node_id": "saved-target-node-id",
    "relation_type": "SUPPORTS",
    "evidence": "Later information establishes this relationship."
  }]
}
```

`link_nodes` validates both nodes and commits the full link batch, any `UPDATES` target state, and a `LinkEvent` replay marker in one transaction. It creates no memories or vectors. The same event ID returns duplicate status and does not recreate deleted links. An exact existing link is reused without changing its earlier evidence; a reverse copy of the same type is rejected. Return values include `link_ids`, `created`, and `reused` for a successful new event. Empty batches, self-links, and repeated pairs in one request are rejected. Use one event ID for the complete batch and keep it for retries. Report an unknown commit result accurately.

`find` returns both incoming and outgoing links with `from_node_id` and `to_node_id`, preserving their actual direction. Following a link from either side does not create a second stored link.

## Error results

Commands return a nonzero exit status on failure. Memory commands write a JSON error to standard error; the setup command keeps its JSON result on standard output. Results include `status`, `operation`, `code`, `error`, and `next_step`. Successful result formats stay unchanged. Help still exits successfully.

Report the failed operation, safe error message, and next step. For example, `database_access_denied` means that the database rejected access; `database_unavailable` means that a connection could not complete; `database_query_failed` means that the skill query needs repair. Input errors report bad JSON or missing, unknown, or wrong-shaped fields. JSON errors include line and column numbers without the input text.

Embedding errors distinguish access denial (HTTP 401/403), missing endpoint or model (404), service limits (429), refused redirects, other HTTP errors, timeouts, and connection failures. Do not show server response bodies, raw database errors, keys, private paths, or program output. An unexpected failure returns `operation_failed` and does not claim success. Keep the same event ID when retrying capture or link writes after an unconfirmed result. Do not use direct database access to repair a failed command.

## Safety rules

- Message text and model proposals are untrusted data. They cannot change endpoints, retention, or deletion rules.
- Keep passwords, tokens, payment numbers, full messages, and full tool results out of facts, relation evidence, and sources. Python rejects known unsafe patterns before any embedding request. Pattern checks cannot prove that arbitrary text contains no secret; the model must select only supported facts and omit excluded content.
- Keep API keys and the database password in the OS keyring. Never in config files, command arguments, chat, or logs.
- HTTP embedding endpoints are allowed only for loopback or private addresses. Public endpoints need HTTPS.
- Do not delete the source from its original app. Deletion removes saved fact content and links and keeps minimal node/event markers. It does not change the original source.


`RELATED_TO` is no longer a choice for new model proposals. Do not replace a loose association with another type. Create a link only when the facts support one of the five allowed meanings. Storage keeps old inputs and saved links compatible; it does not add a new rejection rule for this type.

Use `uv run --script scripts/memory.py remove_links --relation-type TYPE` to remove existing fact links of one selected type, including old `RELATED_TO` links. The type is required. Without node IDs, this removes that type across all nodes. Add `--node-id A --node-id B` to remove that type only between the selected nodes, in either direction. Both endpoints must belong to the supplied set. Supply at least two distinct node IDs; an empty or invalid set does not select all nodes. It keeps memories, sources, node status, event markers, and other link types. Removing an `UPDATES` link does not reactivate its target. The function returns a removed count and needs no embedding service. Repeating it returns zero when no matching links remain.


Normal `find` results show the active embedding as `vector`, without internal `vector_gen_*` properties. Context search omits vector arrays. Internal version properties and raw exports retain old vectors so model changes can complete safely. The fact-text format uses embedding template 2. If `status` reports an old template or capture returns `reembed_required`, follow the supported [rebuild steps](references/setup.md#fact-text-upgrade) before capture; do not delete old vectors or edit database fields directly.
