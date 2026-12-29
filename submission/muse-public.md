# SparkLaunch for Muse Agent

**Local replacement draft.** After deployment, update the existing SparkLaunch
submission to the canonical endpoint below. The previous URL remains available
for outstanding grants and the current review. The [five-tool profile](muse-connector.md)
records the original pilot. Directory publication depends on Meta approval.

## Proposed listing

**SparkLaunch** — Turn a launch report into a plan your team can act on.

Compare landing-page results, check campaigns, organize leads and assign
follow-up work in your SparkLaunch projects. Review branding, validation,
equity, incorporation progress, financial close and investor rooms. You choose
the permissions to grant. Check the target and approve changes before Muse
acts. Some features require a paid plan, credits or a specific project role.

Example request — “Compare my waitlist pages over the last 14 days. Show
visits, clicks and signups for each. Suggest one experiment and ask before
creating a private task for it.”

## Technical details

| Field | Proposed value |
| --- | --- |
| Connection | Existing MCP over Streamable HTTP |
| Hosted MCP endpoint | https://sparklaun.ch/api/mcp/muse/ |
| API documentation | https://sparklaun.ch/api/docs |
| Access requirements | [Copy for the portal](muse-public-access.txt) |
| Authentication | Public OAuth client, dynamic registration, S256 PKCE, authorization code and refresh |
| Scopes | Request all 34 listed permissions for each isolated credential check. Ordinary connections should request only the permissions needed. |
| Tool permissions | 48 reads and 73 writes. Propose per-use approval for all writes. Meta determines the final classification. |
| Static resources | Landing page metrics and Launch readiness checklist |
| Prompts | `landing_report`, `launch_readiness`, `room_review` |

The public [server snapshot](../contracts/muse-public-tools.snapshot.json)
includes the input and output schemas. Use `python scripts/build_muse_connector.py --public`
to add review classifications. `sensitive_write` is a recommendation for Muse.
`requires_confirmation` describes a separate SparkLaunch confirmation step.
Even a tool without that step may act immediately when called. The read
`crm.get_business_card_import` requires `crm.write` to check a prior import.
The other 47 reads can be evaluated without that permission. The native
business-card tool expects a file reference. Use synthetic images only.

## Reviewer walkthrough

1. After the safeguard release, use the secure Credentials flow with two
   separate synthetic accounts. Check the exact platform test callback and the
   separate sample workspace notice. Stop on a real-account warning. Authorize
   all 34 scopes in each session. Confirm distinct synthetic profiles and project
   IDs. Check that neither account can read or edit the other's project.
   Keep passwords and tokens out of notes.
2. Compare the authenticated listing to the exported names and schemas.
   Open both guides, retrieve all three prompts and check that fetching
   them performs no writes. Prompt execution is a separate action.
3. On each account use `projects.list`, `projects.get`,
   `landing.list_projects`, `landing.get_project` and `landing.get_analytics`.
   Compare the Launch Waitlist and Empty Draft fixtures for 14 days. Expect
   five views, two clicks and one submission on the first and zeros on the
   second immediately after setup. Include the effective reporting window.
4. Record the starting task list. Ask for a uniquely named private task.
   Deny the tool in Muse and verify that no task was added. In a new request
   approve one task in the selected project. Read it back, verify exactly
   one record, then approve deletion with its current version. Confirm the
   original list is restored. Do not retry a denied action.
5. Revoke only a disposable test connection. Preserve both Meta review grants.
   Check SparkLaunch Profile → AI Agent Connections
   and verify loss of access and refresh for that grant only. If Muse leaves
   it active, revoke it there and record the native disconnect as unresolved.

## Historical check on December 26, 2026 using the previous URL

Controlled OAuth tests against production passed for all three callback
URLs with the existing review client. The test used a single synthetic
account and only `landing.read` and `projects.read`. Each flow verified denial,
approval, S256 exchange, refresh, explicit revocation and audience isolation.
The full listing matched all 121 tool definitions on each callback. Both
resources and all three prompt templates loaded. The 14-day sample showed
five views, two clicks and one submission. The empty draft showed zeros.
The original connections and drafts were preserved. This check did not
execute writes, use Meta's sign-in UI or test native disconnect.

## Before saving or submitting

1. Wait for the owner to deploy the frontend and complete the backend rollout.
   Check discovery at `https://sparklaun.ch/.well-known/oauth-protected-resource/api/mcp/muse/`.
   Confirm the exact resource, 34 scopes and sample isolation on a disposable grant.
2. Edit Technical details on the existing submission. Saving a changed endpoint
   can reset server verification and both credential checks. Complete any new
   domain challenge and verify the public client, all three exact callbacks,
   S256 and the 34 scopes in the access instructions. Keep secrets out of this repo.
3. Use fresh PKCE sessions and the walkthrough above. Require two validated
   accounts, both grants on the canonical audience with all 34 scopes, 121
   tools (48 reads and 73 writes), two resources and three prompts. Check the
   saved listing and data disclosures before requesting replacement review.
   Submission and approval are separate steps. Keep the previous endpoint
   enabled until outstanding clients have migrated.

### Reviewer safeguards

- The credential-test callback seeds its own fixtures. The historical
  maintenance check for persistent drafts uses the original five-tool
  contract and cannot verify the isolated workspaces. For those drafts
  use a separate two-scope native connection with the synthetic account.
- New grants using the platform credential-test callback get independent
  encrypted sample workspaces. They include Growth project ownership, a task,
  two drafts, campaign events, CRM, branding, validation, founder operations,
  cap table, room and a sample incorporation entitlement. The first tool call
  seeds each workspace. Refresh preserves it. Revoking the grant erases it.
  Connecting through either native callback still runs real operations.
  Run no live filings, public links or real invitations in review.
- Revisit the five-tool data questionnaire. Include profile email, CRM
  contacts and uploads, team and invitee information, financial and equity
  records, case data and shared documents. Map each action to actual service
  providers, recipients, retention and deletion. Revoking a connection does
  not undo workspace edits, sent invitations, published material or downloads.
  Check logging and disconnect behavior again. Do not reuse claims limited
  to aggregate reports or promise automatic revocation without evidence.
- Make the expanded tool documentation available to reviewers and confirm
  that the listing describes more than the original report. Review against
  [Meta's Connector Guidelines](https://platform.muse.ai/docs), especially
  sections 3, 4, 5 and 6. Full enumeration alone does not verify tool execution.

## Reproducible checks

From the public repository root, run the snapshot check with a matching
SparkLaunch backend checkout alongside it. Catalog generation and the public
tests work from the snapshots alone.

```text
python scripts/export_tool_contract_snapshot.py --surface muse-public --check
python scripts/build_muse_connector.py --public
python -m pytest tests/test_muse_public.py tests/test_muse_adapter.py tests/test_muse_preview.py tests/test_muse_write_preview.py -q
```

The default builder and `--public` both describe the canonical connector. The write
rehearsal uses simulated receipts and cannot substitute for the public catalog.
