# Connect a custom AI agent to SparkLaunch

## For founders

Installing [SKILL.md](https://sparklaun.ch/SKILL.md) gives your agent instructions.
To let it work with your projects, open [Profile → AI Agent Connections](https://sparklaun.ch/profile#ai-agent-connections).
If the agent already works, skip to [Change permissions](#change-permissions).

### Choose a connection

Select **Connect an AI Agent** and choose the host you use.

| Host | Where to start | What to check |
| --- | --- | --- |
| ChatGPT or Codex | Select SparkLaunch in Apps or connected accounts if available. | Follow the host's sign-in prompt. |
| Claude chat, Desktop, Cowork or Claude Code | [Connect the plugin or add a custom connector](../adapters/claude/DISTRIBUTION.md) at `https://sparklaun.ch/api/mcp/claude/`. | Choose Claude’s OAuth client (CIMD). Existing manual connections can keep their server. |
| Cursor or a supported Gemini CLI installation | Copy the MCP server URL into the remote MCP settings. | Use Streamable HTTP and start OAuth in the host. Check [adapter availability](compatibility.md#host-support). |
| Meta Muse (Geas) | Choose **Meta Muse (Geas) → Get Client ID**. Add a custom connector in Meta Muse. | Match `https://agent.meta.ai/api/hatch/oauth/callback` exactly. The separate [Muse Code plugin](../adapters/muse/README.md) uses its own OAuth sign-in. |
| Postman in a browser | Choose **Postman (browser) → Get Client ID**. Select Authorization Code with PKCE. | Match `https://oauth.pstmn.io/v1/browser-callback` exactly. |
| Other hosted agents with a Client ID field | Enter the provider's name and exact HTTPS callback. Match any published additional callbacks, scopes and refresh setting. | Select **Get Client ID**. New hosts need an approved callback or [verified metadata](#choose-a-registration-method). |

**Claude.ai plugin or custom connector** — While connected, ask Claude to
**“Disconnect SparkLaunch”**. Open the review link and confirm **Disconnect**
in SparkLaunch, then disconnect in Claude.ai. If you already disconnected
in Claude.ai, [check the matching SparkLaunch connection](../adapters/claude/DISTRIBUTION.md#disconnect-in-claudeai).

For a private **Muse Agent** connection, copy the setup
request from **Connect an AI Agent** in SparkLaunch. Use a new custom
connector for `https://sparklaun.ch/api/mcp/muse/`. Require Muse
to set its native OAuth revocation URL to
`https://sparklaun.ch/api/mcp/oauth/revoke` along with automatic registration,
public client authentication and PKCE S256. Stop before consent if the
revocation URL cannot be configured. Start with `projects.read`.

After disconnecting in Muse, select **Refresh connections** in SparkLaunch.
If the Muse authorization remains, select **Disconnect** on that entry.
Older private connectors need to be set up again to include the revocation
URL. Keep unrelated connections in place.

After rollout the [public Muse Agent connector](../submission/muse-public.md)
uses the same URL and offers 121 tools. Connections made before the
change keep their original permissions. Start a new connection to move
from the previous URL or authorize additional tools.

For manual connections to the full service, copy the server URL `https://sparklaun.ch/api/mcp/` and
the public **Client ID** into the agent. Leave the client secret blank and use
PKCE with S256. Keep the final slash. Never put an API key, access token or project
number in the Client ID field. The ID identifies the application and grants no access.

### Verify access

1. Start sign-in from the agent. Check the return domain on SparkLaunch and request only `projects.read` for the first test. Decline any unexpected request.
2. Ask “List my SparkLaunch projects and wait for me to choose one.” An empty list is valid. Check the signed-in account if a project is missing.
3. The agent uses the selected `project_id` from `projects.list` for project commands. Confirm the name before a write. See the read-only example below.
4. Select **Refresh connections** in Profile and verify the agent's permissions.

### Change permissions

Choose **Manage Permissions** beside the connection. Keep the permissions you
still need, search for additions and select **Review changes → Copy request**.
Paste the request into the agent. It must start a new sign-in. Check the actual
consent screen and approve only the intended permissions. Refresh connections
to confirm the result. If no sign-in opens, check whether the host can request
a new set of scopes.

For SAFE modeling alone, add `sparkclose.model` and leave agreement preparation
and closing unchecked. Your project role and plan still apply.

**Removing access.** Leaving a permission out of the next request leaves existing
grants unchanged. Use **Disconnect** on the specific old grant to revoke it.
If you suspect unauthorized access, disconnect it immediately.

## For client developers

Use the protected resource metadata advertised by the MCP challenge and the issuer's [authorization metadata](https://sparklaun.ch/.well-known/oauth-authorization-server). Verify the expected HTTPS resource and issuer before use. The trailing slash in the resource matters. Use a maintained [MCP authorization implementation](https://modelcontextprotocol.io/specification/latest/basic/authorization).

### Choose a registration method

* Reuse an existing client ID for this issuer where available.
* When discovery advertises `client_id_metadata_document_supported: true`, a compatible client can use its public HTTPS metadata URL as its client ID. Host a JSON document like the one below on your own domain. The identifier must exactly match its location. Use port 443, a non-root path, JSON content type, no redirects and at most 5 KiB. All hosted callbacks must share its origin.
* For **dynamic client registration**, POST JSON to the advertised `registration_endpoint`. Use the fields below **except** `client_id`. Save the returned ID as an opaque string. Reviewed callbacks use this route without a metadata document. When discovery advertises `sparklaunch_registration_document_path`, other hosted clients can publish the matching document at that path on their callback origin. This last option is a SparkLaunch extension. Match the client name, exact callback set, grant types and scope set. Support URL-shaped IDs. If the host cannot publish metadata or use a reviewed callback, contact support.
* Native clients can use supported loopback callbacks where enabled. Never route codes through another application's callback.

Example hosted metadata at `https://agent.example/.well-known/sparklaunch-mcp.json` (replace both origins):

```json
{
  "client_id": "https://agent.example/.well-known/sparklaunch-mcp.json",
  "client_name": "Example Agent",
  "redirect_uris": ["https://agent.example/oauth/callback"],
  "application_type": "web",
  "grant_types": ["authorization_code", "refresh_token"],
  "response_types": ["code"],
  "token_endpoint_auth_method": "none",
  "scope": "projects.read"
}
```

### Connect and select a project

1. Generate fresh state and a PKCE verifier per attempt. Open the discovered authorization endpoint with the client ID, exact redirect URI, response type `code`, state, S256 challenge and method, scope and canonical MCP resource.
2. Verify the callback state and issuer. Redeem the single-use code at the discovered token endpoint with the same redirect, client ID, resource and PKCE verifier. Store tokens in the host's secure credential store and atomically replace rotated refresh tokens. Never put credentials in prompts, skills or logs.
3. Initialize the MCP session. Call `projects.list` with `{}`. Each result in `items` contains a display name and a numeric `project_id`. To include archived projects, pass `{"include_archived": true}`. Confirm the user's choice by name. Never guess an ID or use another user's project list.
4. Call `projects.get` with the selected `project_id`. Pass it as a tool argument on each project-scoped call. Keep the value internal. Check `connection_permissions` and `effective_permissions` before proposing any write. The read-only example grants no CRM access. For CRM, follow the [CRM guide](../src/skills/sparklaunch-sales-crm/SKILL.md) and request only the necessary additional permissions.

Python example using an initialized, authorized MCP SDK session and an exact project name:

```python
async def inspect_project(session, name):
    listed = await session.call_tool("projects.list", arguments={})
    data = listed.structuredContent or {}
    if listed.isError or data.get("ok") is not True:
        raise RuntimeError("Check the connection and projects.read permission")
    matches = [row for row in data["items"] if row["name"] == name]
    if len(matches) != 1:
        raise ValueError("Select one accessible project with a unique name")
    selected = {"project_id": matches[0]["project_id"]}
    result = await session.call_tool("projects.get", arguments=selected)
    details = result.structuredContent or {}
    if result.isError or details.get("ok") is not True:
        raise RuntimeError("Check project access")
    return selected, details["effective_permissions"]
```

### Troubleshooting

| Symptom | Action |
| --- | --- |
| Client ID field is empty | Use the matching preset in Profile. If copying fails, select the value and copy manually. |
| No approval screen after copying a request | Paste the request into the agent and start sign-in there. Copying alone makes no changes. |
| Skills installed, no tools | Configure the remote MCP connection and start a fresh session. |
| Redirect rejected at registration | Check discovery, exact callback spelling, and metadata availability. Changing a project header cannot fix registration. |
| Invalid authorization request | Restart in the host. Check the required fields and PKCE. Do not reuse the browser URL. |
| HTTP 429 or temporary discovery failure | Pause and retry with backoff. Reuse an existing registration where possible. |
| Connected but missing a project or permission | Verify the account, membership, scopes, role and plan. Do not retry an uncertain write without checking its result. |

For help, email support@sparklaun.ch with the host name, UTC time, stage and error code. Omit query strings, authorization URLs, tokens, codes and customer data.
