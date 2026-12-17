# Connect a custom AI agent to SparkLaunch

## For founders

1. In the agent's **remote MCP** settings, add SparkLaunch as a **Streamable HTTP** server at `https://sparklaun.ch/api/mcp/`. Choose OAuth. Installing [SKILL.md](https://sparklaun.ch/SKILL.md) only supplies instructions.
2. Start **Connect** in the agent. Sign in on SparkLaunch, check the return domain and grant only `projects.read` for the first test. Deny any unexpected request. Wait for the agent to confirm success.
3. Ask the agent to list the projects you can access and wait for your selection. An empty result is valid. Check the signed-in account before creating anything.
4. Review or disconnect access under **Profile → AI Agent Connections**. Start a fresh connection in the agent to change permissions.

**Meta Muse hosted connector.** The expected callback is `https://agent.meta.ai/api/hatch/oauth/callback`. Check for the return domain `agent.meta.ai`. If registration rejects it, report the error and callback without query parameters. Availability depends on deployment and the host supporting public OAuth with PKCE. The separate [Muse Code adapter](../adapters/muse/README.md) remains skills-only.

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
| Skills installed, no tools | Configure the remote MCP connection and start a fresh session. |
| Redirect rejected at registration | Check discovery, exact callback spelling, and metadata availability. Changing a project header cannot fix registration. |
| Invalid authorization request | Restart in the host. Check the required fields and PKCE. Do not reuse the browser URL. |
| HTTP 429 or temporary discovery failure | Pause and retry with backoff. Reuse an existing registration where possible. |
| Connected but missing a project or permission | Verify the account, membership, scopes, role and plan. Do not retry an uncertain write without checking its result. |

For help, email support@sparklaun.ch with the host name, UTC time, stage and error code. Omit query strings, authorization URLs, tokens, codes and customer data.
