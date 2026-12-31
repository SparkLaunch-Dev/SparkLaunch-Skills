# Host compatibility and portable inputs

These are the repository's recorded adapter contracts and evidence boundaries,
collected from the README during the September 8, 2026 cleanup. They are not a
fresh live-client or production audit. Check [release-state.json](../release-state.json)
and the [release runbook](../submission/public-release-runbook.md) for candidate
identity and acceptance requirements. Package paths below are relative to the
repository root.

## Host support

For hosted Meta Muse, Postman and independent remote MCP clients, see the
[connection guide by host](custom-mcp.md#choose-a-connection). A setup preset
provides a public Client ID. The host must still complete sign-in and consent.
The table below covers packaged adapters. Check live issuer discovery for available
registration methods. A downloadable skill alone does not establish OAuth access.

| Host | Generated package | Protected MCP status | Distribution boundary |
| --- | --- | --- | --- |
| ChatGPT and Codex | `plugins/sparklaunch/` | Host-managed OAuth; existing ChatGPT submission and Codex metadata retained | [Public ChatGPT listing](https://chatgpt.com/plugins/plugin_asdk_app_6b17abfe7e1081919f030c710620c61c). Repository changes ship separately from the live version. |
| Claude chat, Desktop, Cowork and Claude Code | `plugins/claude/sparklaunch/` | [Plugin or direct connector](../adapters/claude/DISTRIBUTION.md) with browser OAuth | [Claude.ai plugin and connector tested](../submission/claude.md). No directory listing claimed. [Disconnect instructions](../adapters/claude/DISTRIBUTION.md#disconnect-in-claudeai). |
| Cursor | `plugins/cursor/sparklaunch/` | Client-managed MCP OAuth | Apache-2.0 package and catalog candidate; native acceptance and Marketplace review pending |
| Gemini CLI | `plugins/gemini/sparklaunch/` | `/mcp auth sparklaunch` through Gemini CLI | Enterprise/API-key-supported legacy-CLI candidate; individual Free/Pro/Ultra access moved to Antigravity CLI in June 2026; live proof remains pending |
| Muse Code | `plugins/muse/sparklaunch/` | `muse mcp login sparklaunch` through separately enabled user settings | Muse Code 1.5.0 install, production OAuth, synthetic account reads and logout passed. Full native workflow checks are pending. |
| Muse consumer app | [Connector candidate](../submission/muse-connector.md) | Read-only scoped OAuth on a dedicated Muse profile | Meta validated both test accounts and listed five read-only tools. Approval is pending. |

Google's [June 18, 2026 Gemini CLI notice](https://github.com/google-gemini/gemini-cli/discussions/28017) is the source for the individual-account transition in this table. The Gemini adapter remains distinct from an Antigravity plugin.

The Claude plugin and direct connector use `https://sparklaun.ch/api/mcp/claude/`.
Claude.ai exposes 139 tools including a read-only disconnect helper. Claude
Code keeps the 138 standard tools. Changing URLs requires a fresh Claude sign-in.
The shared Streamable HTTP endpoint remains available for manual connections
and existing clients.

```text
https://sparklaun.ch/api/mcp/
```

No package contains a bearer token, API key, client secret, authorization code, or static authorization header. Never add one as a workaround.

## Portable inputs

`incorporation.update_draft` accepts exactly one of two address-free sources:

- a closed structured `draft` object, portable across MCP hosts; or
- `draft_file`, only when the current host supplies a server-supported UTF-8 JSON file reference.

The same 256 KiB serialized limit, nested extra-field rejection, address-field rejection, expected-version check, and idempotency contract apply to both paths.

`crm.ingest_business_card` remains intentionally narrow. It accepts only a server-approved short-lived HTTPS host file reference; callers must not substitute arbitrary URLs, base64, or data URLs.

For hosts without supported attachment metadata, `crm.prepare_business_card_import` creates an expiring first-party handoff without importing anything. The founder signs in to SparkLaunch and explicitly chooses **Upload and import**; `crm.get_business_card_import` then reports safe status. The page, not the agent, supplies the single bounded image directly to the CRM ingestion path after current user/project access is rechecked. Service `1.4.0` and both handoff descriptors are live; the direct production probe matched the candidate's 61-name tool set and checked every listed tool's output-schema root and annotation triplet. It did not retain a full-descriptor hash, and native-host plus end-to-end import execution remain unverified.

OAuth portability has the same evidence boundary. Existing DCR is the production-verified registration path. Service `1.4.0` includes feature-gated Client ID Metadata Document support with bounded-fetch, SSRF, redirect, persistence/cache, and DCR-regression controls; availability is deployment-specific. Check discovery before using a URL client ID.

Return to the [project overview](../README.md) or [contributor guide](../CONTRIBUTING.md).
