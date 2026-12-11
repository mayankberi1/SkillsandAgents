# Memory setup

Run these commands from the installed Memory folder. Use `uv run --offline` when the packages are cached. Use `uv run` when approved packages need download. The commands work on Windows, macOS, and Linux. Setup chooses the host-specific steps.

## Plan and apply

```
uv run --script scripts/neo4j_setup.py plan
uv run --script scripts/neo4j_setup.py apply PLAN_ID APPROVED_DIGEST
```

Run `plan` first. Show its complete result to the user and wait for approval. Then run `apply` with that plan's ID and digest. Planning reads host state and official download metadata; it writes no files and starts no service. Apply recreates the complete plan and refuses a changed digest before it makes changes. No stored in-process plan is needed.

The plan names the OS, CPU, user, paths, occupied ports, existing install, package pins, archive versions, URLs, SHA-256 checksums, script hashes, service account, and actions. It uses the official Neo4j Community archive and a private Temurin JDK 21 from Eclipse Adoptium. It keeps system Java unchanged. The installed `uv` command is required to run this skill.

Apply can create private folders, download and verify the approved archives, and install the packages declared in `scripts/memory.py`. It checks the native credential store in the approved package environment. If that check fails, it stops and lists the completed steps; it can retain folders and that environment. It does not claim that setup changed nothing after apply began.

Bolt listens on `127.0.0.1:7687`. HTTP and HTTPS are disabled. Linux and macOS start the archive's background process as the desktop user. Windows installs the `memory-neo4j` service and sets it to `LocalService` before start. The service gets read/execute access to JDK and Neo4j program files. It gets Modify access only to Neo4j `data`, `logs`, and `run` folders. It cannot change program or configuration files. Windows needs the same user's elevated terminal for service setup; never run as a different user or as `LocalSystem`.

Apply asks for a password through hidden terminal input. It saves the password in the native credential store and changes the initial database password over loopback Bolt using query parameters. It never puts the chosen password in command arguments, environment variables, files, or output. It then creates constraints and verifies the connection. If startup or initialization fails, it tries to stop the database and reports what ran. A failed stop requires the user to stop the database before retry.

Existing install folders, an earlier setup environment, occupied ports, or an existing database credential require a separate recovery plan. Do not overwrite, upgrade, remove, or change them under a fresh-install approval. Do not install or start anything during normal capture.

## Credentials and embeddings

Use Windows Credential Locker, macOS Keychain, or Linux Secret Service / KWallet as the same desktop user. A plain-text or unavailable backend produces `storage_unavailable`. A missing credential is a separate error. Do not repeat sign-in or use a file fallback when keyring access fails.

```
uv run --script scripts/memory.py config set-embedding --base-url URL --model MODEL
uv run --script scripts/memory.py config set-embedding-key
uv run --script scripts/memory.py reembed
```

Skip the key command for a service that needs no key, such as private Ollama. The key command uses hidden input and creates its own credential reference. Set it before the first save, or run `reembed` after a key/profile change.

Before the first saved fact, the latest selected profile is used. The first profile becomes active with that save. Later settings stay pending. The database owns the active profile. Rebuild includes current and superseded facts, writes a separate vector property and index, and switches the profile in one transaction. A changed graph causes rebuild to stop; retry it. Old vectors remain intact. Each profile records its endpoint, model, size, text-template version, and credential reference. No API key is stored in the graph. An unused index from a failed rebuild can remain; it does not become active.

HTTP requires loopback or private network addresses. Public services require HTTPS. The client uses a checked numeric address, checks TLS with the original host name, ignores proxy settings, and refuses redirects. Keep private Ollama behind the user's firewall or VPN. Do not install the other laptop's model service through this skill.

## Files, export, and recovery

Settings and data use the standard user paths for the host. Config files and export files are private. Export refuses an existing destination unless the user approves `--overwrite`.

```
uv run --script scripts/memory.py export --destination FILE
```

Exports contain non-deleted facts and their vectors, six relation types, sources, event markers, embedding profiles, and active state. Deleted fact content and its relations are removed; minimal node and event markers prevent replay. Export is a readable record, not a database restore command.

Back up the Neo4j data directory only while the database is stopped. Restore an approved backup to the same installation, check native keyring access, and run `status`. Do not copy live database files or claim a restore passed without checking it.

## Check limits

Local tests use generated values and fake database/service calls. They do not verify a real installation, concurrent Neo4j callers, native Windows/macOS permissions, or the two-harness flow. Run those checks on the target hosts after approval of their exact setup plans.
