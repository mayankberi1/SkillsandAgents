# Memory setup

Run these commands from the installed Memory folder. Use `uv run --offline` when the packages are cached. Use `uv run` when approved packages need download. The commands work on Windows, macOS, and Linux. Setup chooses the host-specific steps.

## Assistant-led setup

When readiness is unknown, check `status` if its runtime is available and inspect the host. Use cached packages for the check. If a required runtime or package is missing, include it in the setup actions before downloading or installing it. Do not treat every failure as a new installation:

- **Neo4j missing:** use the fresh-install plan/apply commands below.
- **Existing database stopped:** inspect the installed paths, private JDK, and service state. Show the exact start action and ask for confirmation. After confirmation, start that installation and check it; do not run a fresh install over it.
- **Embedding settings missing:** ask only for the missing service address and model, then configure them. For a required API key, use the hidden key command below. Do not reinstall Neo4j. Do not run `reembed` for an empty database; the first save creates the first vector set.
- **Credential store unavailable:** keep the current OS user and diagnose access. Give exact unlock/session steps if the user must act. Do not infer that credentials are missing, repeat authorisation, or select a plain-text store.
- **Earlier partial setup or blocked plan:** show the completed actions and inspect the retained files. Prepare a recovery plan for the actual state; do not delete files, overwrite credentials, or repeat a fresh install under the old approval.

Prepare a concrete plan before asking the user to proceed. Ask whether you should run that displayed setup, including any needed runtime bootstrap. Confirmation of the exact actions authorises you to execute them; do not ask the same question again or merely return a command list. If `uv` is missing, use its current official installation instructions for the detected OS, show the source and exact bootstrap actions, and run them after confirmation where tools permit. Then generate the Neo4j plan. Ask again only if it adds or changes actions the user has not approved. Do not assume that bootstrap approval also approves a later install plan.

Use the tools you have to perform the confirmed steps. A stopped existing installation needs its own approved start action; the fresh-install script intentionally refuses existing installations. If the host is unsupported, explain the exact unsupported condition and stop that setup rather than claim success or bypass the check. Treat setup approval as approval of setup only, not live app access or unrelated changes.

### Steps that need the user

For each step you cannot perform, state what prevents you from doing it and provide:

1. The exact terminal or settings screen to open for the detected OS, under the same desktop user.
2. The full working folder and ready-to-run commands with the actual install path, plan ID, digest, endpoint, and model where needed. Resolve all placeholders before presenting the step; ask for a missing value rather than invent it.
3. The input or button needed, the expected safe result, and what non-secret result to report back.

For example, if you cannot provide hidden input, give the actual `apply` or key command for the user to run in their terminal. Tell them to enter the password or key only at its hidden prompt, never in chat or a command argument. For Windows service setup, specify how to open an elevated PowerShell as the same user. For a credential-store problem, give the exact unlock or desktop-session steps for the store actually in use. Use the detected OS for all steps.

Pause only the blocked step. Do not bypass a denied tool action with another tool. After the user reports completion, verify the result, continue the remaining approved steps, and then retry the original memory request. If the user declines, keep Memory unavailable and make no setup changes. Report a failed or unknown save accurately and keep the same event ID when retrying an interrupted save.

## Plan and apply

```
uv run --script scripts/neo4j_setup.py plan
uv run --script scripts/neo4j_setup.py apply PLAN_ID APPROVED_DIGEST
```

Run `plan` first. Show its complete result and ask whether the user wants you to run it. This is the setup confirmation; no separate general approval question is needed. Once confirmed, run `apply` yourself with that plan's ID and digest. Planning reads host state and official download metadata; it writes no files and starts no service. Apply recreates the complete plan and refuses a changed digest before it makes changes. No stored in-process plan is needed. A changed plan needs a new confirmation.

The plan names the OS, CPU, user, paths, occupied ports, existing install, package pins, archive versions, URLs, SHA-256 checksums, script hashes, service account, and actions. It uses the official Neo4j Community archive and a private Temurin JDK 21 from Eclipse Adoptium. It keeps system Java unchanged. The installed `uv` command is required to run this skill.

Apply can create private folders, download and verify the approved archives, and install the packages declared in `scripts/memory.py`. It checks the native credential store in the approved package environment. If that check fails, it stops and lists the completed steps; it can retain folders and that environment. It does not claim that setup changed nothing after apply began.

Bolt listens on `127.0.0.1:7687`. HTTP and HTTPS are disabled. Linux and macOS start the archive's background process as the desktop user. Windows installs the `memory-neo4j` service and sets it to `LocalService` before start. The service gets read/execute access to JDK and Neo4j program files. It gets Modify access only to Neo4j `data`, `logs`, and `run` folders. It cannot change program or configuration files. Windows needs the same user's elevated terminal for service setup; never run as a different user or as `LocalSystem`.

Apply asks for a password through hidden terminal input. It saves the password in the native credential store and changes the initial database password over loopback Bolt using query parameters. It never puts the chosen password in command arguments, environment variables, files, or output. It then creates constraints and verifies the connection. If startup or initialization fails, it tries to stop the database and reports what ran. A failed stop requires the user to stop the database before retry.

