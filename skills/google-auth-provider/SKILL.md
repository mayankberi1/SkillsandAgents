---
name: google-auth-provider
description: >
  Manage one shared Google sign-in for Google service skills. Use when Gmail,
  Calendar, Drive, Tasks, Contacts, or another approved Google skill needs
  authorization status, consent, token refresh, token readiness, or local sign-out.
---

# Google Auth Provider

This skill owns the shared Google sign-in and its saved credentials. Install
this skill beside other Google skills. They use it for authorization and call
`google_credentials.py` for a short-lived credential with the required permission.
Keep credential values out of chat and command output.

## Run the provider

Run the script with `uv run --offline` when its packages are cached. Use `uv
run` when the packages need download and network access is enabled. Do not use
`python` or `python3`.

Replace `<provider-dir>` with the installed skill directory. Replace
`<client-json>` with the user's Google Desktop OAuth client file.

```sh
uv run --offline <provider-dir>/scripts/auth_provider.py check_status
uv run --offline <provider-dir>/scripts/auth_provider.py authorise --service gmail --profile read --client-secrets <client-json>
uv run --offline <provider-dir>/scripts/auth_provider.py get_token --service gmail --profile read
uv run --offline <provider-dir>/scripts/auth_provider.py refresh_auth --service gmail --profile read
uv run --offline <provider-dir>/scripts/auth_provider.py revoke_auth
```

The script returns JSON status only. `get_token` prepares or refreshes the
saved credential. It does not return a token. A service script calls the shared
credential reader after `get_token` reports `ready`.

## Allowed Google profiles

| Service | Profile | Permission | Use |
|---|---|---|---|
| `gmail` | `read` | `gmail.readonly` | Search, read messages, and list labels. |
| `gmail` | `label_change` | `gmail.modify` | Change labels, archive, star, create drafts, and send confirmed messages. |
| `tasks` | `read_write` | `tasks` | Grants read and write access. The Google Tasks skill currently uses it to list task lists and read tasks. |
| `calendar` | `read_write` | `calendar.calendarlist.readonly`, `calendar.events`, `calendar.events.freebusy` | Grants event read and write access and lets the Calendar skill list calendars and read busy times. BL-020 makes read calls only. |

Do not request `label_change` unless the user asks to change labels, archive,
star, create a draft, or send a message, and has approved the broader Gmail
permission. A `gmail.modify` grant also covers `read` operations.

Do not add profiles for another Google service until its feature and requested
permissions have approval. Reject unknown services and profiles.

## Added permissions

Google Desktop OAuth does not support incremental consent. If a service needs
a permission that the shared sign-in does not have, ask the provider to
authorize the full union of saved and requested permissions. Tell the user
that Google will ask them to approve all listed permissions again. Use the
same OAuth client file and select the same Google account.

The provider keeps the old saved sign-in unless the new consent grants the
full permission set, includes a refresh token, uses the same OAuth client, and
the new value passes keyring write and read checks. If any check fails, stop
and keep using the old entry. Do not ask the user to copy a token or keyring
value.

## Keyring and errors

The provider stores one credential in the OS keyring under service
`google-workspace-gmail` and account `default`. It accepts native Secret
Service, KWallet, macOS Keychain, and Windows Credential Locker backends. A
keyring chain is allowed only when every backend is one of these native
backends. Run it as the OS user who owns that keyring. If it reports
`storage_unavailable`, do not switch to a file, environment variable, or
plaintext store. Ask the user to run the command in their desktop session if
needed. See the [keyring backend guide](https://keyring.readthedocs.io/en/stable/).

The provider reports safe status and error codes. Never show credential JSON,
access tokens, refresh tokens, client secrets, or raw OAuth errors. `revoke_auth`
removes the local keyring entry. It does not revoke the grant at Google.
