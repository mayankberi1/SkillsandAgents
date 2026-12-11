# Memory iteration plan — BL-039

Plan: revision 4 (supersedes revision 3, which was limited to an Ubuntu host and is withdrawn)
Date: 2026-12-11
Feature: BL-039 Memory, scope 10
Requirements: revision 10 — [memory-requirements.md](memory-requirements.md), approved as APR-MEM-SD-009
Solution design: revision 12 — [memory-solution-design.md](memory-solution-design.md), approved as APR-MEM-SD-009
Backlog: revision 246, queue revision 26
Status: Approved by the user — 2026-12-11. Coding for slices 039-A to 039-D is authorised. Installation, live database checks, live app access, and pushes remain unapproved.

## Baseline

- Repository: `/home/mayank/PycharmProjects/SkillsandAgents`, branch `main`.
- Baseline commit: `f710d5b` (merge of `codex/bl-053-mcp-client`). The BL-053 merge is included.
- `skills/memory/` does not exist yet. `tools/memory.py` and `tools/mcp_server.py` are empty placeholders; the new skill does not reuse them.
- Development host checked at plan time: Ubuntu 26.04.1 LTS x86_64, Python 3.14.4, `uv` 0.12.21, Java present, no Neo4j installed. This host is only the development host; the plan does not limit the skill to it.
- The user owns all pushes. No push happens during this iteration.

## Goal

Deliver BL-039 fact capture and storage: one independent Memory skill with PEP 723 Python scripts that works with the same commands on Windows, macOS, and Linux, saves validated facts and links in one Neo4j transaction, and supports find, correct, delete, export, and confirmed OS-specific setup. Search-before-reply (`search_context`) is designed here but implemented in BL-049.

## Delivery slices

### Slice 039-A — Setup and command skeleton

Affected files:

- `skills/memory/scripts/neo4j_setup.py` — new, standard library only.
- `skills/memory/scripts/memory.py` — new, command entry point.
- `skills/memory/SKILL.md` — new, capture instructions and proposal format.
- `skills/memory/references/setup.md` — new, install, network, backup, recovery, model setup.

Coding approach:

- `plan_setup()` detects the OS and version via the standard library, checks CPU type, Java, existing Neo4j service and data, paths, permissions, and keyring availability, and returns a plan ID, digest, and exact actions. It selects the official install method for the host: Linux package or archive, macOS archive or supported package manager, or Windows archive and service. It makes no changes.
- `apply_setup(plan_id, approved_plan_digest)` rechecks host, plan, and digest; stops and shows a new plan if anything changed. It installs Neo4j Community and pinned Python packages with the selected OS method, binds Bolt to loopback, stores the password in the native OS keyring through a hidden prompt (never as a command argument), starts the service with least privilege, creates the Memory schema, and verifies the connection.
- `memory.py` exposes the command interface used on every OS. Only path lookup, keyring access, and setup steps vary by OS. Scripts run through `uv` using their PEP 723 blocks; no Unix shell or shebang requirement.
- Setup check uses only the Python standard library; `uv` installs pinned packages only during the confirmed apply step.

Steps: write the scripts, pin package versions in the PEP 723 blocks, run the plan/apply dry path on the development host, and record the outcome.

Checks:

- On the development host, `plan_setup` shows a matching plan and makes no changes before approval.
- A canceled plan, an existing database, an unsupported OS version, or denied permission produces no unapproved change and a clear report.
- The same command inputs parse identically on each OS (verified on the development host; other hosts are checked when the user runs setup there).

Limits and risks:

- No Neo4j installation happens until the user approves an exact displayed plan. Installation on the development host is a separate confirmed action.
- Risk: OS-specific service and keyring behavior differs. Mitigation: the setup plan names the exact official method, version, and actions before approval, and stops with a report on any unsupported condition.

### Slice 039-B — Storage and embedding client

Affected files:

- `skills/memory/scripts/memory_store.py` — new, Neo4j rules and transactions.
- `skills/memory/scripts/embedding_client.py` — new, endpoint checks, requests, vector checks.
- `skills/memory/scripts/memory.py` — extended with `save_nodes`, `find`, `correct`, `delete`, `export`, `status`, `config set-embedding`, `config set-embedding-key`, `reembed`, and `set_source_status`.

Coding approach:

