# SparkLaunch for Claude review guide

The [plugin](../plugins/claude/sparklaunch/) supplies twelve skills and one
remote MCP connector. A direct connection uses the same server without
installing skills. These checks do not establish directory approval.

## Claude.ai disconnect verification on December 30, 2026

In separate live chats for the plugin and custom connector, “Disconnect
SparkLaunch” selected `review_sparklaunch_disconnect`. Each link opened the
matching SparkLaunch confirmation. Cancel preserved project reads. After
confirmation, a fresh read required sign-in. An expired link could not select
the new connection. See the [user steps](../adapters/claude/DISTRIBUTION.md#disconnect-in-claudeai).

## Local results on December 28, 2026

Claude Code 2.1.207 validated the generated manifest and repository marketplace
and installed the local marketplace entry into an empty configuration. It
reported twelve skills and one HTTP server. All 75 installed files matched
the generated package. Two fresh sessions using a local model stub exposed
all twelve skill names, first from manually copied skill directories and then
from the ZIP. These checks establish discovery only.

The earlier shared endpoint returned an OAuth challenge for `projects.read`. In the
local application tests, hosted and native Claude clients completed consent
with synthetic users, read a test project, refreshed access and revoked it.
These local checks cover a separate stage from the Claude.ai tests above.

## Install or connect

Follow the [installation guide](../adapters/claude/DISTRIBUTION.md) to upload
the Claude ZIP, load Claude Code locally, or add a custom connector.
Keep the final slash in `https://sparklaun.ch/api/mcp/claude/`. Use Claude’s OAuth
client with PKCE. The first check needs only `projects.read`.

### Sign-in prerequisites

| Client | Public client metadata | Expected return |
| --- | --- | --- |
| Claude chat, Desktop and Cowork | [Claude](https://claude.ai/oauth/mcp-oauth-client-metadata) | `https://claude.ai/api/mcp/auth_callback` |
| Claude Code | [Claude Code](https://claude.ai/oauth/claude-code-client-metadata) | `http://localhost:<port>/callback` or `http://127.0.0.1:<port>/callback` |

The deployed issuer must advertise client metadata support, public clients
and S256. The SparkLaunch service must accept Claude’s public metadata and
support the native loopback flow for Claude Code. Only authorization code and
refresh grants are used. Do not register a substitute callback, paste a
token or switch to another host’s endpoint if discovery fails.

## Directory drafts

Use the [developer portal](https://claude.ai/directory/manage) only after
release approval. Keep the two submissions separate and associate them
with the same product and URL.

| Field | Value |
| --- | --- |
| Plugin bundle source | `SparkLaunch-Dev/SparkLaunch-Skills` |
| Plugin path | `plugins/claude/sparklaunch` |
| Revision | Pin the reviewed release tag or branch containing the generated files. |
| MCP connector name | SparkLaunch |
| Server URL | `https://sparklaun.ch/api/mcp/claude/` |
| Authentication | OAuth with Claude’s public client metadata document (CIMD) |
| Short description | Explore a startup idea, review launch results and manage your SparkLaunch projects, leads and fundraising work in Claude. |
| Documentation | [SparkLaunch for Claude](https://github.com/SparkLaunch-Dev/SparkLaunch-Skills/tree/main/plugins/claude/sparklaunch) once released |
| Icon | [SparkLaunch logo](../plugins/claude/sparklaunch/skills/sparklaunch-platform/assets/sparklaunch.png) |
| Privacy and terms | [Privacy policy](https://sparklaun.ch/privacy-policy) · [Terms](https://sparklaun.ch/terms-and-conditions) |
| Support | [support@sparklaun.ch](mailto:support@sparklaun.ch) |

### Connector description

Connect your SparkLaunch account to find your projects, review validation
reports, compare campaign results and organize follow-up with leads. You can
also prepare brand assets, manage landing pages, plan fundraising and check
incorporation progress. Choose a project before making changes. Available
actions depend on the permissions you grant, your project role and your plan.
Review the requested action before approving a change or sharing information.

To disconnect, ask Claude **“Disconnect SparkLaunch”** while connected. Follow
the review link and confirm **Disconnect** in SparkLaunch, then disconnect
in Claude.ai. This can affect both entries if they share a connection.

## Verification

1. Run `python scripts/sync_plugin.py`, `python scripts/validate_host_packages.py`
   and `python -m pytest tests/test_claude_adapter.py -q`. Build with
   `python scripts/build_release_bundles.py`. Check the Claude archive contains
   a single root manifest, README, license, skills, recipes and `.mcp.json`.
2. After rollout, check both `/api/mcp/claude/` and `/api/mcp/claude`.
   Each should challenge for `projects.read` without a redirect. Follow
   `resource_metadata` and verify the resource is `https://sparklaun.ch/api/mcp/claude/`.
   The shared endpoint check alone cannot establish Claude readiness.
3. In an isolated test account, try the ZIP and the direct connector separately.
   Check the client identity and return host before consent. Ask “List my
   SparkLaunch projects by name and stop.” Confirm the account’s expected
   project names or an empty result. No setup step needs to create a project.
4. Confirm tool discovery with the Claude identity. The full
   [snapshot](../contracts/tools.snapshot.json) contains 138 tools. The Claude
   view must include all 138 names and flag every write with `destructiveHint`.
   On the dedicated endpoint, Claude.ai also lists the read-only
   `review_sparklaunch_disconnect` helper for 139 total. Claude Code keeps 138.
   On the dedicated endpoint, verify that Claude sees no OpenAI metadata,
   ChatGPT descriptions or attachment parameters. Test `crm.ingest_business_card`
   with a synthetic card via the private SparkLaunch upload link. Check pending
   status before upload and read back the result after explicit import.
   Test `incorporation.update_draft` with a structured non-address `draft` and
   check that stale file references fail safely. The shared snapshot retains
   its original attachment schemas. Do not claim native Claude file transfer
   without meeting [Anthropic's file requirements](https://claude.com/docs/connectors/building/files).
   Verify the [review criteria](https://claude.com/docs/connectors/building/review-criteria)
   with a synthetic workspace. Review signing, investment and public actions
   before directory submission. Do not exercise them on customer data.
5. Run the [native acceptance matrix](public-release-runbook.md) separately for
   each Claude client. Record scope escalation, refresh, revocation, a denied
   write, readback after a retry, and file handling. Verify disconnect affects
   only the selected grant. Keep tokens, callbacks containing codes and private
   account records out of the evidence.
6. Before publishing, validate the reviewed Git revision against the
   [plugin checklist](https://claude.com/docs/plugins/pre-submission-checklist)
   and complete [connector testing](https://claude.com/docs/connectors/building/submission).
   A CLI validation or project read alone cannot establish directory acceptance.
