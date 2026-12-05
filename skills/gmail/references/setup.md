# Google sign-in for Gmail

Gmail uses the `google-auth-provider` skill for sign-in. Gmail does not own
OAuth setup, status checks, token refresh, or sign-out. Use the provider's
`check_status`, `authorise`, `get_token`, `refresh_auth`, and `revoke_auth`
commands as described in its SKILL.md.

The provider stores one credential in the OS keyring under service
`google-workspace-gmail` and account `default`. It accepts native Secret
Service, KWallet, macOS Keychain, and Windows Credential Locker backends. A
keyring chain is allowed only when each backend is native. Keep the downloaded Google
Desktop OAuth client file outside the skill and repository. Pass its path only
to the provider's `authorise` command. Never show or copy client data or token
values.

Run the provider as the OS user who owns the keyring. If the provider reports
`storage_unavailable`, do not repeat authorization or switch to a file,
environment variable, or plaintext store. Try again from the user's active
desktop session. A restricted sandbox may not have access to the desktop
keyring or session bus.

## Gmail permission profiles

| Profile | Scope | Use |
|---|---|---|
| `read` | `gmail.readonly` | Search, read messages, and list labels. |
| `label_change` | `gmail.modify` | Change labels, archive, star, create drafts, and send confirmed messages. |

Use `read` for search, read, and label listing. Use `label_change` for message
changes, drafts, and sends. Ask the user before requesting this profile when
its broad Gmail permission is not already authorized. Google Desktop OAuth
does not support incremental consent. When a new permission is needed, the
provider asks for consent for the full set of saved and requested permissions.
A failed flow must leave the saved sign-in intact.

The provider returns status and safe error codes only. Gmail's script reads
the saved access token in its own process and does not refresh or write the
credential. If token refresh is needed, ask the provider to run
`refresh_auth` or `get_token` first.

For Google setup and policy details, see the official [Gmail Python
quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python)
and [Desktop OAuth guide](https://developers.google.com/identity/protocols/oauth2/native-app).