- `save_nodes(facts, relations, source, event_id)` validates fields, unique `fact_key`s, the six allowed link types, relation targets, and excluded data. It creates vectors first, then saves fact nodes, source links, event markers, relations, and `UPDATES` status changes in one database transaction. Any failure rolls back all writes and reports that nothing was saved. It returns the fact-key to node-ID map and duplicate status. It does not accept full message text.
- Embedding requests send `model`, `input`, and `encoding_format: "float"`. Empty, non-finite, wrong-size vectors and unexpected model names are rejected. The fact text template version is recorded with each vector set.
- `reembed` builds and checks a new vector set, then switches only when all checks pass; on failure the previous set stays active.
- Per-user config and data directories: `%APPDATA%\Memory` and `%LOCALAPPDATA%\Memory` on Windows, `~/Library/Application Support/Memory` on macOS, `$XDG_CONFIG_HOME/memory` / `$XDG_DATA_HOME/memory` on Linux. API keys only in the native keyring; no plain-text fallback. HTTP allowed only for loopback or private addresses; HTTPS required for public endpoints; URL credentials, queries, fragments, public DNS results for private host names, and cross-host redirects are rejected.
- `CaptureEvent` markers are unique on `(harness, event_id)` and prevent replay restores after deletion.

Steps: write the modules, then run local checks against a disposable database only if the user has approved a setup plan for the development host; otherwise run validation-only checks that do not need Neo4j.

Checks:

- MEM-11: excluded data types (passwords, tokens, payment numbers, full messages) never reach storage.
- MEM-12: one event processed twice yields one result; replay after deletion restores nothing.
- MEM-14: vector-creation failure and transaction failure each leave no partial writes; retry of the same event yields one complete set.
- MEM-17: each failure reports clearly and never claims a saved fact that did not commit.
- MEM-18/MEM-19: endpoint and model changes are checked; rebuild failure keeps the previous profile active.

Limits and risks:

- Live database checks require an approved setup plan and a running local Neo4j; they do not happen during planning or coding without that approval.
- Risk: transaction rollback with vectors and markers is the highest-complexity path. Mitigation: vectors are created before the transaction, and all database writes commit together or not at all, with explicit checks.

### Slice 039-C — Harness instructions

Affected files:

- `skills/memory/references/harness-instructions.md` — new.
- `skills/memory/SKILL.md` — finalized with the capture flow and proposal format.

Coding approach:

- One short instruction file per harness (Deep Agents, OpenCode) tells the harness to call the Memory skill for every user message and pass the source reference. For BL-039 the instruction covers the capture call; BL-049 adds the `search_context` step before the reply.
- No app plug-ins, no LangChain wrappers, no OpenCode plug-in, no framework adapters. The Python scripts do not call a chat model.

Steps: write the instruction file and finalize the skill documentation.

Checks:

- MEM-07: the instructions require a Memory call for every user message and accept message text plus source reference; delegated messages remain unavailable unless the harness passes them.
- The instructions do not require any app-specific adapter.

Limits and risks:

- The build does not install or change Deep Agents or OpenCode. Live app access is outside this iteration.
- Risk: a harness does not expose a source reference. Mitigation: the skill reports when a message or source is missing and does not claim capture of hidden events.

### Slice 039-D — Publish

Affected files:

- `README.md` — add the Memory skill.
- `skills/CATALOG.md` — add the Memory skill entry.

Steps: add the entries after the skill files are complete.

Checks: repository instructions and skill catalog reference the delivered files.

Limits: no release, no push; the user merges and pushes.

## Out of scope for this plan

- `search_context` implementation, graph expansion, and context compaction (BL-049).
- Full action history (BL-051), broad conflict analysis (BL-050), past records and extra source connectors (BL-048).
- Cloud storage, cross-device sync, public database endpoints, full copies of source content.
- Installing Ollama or another embedding service on the second laptop; the user configures that endpoint separately.
- Any live app access or live data use.

## Review-surrogate check

The main chat applied the review surrogate to the routine choices in this plan:

- **Delivery order:** capture and storage first (slices A–D), search deferred to BL-049. This matches the approved backlog order and the design's turn-flow split.
- **Neo4j version:** no fixed version is chosen in the plan. The setup plan names the exact official release for each detected OS before asking approval, per requirements revision 10. This avoids pinning a version that may not support a host.
- **Embedding default:** no fixed default, per design revision 12. The user chooses the endpoint and model at setup; Qwen3-Embedding-0.6B via Ollama on the second laptop is the recorded local recommendation.
- **Keyring:** Python `keyring` with native backends; `storage_unavailable` and stop when no secure backend exists. No plain-text fallback.
- **Script execution:** `uv` with PEP 723 blocks on every OS; no shell dependency. This keeps the command interface identical across hosts.
- **Live checks:** deferred behind an approved setup plan. Planning and coding proceed without installing anything.

No choice in this plan exceeds the approved scope. No dependency outside the pinned Neo4j and keyring packages is introduced.

## Approval request

Approval of this revision 4 permits coding for slices 039-A through 039-D only. It does not permit Neo4j installation, live database checks, live app access, package installation beyond the pinned list, or any push. The user merges and pushes.

