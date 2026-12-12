# Directed memory links and context search

Store one small independent fact per node. Connect facts only when the stated relation is supported. Use one of `DERIVES`, `EXTENDS`, `UPDATES`, `SUPPORTS`, or `CONTRADICTS`. The link direction states its meaning. Do not add a reverse copy just for search.

The first user profile fact is the central user node. Every other saved memory must have a directed path to it. A fact may link to the central node directly or through one or more intermediate facts. Connect each detail to the most specific known fact about its subject. A user topic can link to the central node with `EXTENDS` when it adds a fact about that user. Do not link every detail directly to the central node. If a required link does not have a supported meaning, ask the user instead of making up a link or a fact. Do not save the affected fact until it has a supported path.

For example, the direction can be `"Mayank's vacuum has model V15" → EXTENDS → "Mayank owns a vacuum" → EXTENDS → "User profile: Mayank's preferred name is Mayank"`. A fact about the vacuum's filter links to the vacuum fact, not directly to the central node. The profile fact remains one micro fact.

In the user's example, the profile fact about Alan Donald is central. The facts about age, location, NAS, vacuum, and headphones link to that fact. The fact about Brighton being near Melbourne links to the Brighton location fact. The NAS model links to the NAS ownership fact. The vacuum brand links to vacuum ownership, and the vacuum model links to the brand fact. Each detail therefore has a directed path to the central fact. These are example facts only; do not save them as user data.

`save_nodes` accepts relations between a new fact and a saved node, or between two facts in the same request. For a same-request link, give `from_fact_key` and `to_fact_key`. For a link to a saved node, give one fact key and `relation_with`. Save facts and known links in one call. Use `link_nodes` only for a relation discovered later between saved nodes.

`search_context` first selects vector matches. The optional `min_score` from 0 to 1 filters these initial matches only. `limit` controls their number, from 1 to 1000. From every match, search outgoing links repeatedly in one pass and incoming links repeatedly in another pass. Use all five link types. Never change direction within a pass. Omitted `depth` continues until no new nodes are found; depth zero returns only the initial matches. Return each node once. The model may compact the returned facts while retaining relevant IDs and sources.

For example, if A → B → C and D → B, a match at B returns C from the outgoing pass and A and D from the incoming pass. It does not continue from C through an incoming link.
