# Local public release verification

Current preparation candidate: **0.11.5**, service contract **1.11.0**, twelve skills,
138 full-host tools and 121 public ChatGPT tools. Package and current verification
results are recorded in [the rehearsal requirements](../docs/v-cycle/reviewer-workspace-boundary.md).

Current 0.11.5 local verification on November 12: **431 passed, 6 skipped** in
640.09 seconds. The 61 release-specific tests also pass. Generated parity,
submission/host validators, public text checks, focused Ruff, deterministic
archives, archive links/tool references and pending-mode readiness consistency
pass. The six skips require Windows symbolic-link privileges. Strict release
checks continue rejecting the outstanding live prerequisites.

The preceding 0.11.4 candidate passed 431 tests with six Windows symbolic-link
privilege skips in 307.98 seconds. Its source and portal archive are preserved;
its results do not establish 0.11.5 native-host acceptance.

The preceding 0.11.3 candidate passed 416 local tests with six Windows symbolic-link
privilege skips during the November 10 audit. Its passing tests and historical
contract observations do not establish acceptance for this new candidate.
Detailed operator records are retained privately; public records contain only
sanitized contract observations and readiness states.

On December 7, the existing portal draft accepted 0.11.5 metadata with the
Business & Operations category and its original MCP endpoint. The Review
information panel opened with eight imported test cases and flagged a missing
video walkthrough URL. The draft was unsubmitted and unpublished. The portal
required uploads to match the original app's configured endpoint. See the
[draft validation record](../docs/v-cycle/portal-draft-manifest.md).

On December 8, the replacement 0.11.5 draft using `/api/mcp/chatgpt/` completed
OAuth and a portal scan of 121 tools with no findings. Codex's app catalog still
reports the replacement App ID missing. Direct authenticated contract checks,
reviewer scenario acceptance, the demo and policy review remain pending. See
the [connected-account record](../docs/v-cycle/connected-accounts.md).

Use [the release runbook](public-release-runbook.md). Do not promote historical
results or local validation into live acceptance claims.