Existing install folders, an earlier setup environment, occupied ports, or an existing database credential require a separate recovery plan. Do not overwrite, upgrade, remove, or change them under a fresh-install approval. Pause normal memory operations while you obtain confirmation and complete setup; a capture request alone does not approve installation or service start.

## Credentials and embeddings

Use Windows Credential Locker, macOS Keychain, or Linux Secret Service / KWallet as the same desktop user. A plain-text or unavailable backend produces `storage_unavailable`. A missing credential is a separate error. Do not repeat sign-in or use a file fallback when keyring access fails.

```
uv run --script scripts/memory.py config set-embedding --base-url URL --model MODEL
uv run --script scripts/memory.py config set-embedding-key
uv run --script scripts/memory.py reembed
```

Skip the key command for a service that needs no key, such as private Ollama. The key command uses hidden input and creates its own credential reference. Set it before the first save, or run `reembed` after a key/profile change.

Before the first saved fact, the latest selected profile is used. The first profile becomes active with that save. Later settings stay pending. The database owns the active profile. Rebuild includes current and superseded facts, writes a separate vector property and index, and switches the profile in one transaction. A changed graph causes rebuild to stop; retry it. Old vectors remain intact. Each profile records its endpoint, model, size, text-template version, and credential reference. No API key is stored in the graph. An unused index from a failed rebuild can remain; it does not become active.

After setup and embedding configuration, run `status` and check the database connection and selected model. Status does not test the embedding endpoint. Resume the original save or find request to check that endpoint as part of the requested operation; do not save an invented test fact or claim the endpoint works from status alone. If a required part still fails, report that part and give the next exact step.

HTTP requires loopback or private network addresses. Public services require HTTPS. The client uses a checked numeric address, checks TLS with the original host name, ignores proxy settings, and refuses redirects. Keep private Ollama behind the user's firewall or VPN. Do not install the other laptop's model service through this skill.

## Files, export, and recovery

Settings and data use the standard user paths for the host. Config files and export files are private. Export refuses an existing destination unless the user approves `--overwrite`.

```
uv run --script scripts/memory.py export --destination FILE
```

Exports contain non-deleted facts and their vectors, stored fact relations, sources, capture/link event markers, embedding profiles, and active state. Deleted fact content and its relations are removed; minimal node and event markers prevent replay. Export is a readable record, not a database restore command.

Back up the Neo4j data directory only while the database is stopped. Restore an approved backup to the same installation, check native keyring access, and run `status`. Do not copy live database files or claim a restore passed without checking it.

## Check limits

Local tests use generated values and fake database/service calls. They do not verify a real installation, concurrent Neo4j callers, native Windows/macOS permissions, or the two-harness flow. Run those checks on the target hosts after approval of their exact setup plans.


## Setup errors

Setup returns `operation`, `code`, `error`, and `next_step` with a nonzero exit status when it fails. A failure during apply also returns `failed_step` and `completed`. Use these fields to state which step failed and which steps ran. A blocked plan retains its specific safe reason, such as `plan_changed` or `setup_blocked`. Never infer that apply made no changes from a failed result. Keep retained files and obtain approval for the exact recovery actions. The setup worker passes only known error codes to the parent, so native-keyring and database failures keep a useful reason. Raw program output and credential values stay hidden.


`remove_links --relation-type TYPE` removes fact links of the selected known type from the configured database. The type is required; no default removes all types. Omit `--node-id` to select all nodes, or repeat it for at least two distinct nodes to restrict both link endpoints to that set. Use `RELATED_TO` to clean up old loose links. Memories, sources, node status, other types, and successful event markers remain unchanged. Existing exports stay unchanged, and the retained event markers prevent replay from restoring removed links.


## Hierarchy setup

`save_nodes` keeps the old parent-property index for legacy reads; new hierarchy traversal uses typed parent links. Existing records have no inferred parent. Use the supported `set_parents` command for intended assignments; it changes no fact text, vector, or semantic link. `search_context` follows the assigned hierarchy without a centre-node check. This code change does not migrate existing data or require a new database/service.


## Fact-text upgrade

New nodes store `fact` as the claim; the five question words guide the model, not separate database properties. Older five-field records remain intact, and normal reads fold their nonempty qualifiers into the displayed fact text. Legacy inputs remain accepted for compatibility, but new inputs should use fact only.

This format uses embedding template 2. Existing template-1 vectors remain readable. `status` reports pending_rebuild and capture returns reembed_required until a supported rebuild completes:

```text
uv run --script scripts/memory.py reembed
```

If the database is empty and reembed returns no_facts, run `config set-embedding --base-url URL --model MODEL` with the existing endpoint/model to stage the current format, then save the first fact. No old vectors need rebuilding in that case.

The rebuild uses the configured embedding model and endpoint, preserves old vector properties/indexes, and switches the active version only after the full new set commits. Do not delete old fields or bypass the skill. Normal reads expose only the active `vector` alias; raw export and internal storage retain version fields. No rebuild or data rewrite is performed by installing these instructions.

New parent assignments use HAS_PARENT links and can have several parents/children. Old singular references stay readable and convert only when an assignment is made. Use set_parents for a full intended parent set; an empty list explicitly detaches it. The old set_parent command still replaces the set with a single parent. Semantic remove_links does not edit hierarchy; use set_parents for that.
