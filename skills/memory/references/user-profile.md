# First memory: user profile

Run this flow after setup and before ordinary memory capture. Process an explicit forget/delete request first. Do not recreate erased details from old context. Do not create a profile as a side effect of deleting one.

## Check what is known

Use saved profile records already available in context. The first profile fact starts its `fact` text with `User profile:`. Other profile details remain separate micro facts. Also recognize an older node that clearly contains the same user's profile; reuse it instead of creating a duplicate. Do not mistake another person's profile for the user's profile. If active profiles disagree, ask which is current instead of creating another one.

If saved records do not establish whether a profile exists, use the supported `export` command to a new private temporary file. Read its `nodes` and source references to check for an active profile and whether memories already exist. Remove the temporary export after the check, including on failure. Do not print the full export. A vector search miss does not prove that no profile exists. If this check fails, report the error and pause memory capture.

Use known user-supplied or user-confirmed details from the conversation or saved records. Do not infer identity, age, gender, or location from an account name, file path, appearance, or IP address. A client timezone setting alone does not prove the user's location or timezone preference.

## Ask for missing details

Ask which missing details the user wants Memory to save. Use one short question listing only unknown fields: preferred name, city and country, timezone, preferred language, and optional age or age range and pronouns. State that the user can skip any field. Do not ask again for known details. Do not require a date of birth, street address, identity number, or other sensitive detail.

Wait for the answer before creating a new profile. Keep skipped fields unknown. If all needed details are already known, no question is needed. If the user declines profile storage, pause memory capture and continue their original task. Do not repeat the request in the same chat unless they ask to resume. Do not save a placeholder profile after a refusal to store one.

## Save the profile, then other memories

Use fact text and normal metadata. Who/what/when/where/why/how are questions for writing a complete claim, not separate fields:

| Field | Value |
|---|---|
| `fact_key` | `user_profile` within this request; this key is not a stored node ID. |
| `fact` | For the first profile node, start with `User profile:` and state one known identity or demographic fact. Store each additional detail in a separate fact node. |
| `parent_node_ids`, `parent_fact_keys` | Saved and same-batch parent lists. Leave both empty for the initial profile fact; later facts can have multiple appropriate parents. |
| Source and event | Actual available source references and a stable event ID. Do not invent provenance for reused details. |

Send a `save_nodes` request containing only the first profile fact and any supported known relations. Wait for its confirmed result before sending ordinary facts. Keep the returned node ID. For two batches from the same message, use distinct stable event IDs such as `<message-id>:profile` and `<message-id>:facts`; reuse the same IDs on retries. Each batch keeps the source of its own facts. Do not combine an earlier pending message's source with the onboarding reply's source.

One known profile fact is enough to create the first node when other fields are skipped. If no identity or demographic fact is known, wait rather than invent a placeholder. Save later supplied demographic facts as separate nodes under the most specific relevant profile fact. A broad age or location fact may attach to the first profile fact; a location detail belongs under the location fact. For devices and other branches, follow the [tree capture procedure](hierarchy.md#build-the-tree-before-saving) and create supported missing parents instead of putting every detail directly under the profile. After a confirmed save or reuse, do not repeat onboarding on every message. Recheck when the user changes or forgets the profile, or when its saved node is no longer valid. Do not invent facts to fill it. When an active profile exists, reuse it. For later changes, use `correct` on the particular micro fact that changed and preserve all its known parent references. Do not replace every profile fact when one detail changes. Existing combined profile records are not automatically split or rewritten. Include profile context when it is relevant to the current task. Do not force a link from every memory to the profile.

On a new empty database, the profile is the first saved Memory node. On an existing database, creation order cannot be changed: establish or reuse the profile before further ordinary saves, without deleting, reordering, or backdating existing records. This flow depends on the harness and model following the skill; it does not add a database constraint or change the Python API.
