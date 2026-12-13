# First memory: user profile

Run this flow after setup and before ordinary memory capture. Process an explicit forget/delete request first. Do not recreate erased details from old context. Do not create a profile as a side effect of deleting one.

## Check what is known

Use saved profile records already available in context. The first profile fact starts its `fact` text with `User profile:`. Other profile details remain separate micro facts. Do not mistake another person's profile for the user's profile. If active profiles disagree, ask which is current instead of creating another one.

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
| Source and event | Actual available source references and a stable event ID. Do not invent provenance for reused details. |

Send a `save_nodes` request containing only the first profile fact. This fact is the central user node. Wait for its confirmed result before sending ordinary facts. Keep the returned node ID. For two batches from the same message, use distinct stable event IDs such as `<message-id>:profile` and `<message-id>:facts`; reuse the same IDs on retries. Each batch keeps the source of its own facts. Do not combine an earlier pending message's source with the onboarding reply's source.

One known profile fact is enough to create the central user node when other fields are skipped. If no identity or demographic fact is known, wait rather than invent a placeholder. Save later supplied demographic facts as separate nodes. Every saved fact except the central fact must have a directed path to it. Connect a user topic directly when it adds a fact about the user. Link a detail to the most specific fact about its subject, so it reaches the central fact through that topic. Use `EXTENDS` when the new fact adds detail about that user or subject; use another allowed type only when its meaning fits. Do not add a direct link to the central fact when a more specific linked fact already connects the topic. After a confirmed save or reuse, do not repeat onboarding on every message. Recheck when the user changes or forgets the profile. Use `correct` for a changed fact. Include profile context when relevant to the current task.

On a new empty database, the profile is the first saved Memory node. This flow depends on the harness and model following the skill; it does not add a database constraint or change the Python API.
