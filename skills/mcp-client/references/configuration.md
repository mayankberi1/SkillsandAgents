# Configure the MCP client

Use the repository's install script, `./installers/install.sh`, from the repository root. To install only this skill, copy the entire `skills/mcp-client` directory into your app's skills directory. Keep its `scripts` and `references` subdirectories with it. Use `uv` to run the installed Python script.

See `docs/PLATFORMS.md` in the repository for each app's skills directory and install script. The scripts run with `uv` and declare their pinned packages (`fastmcp-slim[client]`, the official MCP Python SDK, `httpx2`, `py-key-value-aio[keyring]`, `keyring`, `filelock`) in the PEP 723 block at the top of each file. Use `uv run --offline <script>` when those packages are cached and `uv run <script>` when packages need download.

Supply the path to a trusted TOML configuration file. This file can name several servers. Use the HTTPS endpoint and the local executable that you approved for each server.

```toml
[servers.records]
transport = "http"
url = "https://records.example.com/mcp"
bearer_env = "RECORDS_ACCESS_TOKEN"
timeout = 30

[servers.catalog]
transport = "http"
url = "https://catalog.example.com/mcp"
headers_env = { "X-API-Key" = "CATALOG_API_KEY" }

[servers.notes]
transport = "http"
url = "https://notes.example.com/mcp"
auth = "oauth"

[servers.local_notes]
transport = "stdio"
command = "/opt/notes/bin/notes-mcp"
args = []
env = { "NOTES_TOKEN" = "LOCAL_NOTES_TOKEN" }
```

The values in `headers_env`, `bearer_env`, the stdio `env` table, and the OAuth credential variables below are environment variable names. Have an approved sign-in app or secret manager supply their values to the process. Use the credential issued for that server; each server keeps its own. For stdio, use an absolute executable path. The SDK supplies its standard local environment plus the variables in the selected server's `env` table. Only configure executables you trust to run under your account.

For public HTTP servers, omit the credential settings. Plain HTTP is available only for unauthenticated local testing on loopback. HTTP redirects and automatic use of proxy settings from the environment are disabled. Use the final approved endpoint. The operation timeout defaults to 30 seconds. It includes discovery and the tool request. Configured credential headers are sent only to the selected server's own address.

## Run the client

Replace `<skill-dir>` with the installed path and `<config>` with the configuration file path.

```sh
uv run --offline <skill-dir>/scripts/mcp_client.py --config <config> list-servers
uv run --offline <skill-dir>/scripts/mcp_client.py --config <config> list-tools records
uv run --offline <skill-dir>/scripts/mcp_client.py --config <config> login notes
uv run --offline <skill-dir>/scripts/mcp_client.py --config <config> call-tool records search --arguments '{"query":"example"}'
```

Use `uv run` when packages need download and network access is available. Use `--arguments -` to read a JSON object from standard input when arguments contain private data. Server listing reads names from the file and makes no connections. Tool listing reads every page from the selected server up to the client's safety limit. Tool calls check that the selected server lists the named tool.

The client returns JSON. A tool error sets `isError` and a nonzero exit status. The `access_denied` error means the server rejected access before the tool call. Check the credentials and permissions for that server. The `tool_outcome_unknown` error means the call may have run. Check the service before sending it again. A tool that asks for further input needs an app that can present the request and collect the user's response.

## OAuth sign-in

For a server with `auth = "oauth"`, sign in with the `login` command. By default it opens the sign-in page in the user's browser and waits for the return. Use `login <server> --no-browser` for a private terminal handoff: the client prints the sign-in address, and the user pastes the full return address from their browser. Sign-in state is private to the terminal and the user's browser; the client never prints tokens.

The saved grant is stored in the OS keyring under an entry named after a hash of the server name and endpoint. A native keyring is required; when the desktop keyring is not reachable, the client reports `storage_unavailable` — run it in your desktop session rather than switching to another store. Within one run the client can renew a saved access token without new consent. After a restart with an expired saved token it reports `sign_in_required` and asks for a fresh `login`; it never sends a refresh request for a restart. Concurrent operations on one server wait briefly, then report `sign_in_busy`.

Optional per-server settings for `auth = "oauth"`:

| Key | Meaning |
|---|---|
| `scopes` | List of OAuth scope strings. Default: none requested. |
| `issuer` | Expected HTTPS identity server. When set, sign-in fails if discovery resolves another issuer. |
| `client_id_env` | Environment variable with a pre-registered client id. |
| `client_secret_env` | Environment variable with a pre-registered client secret. Requires `client_id_env` and `issuer`. |
| `callback_port` | Fixed loopback port for the browser return. Default: SDK-chosen. |
| `callback_timeout` | Seconds to wait for the browser return during login. Default: 300. |

**Known limitation.** For statically pre-registered clients (a supplied client id and secret), silent cross-run renewal is server-dependent: some servers drop the refresh token on reload, so a fresh `login` may be needed after a restart even with a valid grant. Dynamic registration clients renew within a run as described above.

A trusted Python application can also pass `auth_provider(server_name, url)` to `MCPClient(config_path, auth_provider=...)`. Return an HTTP authentication object, such as the official SDK's `OAuthClientProvider`, for the selected HTTPS endpoint. Return `None` for a public server. The caller verifies the server and issuer, supplies OAuth callback handling if needed, and owns secure token storage. The same interface works with a provider-specific sign-in app that supplies a compatible request credential. An OAuth server must not combine `auth = "oauth"` with configured headers, `bearer_env`, or an `auth_provider`. Avoid request logging in code that supplies or handles credentials.

The client prevents a second HTTP tool-call request if the authentication flow tries to resend it. Each operation uses a new connection. The client suppresses raw SDK diagnostics for its operations. The terminal prints safe error codes. Tool results can still contain private service data, so handle them under the service's access rules.

See the [SDK OAuth guide](https://py.sdk.modelcontextprotocol.io/client/oauth-clients/) for the authentication objects and storage interface.
