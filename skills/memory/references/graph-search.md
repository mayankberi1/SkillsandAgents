# Directed memory links and context search

Store one small independent fact per node. Connect facts only when the stated relation is supported. Use one of `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, or `CONTRADICTS`. The link direction states its meaning. Do not add a reverse copy just for search.

`save_nodes` accepts relations between a new fact and a saved node, or between two facts in the same request. For a same-request link, give `from_fact_key` and `to_fact_key`. For a link to a saved node, give one fact key and `relation_with`. Save facts and known links in one call. Use `link_nodes` only for a relation discovered later between saved nodes.

`search_context` first selects vector matches. The optional `min_score` from 0 to 1 filters these initial matches only. `limit` controls their number, from 1 to 1000. From every match, search outgoing links repeatedly in one pass and incoming links repeatedly in another pass. Use all five link types. Never change direction within a pass. Omitted `depth` continues until no new nodes are found; depth zero returns only the initial matches. Return each node once. The model may compact the returned facts while retaining relevant IDs and sources.

For example, if A → B → C and D → B, a match at B returns C from the outgoing pass and A and D from the incoming pass. It does not continue from C through an incoming link.
