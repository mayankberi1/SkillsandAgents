# Google auth provider lifecycle — BL-033

Date: 2026-11-20  
Backlog revision: 96; BL-033 scope revision 3; approved queue revision 17  
Execution mode: queue  
Last active item: BL-033, rank 33 (Done)  
Current stage: complete  
Stage status: Done

## Goal

Move Google sign-in and credential handling into one `google-auth-provider` skill. Keep Gmail-specific functions in the Gmail skill. Make the provider the only owner of the shared Google authorisation.

## Approved inputs

- BL-033 scope revision 2 was approved as APR-GAUTH-BL-001 on 2026-11-17.
- The user confirmed one shared authorisation for all Google service skills.
- The provider uses the current Gmail skill's OS keyring pattern.
- The user approved asking for new service scopes only when a service needs them, then adding approved scopes to the shared authorisation.
- The existing Gmail sign-in must remain available.
- Current Gmail auth code: `skills/gmail/scripts/auth.py`; keyring service: `google-workspace-gmail`; account: `default`.
- Current Gmail `revoke` removes the local keyring entry only. It does not revoke the Google grant.
- Google supports adding new scopes to one combined authorisation and recommends requesting scopes when needed: [OAuth web server flow](https://developers.google.com/identity/protocols/oauth2/web-server), [OAuth best practices](https://developers.google.com/identity/protocols/oauth2/resources/best-practices), checked 2026-11-17.

## Requirements proposal revision 1

Status: **Approved as APR-GAUTH-REQ-001 on 2026-11-17.** This revision assumed incremental authorisation. Its scope-addition rules are superseded by revision 2 below.

### Scope

- Add `google-auth-provider` as the single owner of Google authorisation and credential storage.
- Move Gmail auth behavior into the provider. Keep Gmail mail operations in the Gmail-specific skill and have that skill use provider functions.
- Provide `authorise`, `check_status`, `refresh_auth`, `get_token`, and `revoke_auth` functions for Google service skills.
- Store one shared authorisation in the current OS keyring entry `google-workspace-gmail` / `default`. Keep this entry so the saved Gmail sign-in remains available. Do not create separate auth entries for Gmail, Calendar, or other services.
- Add new service scopes to the shared authorisation only when that service needs them and the user approves Google's consent request.
- Preserve the saved Gmail sign-in and existing granted scopes during the move.

### Requirements and acceptance criteria

- **GAUTH-001 — One auth owner:** `google-auth-provider` owns the code and the one saved Google authorisation. Gmail and other service skills do not keep separate credentials or copy provider code.
  - Accept when all Google service skills use the provider as their only auth source and the keyring has one shared entry for the saved authorisation.
- **GAUTH-002 — Authorise requested scopes:** `authorise` accepts the scopes required by the service in use. It requests only those new scopes and retains previously granted scopes in the combined authorisation. It stores updated credentials only after successful consent and scope checks.
  - Accept when Gmail can use its existing saved scope; a Calendar request asks for Calendar scopes only; approved Calendar scopes join the same saved authorisation; cancelled or denied consent does not remove existing Gmail access.
- **GAUTH-003 — Check status:** `check_status` reports whether the shared authorisation is ready, absent, or needs user action. It may report granted scopes. It never returns credentials or token values.
  - Accept when each state has a clear result and the output contains no secret values.
- **GAUTH-004 — Refresh auth:** `refresh_auth` refreshes expired access credentials from the saved refresh token when possible and saves the updated credentials in the keyring. It does not ask for consent when refresh succeeds.
  - Accept when an expired access token can be refreshed without losing granted scopes; refresh failure reports that the user must reauthorise.
- **GAUTH-005 — Get token:** `get_token` checks that the shared authorisation covers the requesting service's scopes, refreshes credentials when needed, and makes a usable credential available to the requesting service code.
  - Accept when missing scopes stop the service call with a clear permission error, and no token value appears in model-facing output, logs, or error messages.
- **GAUTH-006 — Revoke local auth:** `revoke_auth` removes the one shared credential from the OS keyring. It states that this action does not revoke the grant stored by Google.
  - Accept when the shared local entry is removed and status reports no local authorisation; the function does not claim that Google access was revoked.
- **GAUTH-007 — Keyring-only storage:** Store access and refresh credentials only in the configured OS keyring, following the current Gmail behavior. If keyring access or a safe write fails, fail closed. Do not fall back to files, environment variables, or another backend.
  - Accept when setup, refresh and revoke report safe errors on keyring failure and do not claim a change succeeded.
- **GAUTH-008 — Keep Gmail behavior:** Gmail-specific search, read, label and other mail functions remain in the Gmail skill. Gmail instructions direct the model to use provider auth functions before Gmail operations as needed.
  - Accept when Gmail uses the shared provider credentials and its mail behavior remains available within its current scopes.
- **GAUTH-009 — Service permission limits:** Each service requests only the scopes it needs for the requested action. A service stops when the user denies a required new scope and does not try an action without that scope.
  - Accept when Gmail and Calendar use different scope sets against the same shared authorisation and neither service asks for unrelated scopes.

### Exclusions

- Adding Calendar, Drive, Tasks, Contacts, or other service operations.
- Expanding the Gmail operation set or changing Gmail mutation confirmations.
- Storing credentials outside the existing OS keyring pattern.
- Revoking Google's stored grant from `revoke_auth`; the current Gmail behavior removes the local entry only.
- Multi-account selection or multiple saved Google authorisations.

### Open points for architecture and design

- How provider functions run across self-contained skill folders while keeping provider code in one place.
- How service code receives credentials without returning token values to the model.
- Exact function inputs, outputs, error categories, and how incremental scope consent preserves the prior credential on failure.

### Evidence and limits

- Inspected `skills/gmail/scripts/auth.py`, `skills/gmail/SKILL.md`, and current Gmail auth references. The current code stores one Gmail credential under `google-workspace-gmail` / `default`, refreshes it as needed, and returns credential objects only to Gmail code. `revoke` removes the local entry only.
- Google's OAuth guidance supports incremental scope requests and a combined authorisation. A token for that combined authorisation can cover all scopes granted to it. Revoking the combined grant affects all those scopes. Sources are cited above.
- No runtime behavior, keyring access, tests, or code changes were performed for this requirements proposal.

## Approval and next action

Requirements revision 1 was approved as **APR-GAUTH-REQ-001** on 2026-11-17. The user approved revision 2 as **APR-GAUTH-REQ-002** on 2026-11-18. No design, implementation, or testing approval is implied.

## Requirements proposal revision 2

Status: **Approved as APR-GAUTH-REQ-002 on 2026-11-18.** This revision changes GAUTH-002 and GAUTH-009 only. GAUTH-001, GAUTH-003–006, and GAUTH-007–008 stay as written in revision 1.

### Approved scope change

On 2026-11-18, the user chose option A: keep the current Desktop OAuth flow. When a service needs a new scope, the provider runs a new consent flow for the full set of existing scopes plus the new scopes. It replaces the one saved keyring entry only after Google grants and the provider validates the full set. If consent fails, the old keyring entry stays unchanged. This is full reauthorisation, not incremental authorisation. The user approved this scope change as APR-GAUTH-SCOPE-001.

### Revised requirements

- **GAUTH-002 — Authorise requested scopes:** `authorise` accepts the scopes the service needs. If the shared keyring entry already covers them, do not ask for more consent. If it does not, run Desktop OAuth consent with the union of all previously granted scopes and the new service scopes. Replace the keyring entry only after the returned credentials include and validate the full union. Keep the old entry if consent is cancelled, denied, incomplete, or fails validation.
  - Accept when Gmail's current saved scope remains usable; Calendar scope addition asks for consent for Gmail plus Calendar scopes; success stores one credential set with both; a failed attempt leaves the prior Gmail credential unchanged and Calendar use stops.
- **GAUTH-009 — Service permission limits:** Each service states only the scopes needed for the requested action. When a new scope is needed, the provider requests the union of previously granted scopes and that service's needed scopes because Desktop OAuth does not support incremental consent. Do not ask for scopes for unrelated Google services.
  - Accept when Gmail and Calendar use the same shared credential entry; adding Calendar does not request Drive, Tasks, or Contacts scopes; existing scopes remain granted only when the user approves the full requested set.

### Effect on architecture

Architecture revision 2 was approved as APR-GAUTH-ARCH-001 for the earlier incremental-scope behavior. It is superseded by architecture proposal revision 3 below. No code changed.

## Architecture proposal revision 2 — approved historical record

Status: **Approved as APR-GAUTH-ARCH-001 on 2026-11-18.** This version assumed incremental scope consent. Google Desktop OAuth does not support that flow. Requirements revision 2 changes scope addition to full reauthorisation.

### Confirmed architecture direction

The user directs each service skill to tell the model to use `google-auth-provider` for the auth actions it needs. For example, Gmail tells the model to use the provider to authorise Gmail scopes, check status, refresh auth, prepare a token, or remove local auth. The provider stores credentials in the shared keyring. Gmail then reads that same keyring entry inside its own process. The model never receives the token.

### Proposed components and data flow

```mermaid
flowchart LR
    U[User] --> L[Agent reads Gmail skill instructions]
    L -->|authorise, check, refresh, get_token, revoke| P[google-auth-provider commands]
    P -->|writes and refreshes| K[One OS keyring entry]
    G[Gmail service script] -->|reads shared credentials| K
    G --> API[Gmail API]
    C[Future Google service skills] -->|auth instructions and required scopes| L
    L -->|use provider commands| P
    S[Future Google service script] -->|reads same shared entry| K
```

- The provider skill owns OAuth consent, scope checks, refresh and keyring writes.
- Service skill instructions tell the model when to use the provider. The model runs provider commands, including `get_token`, before a service operation.
- The provider's `get_token` checks required scopes, refreshes credentials when needed, saves the current credential in the shared keyring, and returns only a safe status. It does not return token values to the model.
- A service script reads and decodes the same keyring entry in its own process to build the Google API client. It does not write credentials or refresh them. The model does not handle the token. Each service keeps only this small reader; it does not copy OAuth or refresh code.
- The keyring entry is `google-workspace-gmail` / `default`, to preserve the saved Gmail sign-in. All granted service scopes belong to this one entry.
- The provider skill must be available to the model. The provider and service scripts must run under the same OS user and keyring backend.
- `revoke_auth` removes the shared local entry only. It tells the user that Google may still hold the grant.

### Alternatives

| Option | Shape | Trade-off |
|---|---|---|
| A — Provider instructions plus shared keyring (recommended) | The model calls provider commands. The provider updates one keyring entry. Each service script reads that entry in its own process. | Matches the user's requested flow. No token passes through the model or another process. Each service needs a small keyring read and decode step that must match the provider's saved format. |
| B — Provider command returns credentials | A service script starts the provider command and captures its credential result. | Keeps credential loading in one place, but adds a process call and private output handling. |
| C — Service scripts import provider code | Service scripts load provider functions from the provider folder. | Keeps tokens inside the service process, but service code imports provider code instead of using provider skill instructions. This does not match the user's stated preference. |

### Boundaries and limits

- In scope: provider commands, one keyring entry, service-to-provider scope requests, and read access to the shared keyring entry by service scripts.
- Out of scope: a new MCP server or always-running service, copied auth code in service skills, separate service credentials, and new Calendar/Drive/Tasks/Contacts operations.
- Each service skill must state its required OAuth scopes and must not ask for unrelated scopes.
- A missing provider or missing scope stops the service call with a clear message. Do not use a different keyring entry.
- The provider must never include tokens in model-facing results, logs, or error text. Service scripts must keep credentials in memory and must not print or log them.

### Impacted components and files

| Component | Planned change |
|---|---|
| `skills/google-auth-provider/` | Add the provider skill instructions and auth script. |
| `skills/gmail/SKILL.md` | Remove Gmail-owned auth instructions; tell the model to use the provider for auth actions. Keep Gmail functions and their scopes. |
| `skills/gmail/scripts/auth.py` | Move auth ownership to the provider; remove the local Gmail auth implementation after the provider is ready. |
| `skills/gmail/scripts/gmail.py` and `gmail_api.py` | Read credentials from the shared keyring entry after the model uses the provider's `get_token` function. |
| `skills/CATALOG.md`, `README.md` | List the new provider skill and update the Gmail description. |

No code has changed. Solution design approval is still required before iteration planning or coding.

### Evidence and limits

- `docs/PLATFORMS.md` and `installers/install-codex.sh` show that the installer copies each skill folder to a common skill directory. The folder layout supports a provider command next to service skills.
- Current `skills/gmail/scripts/auth.py` owns keyring access and returns credentials only to Gmail code. Current Gmail status and revoke commands print safe status, and revoke removes only the local keyring entry.
- The current skill format contains one `SKILL.md` per skill folder, with optional scripts. Skills can tell the model to use another installed skill.
- No installed harness was inspected. The provider must be available to the model, and service scripts must use the same OS user's keyring backend.
- No runtime behavior, keyring access, tests, or code changes were performed for this architecture proposal.

Architecture approval: the user approved revision 2 as **APR-GAUTH-ARCH-001** on 2026-11-18. The approval covers provider commands, the one shared keyring entry, model-directed provider use, and direct keyring reads by service scripts. It does not approve solution design, implementation, or testing.

## Scope decision: add service scopes

Google's official [Desktop app OAuth guide](https://developers.google.com/identity/protocols/oauth2/native-app) says incremental authorisation is not supported for installed apps. The current Gmail skill uses a Desktop OAuth client with `InstalledAppFlow`. This conflicts with approved requirements GAUTH-002 and GAUTH-009, which say the provider will request new service scopes as needed and add them to the saved grant. No code changed.

The user chose option A on 2026-11-18. The scope change is recorded as APR-GAUTH-SCOPE-001. Requirements revision 2 updates GAUTH-002 and GAUTH-009 and is approved. The updated architecture follows:

| Option | Scope path | Effect |
|---|---|---|
| A — Keep Desktop OAuth (recommended) | When a service needs new scopes, run a new consent flow for the full set of existing plus new scopes. Save the new credentials only after Google grants the full set; keep the old keyring entry if consent fails. | Keeps the current Desktop client and one keyring entry. The user must consent again when a service adds scopes. This is a full reauthorisation, not incremental consent. |
| B — Change OAuth flow | Use a Google OAuth client and flow that supports incremental authorisation. | Lets the provider request new scopes when needed. Requires a different OAuth setup and may require a hosted callback or other deployment work. |
| C — Ask for all planned scopes at first sign-in | Request Gmail, Calendar, Drive, Tasks and Contacts scopes in one Desktop consent flow. | Avoids later scope additions for those services, but asks for broad access before the user needs each service. Future scopes still need a full reauthorisation. |

Recommendation: Option A. It preserves the current Desktop setup and requests only the scopes needed for the service the user wants, though Google will ask for consent again for the full set. Option C conflicts with the approved rule to request access when needed. Option B changes the current OAuth setup and needs further architecture work.

The earlier blocker is resolved by the approved scope change. Architecture proposal revision 3 now awaits approval. Solution design remains unapproved.

## Architecture proposal revision 3

Status: **Proposed; awaits user approval as APR-GAUTH-ARCH-002.** Approval would permit solution design only.

### Decisions

- Keep the current Google Desktop OAuth client and `InstalledAppFlow`.
- Keep one credential set in the existing keyring entry `google-workspace-gmail` / `default`.
- When a service needs a scope not already in that credential, ask for consent again with the union of all existing scopes and that service's new scopes. Desktop OAuth does not support incremental consent.
- Write new credentials only after the provider confirms Google granted the complete scope union. Keep the old keyring value on cancel, denial, error, incomplete scopes, or unsafe keyring write.
- The model uses provider commands for `authorise`, `check_status`, `refresh_auth`, `get_token`, and `revoke_auth`. `get_token` returns safe status only; Gmail reads the shared keyring in its own process. Never pass tokens through model output.

### Components and flow

```mermaid
flowchart LR
    U[User] --> L[Model follows Gmail skill instructions]
    L -->|auth function and service scopes| P[google-auth-provider]
    P -->|read, validate, refresh, or replace| K[One OS keyring entry]
    L -->|run Gmail operation| G[Gmail service script]
    G -->|read credential in its process| K
    G --> API[Gmail API]
    C[Future Google service skills] -->|tell model to use provider| L
    S[Future Google service script] -->|read same keyring entry| K
```

| Component | Responsibility |
|---|---|
| `google-auth-provider` skill | Tell the model which provider command to run, what scopes a service needs, and how to handle status or consent errors. |
| Provider auth script | Own OAuth, union-scope consent, status, refresh, keyring writes, scope checks, and local revoke. |
| Gmail skill | Tell the model to prepare the required Gmail scopes with the provider, then run the Gmail operation. Keep mail behavior and confirmation rules. |
| Gmail API script | Read and decode the shared keyring credential in memory, check the scopes required by that Gmail operation, build the Google API client, and call Gmail. Do not write or refresh credentials. |
| OS keyring | Store the single shared credential JSON under `google-workspace-gmail` / `default`. |

### Provider function contracts

| Function | Input | Output and effect |
|---|---|---|
| `authorise` | OAuth client file path; service name; required scope URLs | If saved scopes cover the request, report ready. Otherwise open Desktop consent for the saved scope union plus requested scopes. Replace the keyring value only after full validation. |
| `check_status` | Optional required scope URLs | Report `not_configured`, `authenticated`, `insufficient_scope`, or `reauthorization_required`. It may list granted scopes. Never return a token. |
| `refresh_auth` | Optional required scope URLs | Refresh an expired access token from the saved refresh token. Check and preserve the scope set. Save refreshed credentials. Return status only. |
| `get_token` | Service name; required scope URLs | Check scopes and refresh when needed. Save refreshed credentials. Return `ready` or a safe error, not token text. |
| `revoke_auth` | None | Delete the shared local keyring entry. Return `removed_locally` and state that Google may still hold the grant. |

### Full reauthorisation when a service needs a new scope

1. The Gmail or other service skill tells the model to call provider `get_token` with the service's required scopes.
2. The provider reads the current credential and checks its granted scopes.
3. If a scope is missing, the provider tells the model to run `authorise` with the Desktop client file and the service's required scopes. The provider requests consent for the union of saved and new scopes.
4. The user completes Google's browser consent. The provider checks that the returned credentials include the full union.
5. The provider writes and verifies the new credential in the same keyring entry. If any step fails, it keeps the old entry unchanged.
6. The model runs the service operation. The service script reads the keyring, checks required scopes again, and uses the credential in memory.

### Alternatives

| Option | Trade-off | Decision |
|---|---|---|
| Keep Desktop OAuth and reauthorise for the full scope union | Keeps the current client and keyring entry. The user must approve the full scope list again when a service adds scopes. | Selected as APR-GAUTH-SCOPE-001. |
| Change to an OAuth flow that supports incremental consent | Could request new scopes when needed, but requires a different client and more setup. | Not selected. |

### Affected files

| File | Planned change |
|---|---|
| `skills/google-auth-provider/SKILL.md` | New. Describe the five functions, scope inputs, consent steps, status outputs, and safe errors. |
| `skills/google-auth-provider/scripts/auth_provider.py` | New. Implement provider commands, OAuth, scope-union checks, refresh and keyring access. |
| `skills/gmail/SKILL.md` | Remove Gmail-owned setup/status/revoke instructions. Tell the model when to use provider commands and which Gmail scopes each action needs. |
| `skills/gmail/scripts/auth.py` | Remove OAuth setup, status, refresh, revoke and keyring writes. Keep only a small credential-read function if Gmail API code needs it. |
| `skills/gmail/scripts/gmail_api.py` | Read the shared keyring entry and check per-operation Gmail scopes before building the API client. |
| `skills/gmail/scripts/gmail.py` | Keep Gmail command behavior. Remove Gmail auth commands after provider instructions replace them. |
| `skills/gmail/tests/` | Update auth checks for provider ownership and shared-keyring reads. Do not run tests unless the user asks. |
| `README.md`, `skills/CATALOG.md` | List the auth provider and update the Gmail auth description. |

### Constraints and evidence

- Google says Desktop OAuth does not support incremental authorisation and lets an installed app request a list of scopes in its consent request: [Desktop app OAuth guide](https://developers.google.com/identity/protocols/oauth2/native-app), checked 2026-11-18.
- The current Gmail script stores JSON from `Credentials.to_json()` in the named keyring entry and loads it with `Credentials.from_authorized_user_info()`. This design keeps that format and entry name.
- The provider must check that the new grant includes all old and requested scopes before it replaces the old keyring value. It must not log client data, tokens, or raw OAuth errors.
- Each service script needs a small reader for the shared keyring format. This reads credentials; it does not copy OAuth or refresh code. The provider controls changes to the saved format, and each service reader must change with it.
- The model must use the provider before service operations that need a new scope. If the provider is unavailable, keyring access fails, or scopes are missing, stop and state the next action.
- No code changed. No keyring was accessed and no tests were run.

### Approval and next action

Requirements revision 2 is approved as APR-GAUTH-REQ-002. Architecture revision 3 is approved as APR-GAUTH-ARCH-002 on 2026-11-18. Solution design revision 1 follows.

## Solution design proposal revision 1

Status: **Approved as APR-GAUTH-DES-001 on 2026-11-19.** This approval permits iteration planning only.

### Design decisions

- Keep one saved credential JSON in the OS keyring at service `google-workspace-gmail`, account `default`.
- Keep the current credential JSON format from `google.oauth2.credentials.Credentials.to_json()`. The provider reads and writes it. Gmail reads it to create an API credential without a refresh token.
- The provider owns OAuth consent, scope validation, refresh, and keyring writes. Service scripts only read the shared entry and use the access token in memory.
- Provider commands return status and scope names. They never return access tokens, refresh tokens, client secrets, or raw OAuth errors.
- Each service skill lists its allowed scope profiles. The provider checks each service and profile against its own allowlist. The first entry contains only Gmail profiles; future services add profiles when their feature requirements define them.
- A new scope causes full Desktop consent for the old scope set plus the new service's scope set. Set `prompt=consent`. Do not use `include_granted_scopes`; Google does not support incremental consent in this flow.
- Keep the old keyring value until the provider validates the returned full scope set and confirms a refresh token is present. Use the same OAuth client ID as the saved credential. If any check fails, keep the old entry.
- During reauthorisation, instruct the user to select the same Google account as before. This design does not add an identity scope to verify the account.
- Before a Gmail operation, the model runs provider `get_token` with that operation's profile. The provider refreshes and saves the shared credential if needed. The Gmail script then reads the keyring entry and builds a token-only credential. It cannot refresh or write credentials.

### Provider command contracts

The provider CLI uses PEP 723 metadata and runs with `uv run --offline` when packages are cached. Its Python entry point is `skills/google-auth-provider/scripts/auth_provider.py`.

| Function | Inputs | Result |
|---|---|---|
| `authorise` | `service`, one or more named profiles, and client JSON path | If profiles are missing, request consent for the union of saved scopes and the profiles' scopes. Return authenticated status and scope names after a verified keyring write. |
| `check_status` | Optional `service` and profiles | Return `not_configured`, `authenticated`, `insufficient_scope`, `reauthorization_required`, or `storage_unavailable`. Include granted scope names where safe. |
| `refresh_auth` | Optional required profiles | Refresh only when needed. Verify required scopes. Save and read back the credential. Return `refreshed` or `already_valid`. |
| `get_token` | `service` and one or more profiles | Check scope access, refresh when needed, save refreshed credentials, then return `ready`. Do not return a token. |
| `revoke_auth` | None | Delete the shared local keyring entry. Return `removed_locally` and `google_grant: not_revoked`. |

Provider errors use a stable code and safe message. Initial codes: `invalid_input`, `not_configured`, `insufficient_scope`, `oauth_cancelled`, `reauthorization_required`, `storage_unavailable`, `client_mismatch`, and `internal_error`. Do not include exception text, client JSON, or credential data.

### Initial Gmail scope profiles

| Profile | OAuth scope | Gmail operations |
|---|---|---|
| `read` | `https://www.googleapis.com/auth/gmail.readonly` | Search, read messages, and list labels. |
| `label_change` | `https://www.googleapis.com/auth/gmail.modify` | Apply or remove one label after exact user confirmation. |

For a read operation, either `gmail.readonly` or the broader already-granted `gmail.modify` permits the read. The provider keeps every previously granted scope in the union. It does not request `gmail.modify` unless the user requests a label change.

### Full-consent and API-use flow

```mermaid
sequenceDiagram
    participant M as Model
    participant P as Provider
    participant K as OS keyring
    participant G as Gmail script
    participant A as Gmail API
    M->>P: get_token(gmail, profile)
    P->>K: Read shared credential
    alt Scope missing
        P-->>M: insufficient_scope
        M->>P: authorise(gmail, profile, client file)
        P->>M: Open browser consent for old plus new scopes
        M->>P: User completes consent
        P->>P: Check client ID, scopes, token, refresh token
        P->>K: Replace entry only after checks pass
    else Token expired
        P->>P: Refresh token
        P->>K: Save refreshed credential
    end
    P-->>M: ready
    M->>G: Run Gmail operation
    G->>K: Read credential
    G->>G: Check scopes; build token-only credential
    G->>A: Call Gmail API
    G-->>M: Gmail result or safe error
```

If consent is cancelled, denied, incomplete, or fails validation, the provider does not replace the old entry. Gmail must stop on missing, expired, invalid, or insufficient credentials. It must not try to refresh or write the keyring. After a Gmail write action has an uncertain result, keep the current exact-confirmation and read-before-retry rules.

### File and code structure

| File | Structures and changes |
|---|---|
| `skills/google-auth-provider/SKILL.md` — new | Provider use instructions. Tell the model which function to call, which service profile to use, when consent is needed, and how to handle safe status/errors. |
| `skills/google-auth-provider/scripts/auth_provider.py` — new | `AuthError`; keyring constants; Gmail scope-profile allowlist; private keyring read/write helpers; `authorise`, `check_status`, `refresh_auth`, `get_token`, `revoke_auth`; argparse CLI; safe JSON output. |
| `skills/gmail/SKILL.md` — update | Remove Gmail setup/status/revoke steps. Tell the model to use provider `get_token` before each Gmail operation, and `authorise` only when a needed scope is missing. Preserve Gmail read and exact-confirmation rules. |
| `skills/gmail/scripts/auth.py` — update | Remove OAuth, refresh, status, setup, revoke, and keyring write functions. Keep only a small `credentials_for_use(required_scopes)` reader if this is the simplest place for Gmail to load the shared keyring entry. It must not refresh or write. |
| `skills/gmail/scripts/gmail_api.py` — update | Call the reader with `gmail.readonly` or `gmail.modify`; build a credential with access token, expiry, and scopes only; keep existing API calls and safe error handling. |
| `skills/gmail/scripts/gmail.py` — update | Remove auth subcommands. Keep Gmail command names and output. |
| `skills/gmail/requirements.txt` — remove | Remove this duplicate package list. Keep package versions only in each script's PEP 723 block, as the repo requires. |
| `skills/gmail/scripts/gmail.py` and `gmail_api.py` PEP 723 blocks — update | Keep the packages needed by the Gmail API and keyring reader. Remove OAuth-flow packages from Gmail if no remaining Gmail script imports them. |
| `README.md`, `skills/CATALOG.md` — update | List `google-auth-provider`; state that Gmail uses provider auth and its existing keyring entry. |

Do not edit installer scripts. Do not add or run tests unless the user asks. Existing auth tests import Gmail's current auth functions; if coding removes those functions, those tests will need an approved update. No test files are in this design's coding scope.

### Security and failure boundaries

- The provider is the only writer and refresher of the shared credential. Gmail receives only a token-only credential object in its own process.
- The keyring is available only to scripts that run as the same OS user with access to the same native backend. If access fails, stop; never use a file or environment variable fallback.
- The provider allowlist stops a service from requesting unrelated scopes. Future service profiles need an approved scope and feature contract before they are added.
- The user must select the same Google account during full reauthorisation. This first design does not verify account identity or support multiple accounts.
- If Google returns a partial scope set, a different OAuth client, or no usable refresh token, keep the previous keyring entry and report a safe error.
- Google says Desktop OAuth does not support incremental consent. It supports requesting a set of scopes and requires apps to check which scopes were granted: [Desktop app OAuth guide](https://developers.google.com/identity/protocols/oauth2/native-app), checked 2026-11-18. Google notes that a repeat consent may need `prompt=consent` to receive a refresh token: [Google Drive OAuth setup notes](https://developers.google.com/workspace/drive/api/guides/configure-mcp-server), checked 2026-11-18.

### Evidence and limits

- Current Gmail auth code uses `google-workspace-gmail` / `default`, serializes `Credentials` with `to_json()`, checks scopes, refreshes, and writes credentials to keyring.
- Current Gmail API code passes the full refresh-capable `Credentials` object to Google API clients. The proposed token-only object prevents Gmail from refreshing or writing credentials.
- The existing Gmail `requirements.txt` and PEP 723 blocks include pinned `google-auth`, `google-auth-oauthlib`, and `keyring` packages. The design moves keyring write dependencies to the provider and keeps a keyring read dependency in Gmail.
- No code, keyring entries, or tests changed or ran.

### Approval and next action

Requirements revision 2 is approved as APR-GAUTH-REQ-002. Architecture revision 3 is approved as APR-GAUTH-ARCH-002. The user approved solution design revision 1 as APR-GAUTH-DES-001 on 2026-11-19. Iteration planning follows.

## Iteration plan proposal revision 1

Status: **Approved as APR-GAUTH-IT-001 on 2026-11-19.** The user also approved the coding stage on 2026-11-19.

### Goal and approved scope

Move Google sign-in and saved credential handling from Gmail into the `google-auth-provider` skill. Keep one credential in the existing OS keyring entry. Tell the model to use the provider before Gmail actions. Gmail scripts read the shared credential and do not refresh or write it.

Requirements: GAUTH-001–GAUTH-009, revision 2, approved as APR-GAUTH-REQ-002. Architecture: revision 3, approved as APR-GAUTH-ARCH-002. Design: revision 1, approved as APR-GAUTH-DES-001. Do not change these decisions during coding without a new approval.

### Baseline

- Current source is under `skills/gmail/`; it was renamed from `skills/google-workspace/` in existing workspace changes. Keep that work.
- `skills/gmail/scripts/auth.py` currently owns OAuth, keyring reads and writes, status, refresh and revoke.
- `skills/gmail/scripts/gmail_api.py` uses refresh-capable credentials. `skills/gmail/scripts/gmail.py` exposes Gmail auth commands.
- Gmail has its own `SKILL.md`, PEP 723 script metadata and a duplicate `requirements.txt`.
- `README.md` and `skills/CATALOG.md` list Gmail but do not yet list the provider.
- Existing Gmail tests include tests for the auth functions that this design removes. Test-file changes and test runs are outside this approved design scope. This is a known gap for coding review.

### Coding increments

#### Increment 1 — Add the shared auth provider

Files:

- Add `skills/google-auth-provider/SKILL.md` with provider use instructions, command names, scope profiles, safe status results, and keyring limits.
- Add `skills/google-auth-provider/scripts/auth_provider.py` with the five provider functions, CLI inputs, Desktop OAuth flow, scope-union validation, keyring access, refresh, and local revoke.

Steps:

1. Move the OAuth and keyring ownership into the provider script. Keep the keyring service and account names `google-workspace-gmail` and `default` so saved Gmail sign-in remains available.
2. Add the initial Gmail `read` and `label_change` scope profiles. Reject unknown service/profile requests.
3. On added scopes, request full consent for saved plus requested scopes. Replace the saved entry only after validating the OAuth client, full scope set, refresh token, and keyring write/readback. Keep the old entry after a failed flow.
4. Return safe status and error text only. Never print or log tokens, client secrets, credential JSON, or raw OAuth errors.
5. Document how future Google skills request profiles and use this provider. Do not add future service scope profiles in this increment.

Acceptance:

- The provider exposes `authorise`, `check_status`, `refresh_auth`, `get_token`, and `revoke_auth` through its skill instructions and CLI.
- It uses only the existing OS keyring entry and has no file, environment variable, or plaintext credential fallback.
- Failed or incomplete consent leaves the saved value unchanged.
- Output contains no credential values or raw library errors.

#### Increment 2 — Move Gmail to provider auth and update the catalog

Files:

- Update `skills/gmail/SKILL.md`, `skills/gmail/scripts/auth.py`, `skills/gmail/scripts/gmail_api.py`, and `skills/gmail/scripts/gmail.py`.
- Update `skills/gmail/references/setup.md` to remove Gmail-owned auth commands and keep the keyring instructions accurate.
- Remove `skills/gmail/requirements.txt` and update the PEP 723 dependency blocks in Gmail scripts.
- Update `README.md` and `skills/CATALOG.md`.

Steps:

1. Update Gmail instructions to ask the model to use the provider for status, authorisation, refresh, token preparation, and revoke. Map read actions to `read`; map confirmed label changes to `label_change`.
2. Reduce Gmail's auth module to a keyring reader that returns a token-only credential object. It must not refresh or write credentials.
3. Update Gmail API operations to check the required profile scopes and use the token-only credential.
4. Remove auth subcommands from the Gmail CLI. Keep existing Gmail operation names, results, safety behavior, and confirmation rules.
5. Remove the duplicate requirements file. Keep pinned packages in PEP 723 blocks only.
6. List both skills in the README and catalog. State that Gmail uses the provider and shared keyring entry.

Acceptance:

- Gmail setup/status/refresh/revoke behavior points to the provider.
- Gmail API scripts only read the shared keyring entry and cannot refresh or write credentials.
- Gmail operations stop on missing, invalid, expired, or insufficient credentials.
- Search, read, label listing, and exact-confirmation label changes keep their approved behavior.
- No installer files change.

### Checks and reviews

After coding, inspect the diff and check:

- `git diff --check` passes.
- Both skill files keep valid YAML frontmatter with their existing required keys.
- No Gmail script or instruction still offers Gmail-owned OAuth, refresh, or keyring writes.
- Gmail auth references point to provider functions and approved Gmail scope profiles.
- Provider and Gmail dependency versions exist only in PEP 723 blocks for their scripts.
- No credentials or raw OAuth errors appear in output paths.
- The shared keyring identifiers and old-entry retention rules match the approved design.

The code review, security review, simplification review, and documentation reconciliation remain required workflow stages after coding. Do not add or run tests unless the user asks. The current auth tests will need a separately approved test change if they no longer match the updated API.

### Limits and risks

- A script that runs under a different OS user or cannot access the native keyring cannot use the saved credential. It must stop safely.
- A new Google service will not work until its scope profile and service operation are defined and approved.
- This plan does not verify Google account identity during reauthorisation and does not support multiple accounts.
- Tests are not in this plan. Implementation acceptance will rely on the listed source review and checks until test work is approved.

### Approval and next action

Solution design revision 1 is approved as APR-GAUTH-DES-001. The user approved this iteration plan as APR-GAUTH-IT-001 and approved the coding stage as APR-GAUTH-CODE-001 on 2026-11-19. Coding and the listed source reviews are complete. The user must approve test changes and runs before that work starts.

## Coding and review checkpoint

Status: **Coding complete; awaiting approval for test changes and runs.**

### Changed files

- Added `skills/google-auth-provider/SKILL.md` and `skills/google-auth-provider/scripts/auth_provider.py`.
- Updated `skills/gmail/SKILL.md`, `skills/gmail/references/setup.md`, `skills/gmail/scripts/auth.py`, `skills/gmail/scripts/gmail_api.py`, and `skills/gmail/scripts/gmail.py`.
- Removed `skills/gmail/requirements.txt`.
- Updated `README.md`, `skills/CATALOG.md`, and this lifecycle record plus the product backlog.
- Did not change test files or installer files. Existing Gmail rename changes remain in place.

### Implemented behavior

- The provider owns OAuth, scope checks, access-token refresh, keyring writes, and local revoke. It supports `authorise`, `check_status`, `refresh_auth`, `get_token`, and `revoke_auth`.
- The provider and Gmail reader use `google-workspace-gmail` / `default`. The provider keeps the old value when consent or validation fails.
- The provider requests full Desktop OAuth consent for the saved and requested scope union. It checks client ID, granted scopes, refresh token, and keyring write/readback.
- Both scripts reject unsupported keyring backends. They accept supported native Secret Service, KWallet, macOS Keychain, and Windows Credential Locker backends. A keyring chain must contain only these backends.
- Gmail reads the credential directly and creates a credential with no refresh token. Gmail has no auth CLI commands and no keyring writes.
- Gmail skill and setup instructions direct the model to the provider. Gmail operation and label-confirmation rules remain in place.
- The README and skill catalogue list the provider. Gmail no longer has a duplicate requirements file.

### Checks and reviews

| Check | Result | Evidence and limit |
|---|---|---|
| `git diff --check` on changed tracked documentation | Pass | No whitespace errors in tracked diffs. New untracked source files were inspected separately. |
| Old Gmail auth instructions in Gmail skill files (excluding tests) | Pass | Search found no Gmail-owned `auth setup`, `auth status`, or `auth revoke` instructions. |
| PEP 723 package declarations | Pass | Provider and Gmail script blocks declare the needed pinned packages; `requirements.txt` is removed. No runtime package check ran. |
| Keyring identifiers and token output paths | Pass by source inspection | Both scripts use the approved entry. Provider output contains statuses and safe scope names only. No keyring was accessed. |
| Code review | Pass, main-chat review | No blocking issue found by source inspection. This was not an independent review. |
| Security review | Pass, main-chat review | Reviewed changed files for credential output, keyring access, OAuth errors, and scope checks. No keyring or OAuth flow ran. This was not an independent scan. |
| Simplification review | Pass, main-chat review | Two focused skills remain separate. Gmail keeps only its keyring reader. No test files changed. |
| Tests | Not run | The approved plan excludes test changes and test runs. Existing Gmail auth tests still target removed Gmail auth functions. |

### Limits and next action

- The Gmail auth tests are stale because Gmail no longer owns setup, refresh, or revoke. They may fail if run. No tests were run.
- No Google consent flow, keyring read/write, or Gmail API request ran. Runtime behavior is not verified.
- Reviews were performed by the main chat and are not independent.
- User approval is required before updating the stale tests and running the planned checks. BL-033 remains Awaiting Approval at testing until then.

## Test approval and completion record

The user approved updating and running auth tests on 2026-11-20 as **APR-GAUTH-TEST-001**.

### Test changes

- Replaced `skills/gmail/tests/test_auth.py` with tests for the shared keyring reader, required scopes, token-only credentials, safe failures, and native keyring checks.
- Added `skills/google-auth-provider/tests/test_auth_provider.py` for consent scope union, failed-consent retention, client matching, refresh, safe status, local revoke, and backend checks.
- Updated `skills/gmail/tests/test_gmail.py` for required scopes and provider error messages.
- Replaced obsolete package-bootstrap checks in `skills/gmail/tests/test_setup.py` with checks for current PEP 723 metadata and removal of Gmail auth commands.
- Left `skills/gmail/tests/test_checks.py` unchanged. It imports `checks`, but the Gmail skill has no `checks.py` module. This unrelated stale test could not be collected.

### Test results

- A first run found an expiry parsing defect in Gmail's keyring reader and a test fixture that set an offset-aware expiry after refresh. The source now removes only a trailing `Z`, parses the saved date, and converts it to naive UTC for Google credentials. The refresh fixture now uses naive UTC, as the Google credential object expects.
- Final command: `UV_CACHE_DIR=/tmp/skillsandagents-uv-cache uv run --no-project --offline --with pytest==9.0.2 --with google-auth==2.62.0 --with google-auth-oauthlib==1.5.0 --with google-api-python-client==2.201.0 --with keyring==25.7.0 pytest skills/google-auth-provider/tests skills/gmail/tests --ignore=skills/gmail/tests/test_checks.py`
- Result: **84 passed**. The test run used Python 3.13.15 and pytest 9.0.2. It did not use a real keyring or Google account.
- A run without the ignore option stopped at collection because `test_checks.py` imports the missing `checks` module. The focused run did not include that unrelated test.
- `git diff --check` passed for tracked changes. Static review found no Gmail-owned auth commands in the current Gmail skill instructions or scripts.

### Final reviews and limits

- Main-chat code review, security review, and simplification review passed after the expiry fix. These reviews were not independent.
- No Google OAuth flow, real keyring access, Gmail API request, or full test collection ran.
- BL-033 is Done for its approved scope. Queue revision 17 and ranks remain unchanged. No next queue item is active.