**Approval — 2026-12-11:** The user approved iteration plan revision 4. Coding for slices 039-A through 039-D is authorised. Neo4j installation, live database checks, live app access, package installation beyond the pinned list, and any push remain unapproved. The user merges and pushes.

## Coding evidence — 2026-12-11

Delivered files (all new unless noted):

- `skills/memory/scripts/neo4j_setup.py` — standard library only. `plan_setup()` detects host and returns plan ID, digest, exact install/network/service/credential steps, and blocked reasons. `apply_setup(plan_id, approved_plan_digest)` rechecks host and digest, blocks on blocked reasons, installs the official archive with `urllib`/`tarfile`/`zipfile`, creates the `uv` venv with the pinned packages, binds loopback only, asks the password through a hidden prompt, stores it in the OS keyring, starts the service, creates schema constraints, and verifies the loopback connection. The password is never a command argument; schema and verify scripts receive it through an environment variable only.
- `skills/memory/scripts/memory_store.py` — validation (empty keys, confidence range, excluded data patterns, the six link types, duplicate keys, relation targets), `ensure_vector_index`, `save_nodes` in one transaction with replay marker and `UPDATES` supersede, `find`, `get`, `correct`, `delete`, `export`, `active_facts`, `set_vector`, `set_source_availability`.
- `skills/memory/scripts/embedding_client.py` — endpoint checks (scheme, credentials, query, fragment, loopback/private HTTP rule, private host name DNS check, cross-host redirect refusal), requests with `model`, `input`, `encoding_format: "float"`, vector checks (empty, non-numeric, non-finite, size mismatch, model mismatch).
- `skills/memory/scripts/memory.py` — commands `save_nodes`, `find`, `correct`, `delete`, `export`, `status`, `config set-embedding`, `config set-embedding-key`, `reembed`, `set-source-status`. Per-user config dirs per the approved paths. API key and database password only in the keyring.
- `skills/memory/SKILL.md`, `skills/memory/references/setup.md`, `skills/memory/references/harness-instructions.md` — capture instructions, setup guide, and harness instruction text for Deep Agents and OpenCode. No app plug-ins, no adapters.
- `skills/memory/tests/test_memory.py` — 29 validation-only checks, no Neo4j or network needed.
- `README.md` (modified) — skill count 16 and Memory row added.
- `skills/CATALOG.md` (modified) — Memory entry added.

Checks run:

- `python3 -m pytest tests/ -q` in `skills/memory/`: **29 passed**.
- `uv run --script scripts/neo4j_setup.py plan` on the development host: plan printed, `changes_allowed: false`, blocked reason `storage_unavailable` because this headless host has no secure keyring backend. No files or services changed.

Checks not run (not approved or not possible here):

- Neo4j install, live database checks, live app access: not approved.
- Windows and macOS hosts: verified by design and code paths only; the user runs setup on those hosts.

Scope check: changes are limited to `skills/memory/`, `README.md`, `skills/CATALOG.md`, and the workflow records. No push. The user merges and pushes.

## Review fixes — 2026-12-11

The user approved the CR-1 and CR-2 fixes from the review.

- **CR-1 fixed:** `neo4j_setup.py` now stores each plan in a JSON file under the per-user config directory (`plans/<plan_id>.json`). `apply_setup()` reads the stored file, so apply works in a new process. The file holds the plan ID, digest, host identity, steps, packages, and version. It holds no secrets. Blocked reasons are recomputed from the current host at apply time.
- **CR-2 fixed:** `cmd_reembed` in `memory.py` writes the config update inside the `try` block, after every vector check passes.
- **Tests:** two new checks (plan file fields, no-install on plan). `python3 -m pytest tests/ -q`: **30 passed**.
- **Cross-process check:** `plan` in one process, then `apply <plan_id> <digest>` in a second process: the digest matched and apply stopped with `storage_unavailable` on this headless host. An unknown plan ID reports "No stored plan was found".

Still open after these fixes: CR-3 and CR-4 need a live Neo4j check, which needs an approved setup plan.
## Review correction approval — 2026-12-11

The user approved fixes C1–C9, S1–S4, T1, and P1/P2. Work uses `/tmp/skillsandagents-bl-039-memory`, branch `codex/bl-039-memory`, baseline `f710d5b`. Shared paths and credential checks use `memory_common.py`; the standard-library setup planner calls `setup_runtime.py` through `uv` in the approved package environment. Package installation reads the entry script's metadata. No installer, LangChain wrapper, or app plugin changes are in scope.

The earlier 29-test coding evidence predates review and is not current acceptance evidence. The lifecycle review checkpoint supersedes it. Local fakes do not verify Neo4j transactions, native OS setup, or a cross-harness turn. Keep these checks open until the corresponding exact setup plan is approved and executed.
