# Shared settings provider architecture — BL-034

Date: 2026-11-21  
Requirements: revision 1, approved as APR-SETTINGS-REQ-001  
Approved queue: revision 18  
Architecture: revision 1, approved as APR-SETTINGS-ARCH-001

## Decision to approve

Create one `skill-settings-provider` skill. It owns the settings file and exposes `get_setting` and `set_setting` commands. Client skills call those commands through their skill instructions. They do not import the provider's Python code.

Use `Path.home() / ".skillsandagents" / "settings.json"` by default. Use `SKILLSANDAGENTS_CONFIG_DIR` when a container or managed harness needs another settings folder. Keep a versioned JSON object with namespaced text values:

```json
{
  "version": 1,
  "settings": {
    "global.output_directory": "/user/chosen/path",
    "gmail.signature": "Regards"
  }
}
```

Protect each read and update with the `filelock` package. For an update, acquire a lock, read the current file, change one key, write and check a temporary JSON file, then replace the current file. The lock prevents two provider processes from losing each other's changes. The temporary file and replace prevent a partial file if a process stops during a write.

## Client call flow

1. A client skill asks the model to run the provider's `get_setting` command for its namespaced key.
2. The provider prints one JSON result. `not_set` means no value exists.
3. If the value is `global.output_directory` and it is missing, the client skill asks the user to choose a folder and calls `set_setting`.
4. The client skill passes the returned path to its own script. It does not read or write the settings file.

Example provider commands:

```sh
uv run --offline <settings-provider-dir>/scripts/settings_provider.py get_setting --key global.output_directory
uv run --offline <settings-provider-dir>/scripts/settings_provider.py set_setting --key global.output_directory --value <user-chosen-path>
```

Replace `<settings-provider-dir>` with the installed provider directory. Client skills must name the provider as a dependency and give these call steps. If the provider is missing, a client stops and tells the user to install it. The collection installers copy all skill folders. A person who copies one client skill alone must also copy the provider.

This call uses the model to run the provider command and pass its result to the client command. It does not depend on a private skill-to-skill call feature. It works in a harness that can run installed skill scripts and expose their results to the model. A harness that cannot run those scripts cannot use this provider.

## Storage and concurrency alternatives

| Option | Benefits | Costs and failure cases |
|---|---|---|
| One readable JSON file with `filelock` | Easy to inspect; one common file; a cross-platform process lock protects concurrent updates. | Adds one dependency to the provider script. The dependency must be pinned and installed wherever the provider runs. |
| One readable JSON file with OS-specific locks | No added package. | Needs separate Windows and Unix lock code. The code is harder to maintain and test across OSes. |
| SQLite from Python's standard library | Supports safe, concurrent updates without an added package. | The user selected readable JSON; a database file is harder to inspect by hand. |

Recommendation: use JSON with `filelock`. Its official documentation describes cross-platform process locking. PyPI lists MIT licensing and Python 3.11 or newer, which supports this project's Python 3.12+ skill scripts. See [filelock documentation](https://py-filelock.readthedocs.io/en/stable/) and [filelock package details](https://pypi.org/project/filelock/).

Do not install the package during architecture work. Pin its version in the provider script's PEP 723 block during solution design or coding approval.

## Settings location and containers

- The default path uses the same rule on Windows, macOS, and Linux. The path resolves below the current user's home folder.
- `SKILLSANDAGENTS_CONFIG_DIR` replaces the settings folder. It must be an absolute path. The provider reports an error if it cannot use the folder.
- Harnesses that run as the same OS user use the same settings file.
- An isolated container needs a persistent mount for the settings folder and the output folder. The provider cannot share a value or file across containers without those mounts.
- A separate computer does not share settings unless an operator provides shared storage.

## Data and safety rules

- Accept namespaced keys and non-secret text values only.
- Use `global.output_directory` for the shared output folder. Other skills can save namespaced values such as `gmail.signature`.
- Do not store tokens, passwords, OAuth client files, or other secrets. Keep Google credentials in the OS keyring through Google Auth Provider.
- Do not execute or interpret setting values as code.
- Keep configuration file permissions limited to the current user where the OS supports them.
- Return `not_set` for an absent key. Return safe error codes for invalid JSON, invalid keys, lock timeout, or unavailable storage. Do not fall back to another file or store.
- Do not print settings except when a client asks for a specific key. Do not log setting values.

## Components and files

- New: `skills/skill-settings-provider/SKILL.md` — provider use, command contract, and client dependency instructions.
- New: `skills/skill-settings-provider/scripts/settings_provider.py` — CLI, JSON validation, path selection, locking, and settings operations.
- New: focused tests for get, set, missing values, key isolation, concurrent updates, invalid JSON, and inaccessible storage.
- Update: `skills/CATALOG.md` — list the provider and its client dependency role.
- Later, under its own backlog item: update file-saving client skills such as Gmail to call the provider. BL-034 does not implement their file features.
- No change: `google-auth-provider` and its keyring storage.

## Diagram

```mermaid
flowchart LR
    Client[Client skill instructions] -->|run get or set command| Model[Harness model]
    Model --> Provider[Settings provider CLI]
    Provider -->|lock and update| JSON[Shared settings JSON]
    Provider -->|return requested value| Model
    Model -->|pass value| ClientScript[Client skill script]
    ClientScript --> Output[User-selected output folder]
```

## Limits

The provider stores settings. It does not sync files between separate computers. Container sharing works only when the operator mounts persistent storage. The provider call also depends on the harness being able to run skill scripts and let the model use their results.

## Approval and next step

The user approved this architecture as APR-SETTINGS-ARCH-001 on 2026-11-21. Approval permits solution design only. It does not approve code, package installation, tests, or release work.
