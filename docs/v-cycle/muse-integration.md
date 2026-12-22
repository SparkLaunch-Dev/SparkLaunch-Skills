# SparkLaunch for Muse

The public repository already generated a skills-only Muse Code package. Meta's
documentation, checked December 17, 2026, describes native Muse Code plugins,
settings-based MCP OAuth and a separate consumer review process for MCP
integrations. [Muse Code plugin docs](https://meta-models.github.io/muse-code-sdk/1.4/guides/plugins/) ·
[Muse Connector Guidelines](https://platform.muse.ai/docs)

## Local Muse Agent write preview

Run `python scripts/build_muse_connector.py --write-preview` to inspect the
[separate write catalog](../../contracts/muse-write-preview-tools.snapshot.json).
It lists **75 tools** with 24 available permissions. The 47 reads below are
joined by 28 of the 73 ChatGPT write tools in version 1.11.0. The write
profile adds a version to each result from `tasks.list` for safe edits.
The default command and `--preview` still emit read-only catalogs.

| Permission | Tools | What changes |
| --- | --- | --- |
| `projects.write` | `projects.create`, `projects.update` | Create a project using its name and business description. Review and confirm edits to name, industry, stage, business model or entity type. |
| `landing.write` | `landing.create_project` | Create a private draft from a page name, product name and one-liner. Select a template and call to action. Only the page ID, name and status are returned. |
| `landing.write` | `landing.generate_content` | Simulate AI copy from a product name and one-liner. Omit the page ID for an unsaved sample. Supply the page ID and confirm to replace its private draft. |
| `landing.write` | `landing.publish` | Review the exact source, headline and local path. Confirm to set the published version in memory. No public site changes. |
| `projects.write` | `projects.invite_collaborator` | Review the address and Editor or Owner role. Confirm to create or reissue a pending invitation. Email delivery is suppressed and the recipient gains no access. |
| `campaigns.write` | `campaign_create`, `campaign_pause`, `campaign_archive` | Confirm creation of an active campaign, pausing it or ending it and deactivating its shortlinks. The archive review counts active links. The receipt counts all inactive links after archiving. |
| `campaigns.write` | `shortlink_create`, `shortlink_rotate` | Review and confirm a new redirect or a replacement destination on an active campaign. Receipts give a local link ID and slug. |
| `projects.write` | `tasks.create`, `tasks.update`, `tasks.delete` | Create a private task for yourself. Review and confirm changes to title, priority, due date or status, or confirm permanent deletion. |
| `campaigns.write` | `qr_generate` | Render an inline 256–1024 pixel PNG for an active campaign redirect. The encoded URL uses `example.invalid`. No theme, logo fetch or file storage. |
| `campaigns.write` | `lead_capture_ingest` | Use only consented synthetic data. Record an unverified address, link its CRM lead and preserve existing CRM details. Optional shortlinks must belong to the campaign. |
| `crm.write` | `crm.update_contact`, `crm.update_lead` | Confirm name, title, phone and email changes. Leads also support company and qualification status. Conversion and note replacement are excluded. |
| `crm.write` | `crm.move_deal`, `crm.refresh_contact_summary` | Confirm a stage in the same pipeline or replace a contact summary with a simulation based on recent activity counts. |
| `crm.write` | `crm.prepare_business_card_import`, `crm.ingest_business_card`, `crm.delete_business_card` | Create a pending local intent without an upload link. Separately confirm importing a sample into a new or existing contact or deleting its sample activity. |
| `logos.write` | `crm.generate_logo` | Check the logo allowance and save a placeholder PNG in the test database. No paid generation or file delivery. |
| `crm.write` | `crm.create_lead` | Create a private lead with a name, company or email and optional title. Return the lead ID. |
| `crm.activity.write` | `crm.log_activity` | Record a past call, email, meeting or note for a contact. No message is sent. |
| `crm.activity.write` | `crm.add_contact_note`, `crm.add_lead_note` | Review and confirm an append-only note. A new contact note clears the previous generated summary. |

Every write requires a unique idempotency key. All except `projects.create`
also require the selected project. New projects queue their included validation
in memory. No worker runs that job. The local rehearsal permits only HTTPS
destinations with a hostname and simple path, without credentials, query
parameters or fragments. It never visits the supplied URL.

Campaign and redirect tools retain ChatGPT's public-effect annotations even
though these tests only change in-memory records. Review the destination,
selected campaign and any links affected. Changed reviewed fields or a changed
set of links at archive time require a fresh approval. The free project plan
does not include campaign writes.

For a task update or deletion, first read the current version. When the server
returns `confirmation_required`, show the user the exact target and change,
including any note they supplied. Wait for explicit approval before sending
the same arguments and key with the one-time token. Keep tokens private.
On an uncertain outcome, check the record and reuse the same key for a retry.
If the version changed, refresh the task and seek approval for a new action.

The synthetic backend tests exercise these steps over local Streamable HTTP.
The write preview requires a shared in-memory SQLite database. The model
response is synthetic. SparkLaunch builds the request and parses the response
using its normal copy service. No live AI quality or native Muse approval flow
has been verified.

Use the generated shortlink ID with `qr_generate`. Scanning the result
should show a non-live URL. Run `lead_capture_ingest` separately with the
campaign ID and a `lead_payload` containing a synthetic email. The preview
disallows verification and investor sync flags. For card import use only
`{"file_id":"sample-card","download_url":"https://example.invalid/card.png"}`
as `business_card_file`. No URL is fetched. The import receipt supplies
the person and activity IDs for the deletion rehearsal. Import and deletion
clear the saved summary. Contact and lead receipts omit private details.

All CRM writes in the ChatGPT catalog have a local counterpart. The remaining
45 writes cover palettes, validation, cap tables, founder operations and
monthly closes, incorporation, SparkClose and SparkRoom. The import status
read remains excluded as explained below.

Ordinary pages publish their latest preview if one exists, otherwise the draft.
Toolkit pages publish the draft. A changed source or invitation revision
requires a fresh approval. The preview blocks first publication if it would
also activate a linked QR campaign. The address appears in the invitation
review only. Receipts omit recipient addresses, invite tokens and preview links.

No production permissions,
hosted endpoint or Meta submission changed. Review consent, retention and
disconnect behavior for writes before considering a hosted test.

Regenerate with `python scripts/export_tool_contract_snapshot.py --surface muse-write-preview`
from a matching sibling checkout. Append `--check` for comparison only.
Run `python -m pytest tests/test_muse_adapter.py tests/test_muse_preview.py tests/test_muse_write_preview.py -q`
to verify all three catalogs in a standalone public clone.

## Local Muse Agent read-only preview

Run `python scripts/build_muse_connector.py --preview` to inspect the
[offline preview](../../contracts/muse-preview-tools.snapshot.json) from a public
clone. The default command still emits the submitted five-tool catalog. This
preview has no deployment, public endpoint, release bundle or Meta submission.
It is independent of the Muse Code skills package.

The preview covers **47 of 48** ChatGPT tools marked read-only in version 1.11.0.
The five pilot tools cover projects, landing pages and landing analytics. These
42 additional tools use the same backend handlers with narrower response fields.

| Workflow | New read tools | Output boundary |
| --- | --- | --- |
| Connected account | `get_profile` | Account ID and display name. Requires both `openid` and `email`. Omits the email address. |
| CRM contacts and leads | `crm.search_contacts`, `crm.get_contact`, `crm.get_contact_workspace`, `crm.search_leads`, `crm.get_lead`, `crm.get_lead_workspace` | Names, titles, lead company and status, activity types and dates. Searches match only visible fields. Omit email fields, phone numbers, messages, notes and attachments. |
| CRM pipeline | `crm.list_deals`, `crm.get_activities`, `crm.get_dashboard` | Deal names, stages, status, activity metadata and sales or investor counts. Missing pipelines stay uninitialized. |
| Acquisition | `campaign_stats`, `landing.get_leads` | Clicks, scans, submissions and conversions for a known campaign ID and time window. Landing submissions expose IDs and timestamps only. |
| Founder operations | `founder_ops.workspace`, `founder_close.workspace`, `founder_close.get`, `founder_close.room_review` | Obligations, task titles, due dates, monthly close gates, evidence freshness and room sharing controls. Room review requires both `founder_close.read` and `sparkroom.read`. |
| Financing | `sparkclose.list_scenarios`, `sparkclose.get_scenario`, `sparkclose.list_investments`, `sparkclose.get_investment`, `sparkclose.model_safe`, `sparkclose.readiness` | Scenario names and freshness, investment state and currency, SAFE estimates and readiness counts. Omit investor identities and investment amounts. Readiness is unavailable until a diligence workspace exists. |
| Incorporation | `incorporation.check_entitlement`, `incorporation.get_case`, `incorporation.validate` | Access, case ID, version and status. Omit participant, filing and payment details. |
| Equity planning | `cap_table.dilution_preview`, `cap_table.simulate_raise`, `cap_table.fully_diluted`, `cap_table.hiring_impact` | Unsaved share, option pool and ownership estimates. |
| General tasks | `tasks.list` | Titles, priority, status and due dates. Assignees and descriptions stay private. |
| Branding | `branding.list_palettes`, `branding.get_palette` | Saved names, favorite flags and hex colors. Omit source images and prompts. |
| Idea validation | `validation.list_projects`, `validation.get_project` | Study status, analysis availability and update time. Omit research and working documents. |
| Cap tables | `cap_table.list`, `cap_table.get`, `cap_table.get_usage` | Planning share counts, ownership basis and usage. Omit stakeholders and transaction records. |
| SparkRoom | `sparkroom.list`, `sparkroom.get`, `sparkroom.list_documents`, `sparkroom.list_share_links`, `sparkroom.get_analytics` | Room and document metadata, link status and activity totals. Omit file contents, URLs, credentials and viewer identities. |

Two static Markdown resources explain landing metrics and launch readiness.
Three prompts (`landing_report`, `launch_readiness`, `room_review`) guide
project selection and evidence gathering. The client chooses how to display them.
Getting a prompt never executes a tool. Private data still requires a separate
authorized call. See the MCP specifications for [resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources)
and [prompts](https://modelcontextprotocol.io/specification/2025-11-25/server/prompts).

`crm.get_business_card_import` remains excluded. It requires `crm.write` and
can update stale imports during lookup. The preview requests no write scope.
Only the local synthetic OAuth fixture allows the full set of 18 permissions.
Names and titles can still contain personal data. The submitted consent text
covers only the two pilot scopes. Reassess privacy disclosures, consent and
review requirements before any hosted use.

With the matching sibling backend checkout, regenerate only the local preview
using `python scripts/export_tool_contract_snapshot.py --surface muse-preview`.
Append `--check` for a read-only comparison. Run
`python -m pytest tests/test_muse_adapter.py tests/test_muse_preview.py -q`
to verify both catalogs offline.

## Requirements

| Requirement | Parent and priority | Implementation and verification |
| --- | --- | --- |
| PRD-MUSE-001. SparkLaunch shall offer Muse workflows from the existing public cross-host source. | User request, must | Inspect repository visibility and generated input provenance. Build all host packages and verify that the OpenAI portal ZIP retains its recorded hash. |
| PROD-MUSE-001. The first consumer connector candidate shall let a founder review landing-page status and private analytics in a selected project. | PRD-MUSE-001, must | T-MUSE-001 checks the five-tool role- and scope-bounded catalog. Live acceptance uses a synthetic project with and without data and a second account with no access. |
| ARCH-MUSE-001. The consumer catalog shall project an explicit allowlist from the shared MCP contract. | PROD-MUSE-001, must | T-MUSE-001 checks exact names, scopes, upstream schemas and classifications. Before host review, the backend must enforce the same allowlists on discovery, invocation and responses. |
| SYS-MUSE-001. The consumer build shall fail if a selected tool becomes a write, gains an unreviewed scope, or disappears. | ARCH-MUSE-001, must | T-MUSE-002 mutates the source contract and verifies rejection. |
| PROD-MUSE-003. Rehearse expanded founder reads, static resources and user-selected prompts locally. | PRD-MUSE-001, draft | T-MUSE-005 compares the preview to the submitted and ChatGPT contracts in `tests/test_muse_preview.py`. Backend TC-MCP-013 exercises the real protocol with synthetic data. |
| PROD-MUSE-004. Rehearse task, CRM, project, landing draft and campaign changes locally with explicit permissions and retry protection. | PRD-MUSE-001, draft | T-MUSE-006 validates the isolated catalog in `tests/test_muse_write_preview.py`. Backend TC-MCP-013 verifies approval, retry, version and access boundaries. |
| PROD-MUSE-002. Muse Code shall install all canonical SparkLaunch skills as one plugin. | PRD-MUSE-001, must | T-MUSE-003 compares the manifest to the canonical list and uses Muse Code to validate, install and find the skills in an isolated store. |
| IMPL-MUSE-001. Muse Code shall use its native settings and OAuth for an explicitly enabled SparkLaunch connection. | PROD-MUSE-002, must | T-MUSE-004 verifies the disabled, optional credential-free example and actual Muse Code 1.5.0 public-client OAuth, synthetic report, and disconnect. Production CLI OAuth, authenticated reports and logout passed December 18. |

## Scope and gaps

- Product and functionality cover the consumer launch check-in and native skill
  installation. The consumer pilot assumes the report itself is the outcome and
  minimizes data access with aggregate metrics and an explicit project choice.
- Architecture and compatibility reuse existing skill, release, and MCP
  contracts. The native package has no executable capabilities or configured
  MCP server. Its separate settings example can be enabled by the user. Older
  clients retain the individual skill installation route.
- Security and privacy use explicit read scopes for the consumer pilot and
  host-managed credentials for the native workflow. Only contract schemas and
  synthetic walkthrough instructions belong in the public repo. No new
  retention, performance, localization, accessibility, or data migration target
  applies to these package and contract changes.
- GAP-MUSE-001 remains open for business verification, the data processing
  questionnaire and Meta approval. The native private Muse Agent connector passed manual
  public-client OAuth on December 18. Actual native automatic registration
  exposed the `logo_uri` and reviewed HTTPS `application_type=native`
  compatibility issues. After the owner deployed both fixes, the December 19
  native automatic registration returned HTTP 201 and completed the actual
  PKCE callback, five-tool catalog and blind synthetic report in production.
  The temporary permission, connector, test grant and pages were removed.
  On December 20 Meta received the application, validated both synthetic
  accounts and listed all five read-only tools. See the
  [credential test](../../submission/muse-oauth-review.md#meta-oauth-credential-test).
- GAP-MUSE-002 remains open for native Muse Code model-driven prompts. Muse Code 1.5.0
  completed headless OAuth against both local and production SparkLaunch.
  Reads with the CLI-issued grant and logout passed in both environments.
- GAP-MUSE-003 excludes the CRM dashboard from the read-only pilot. Backend
  inspection found that requesting the dashboard can create default pipelines
  when they are missing. Future CRM approval requires a side-effect-free tool
  or classification that reflects pipeline creation.
- GAP-MUSE-004 required a Muse-specific output contract. The local backend
  now projects replies through closed response models and reports the actual
  plan-limited window. The checked-in Muse contract snapshot is exported from
  the shared runtime. The hosted synthetic catalog matched this snapshot.

## Verification

| Check | Result |
| --- | --- |
| PRD-MUSE-001 | GitHub reported `PUBLIC`. `python scripts/sync_plugin.py` verified 393 generated files across five hosts, and `python scripts/build_release_bundles.py` built every archive. The OpenAI portal ZIP matched the recorded SHA-256 `B80323E1F9D8409BED8F7F8EDD7AC7321A469B46DB2738916D09DA72B431FFCD`. |
| T-MUSE-001 and T-MUSE-002 | `python scripts/build_muse_connector.py` produced five reads and two scopes from the Muse and full-runtime snapshots. `tests/test_muse_adapter.py` exercises scope and annotation drift, removed tools, and a missing closed response schema. The same local backend worktree matched the full, ChatGPT and Muse snapshot checks. |
| T-MUSE-003 | Windows Muse Code `1.4.28` validated the checkout and extracted ZIP with zero diagnostics. An isolated plugin store installed the package and discovered 12 enabled SparkLaunch skills. |
| T-MUSE-004 | The CLI recognized the packaged settings and refused login while the entry was disabled. `python scripts/verify_production_contract.py --public-only` matched SparkLaunch's public OAuth metadata on December 9, 2026 UTC. This public probe made zero business tool calls. |
| Local regression | `python -m pytest -q` finished with 437 passed and 6 skipped. Public repository, generated package, OpenAI submission, and pending release checks passed. |
| Hosted synthetic acceptance | December 10 and 17, 2026. OAuth and the five-tool consumer report passed on the dedicated HTTPS test deployment. Actual Meta credential and prompt execution remain pending. |
| December 17 native acceptance | The Muse Code 1.5.0 binary installed twelve skills. Its dynamic registration revealed a bounded loopback nonce path missing from SparkLaunch's validator. After the shared backend fix, the native CLI completed headless PKCE against a local full MCP endpoint. The grant retrieved projects, landing pages and the seeded one-view, one-click, one-submission report. CLI logout revoked the grant. Native model-driven prompts and refresh remained pending at that date. |
| December 18 production acceptance | Shared production backend commit `3e9bf5061269b5b82ac9975ddc6779cde2330c27` returned the dedicated two-scope discovery and five read tools. All three documented callbacks passed an emulated provider flow, including consent, token exchange, read reports, refresh and revocation. Actual Muse Code 1.5.0 installed all twelve skills, completed headless OAuth using `/oauth/callback/<nonce>`, retrieved populated and empty draft reports using the CLI-issued grant, and logged out with server-side revocation. Both temporary drafts and grants were removed. |
| December 18 native Muse Agent acceptance | The signed-in native private connector completed manual public-client OAuth through `https://agent.meta.ai/api/hatch/oauth/callback`, with first-party API-assisted consent by the synthetic reviewer. The actual MCP initialization negotiated `2025-11-25`; discovery returned the five approved read-only tools. A native Muse prompt retrieved both draft statuses, the seeded 3 views, 1 click and 1 submission, and all-zero counts for the empty draft over 14 days. A temporary user-approved website permission was removed after the test. The private connector was disconnected, the server grant revoked, and the two temporary drafts deleted. Automatic registration and Meta's Credentials-page test remain pending. No Meta submission occurred. |
| December 18 local automatic-registration fix | Shared backend commit `74bb68d6f428a4d61628f0f713af8cd53b0bfeab` accepts optional `logo_uri` as bounded, inert HTTP(S) metadata. The new Muse-style automatic registration walkthrough reproduced HTTP 422 before the fix and passed the actual local route, consent, PKCE, report, isolation, refresh, and revoke flow afterward. The nine focused cases and broader 609-test MCP/Muse/WAF matrix passed; one live staging test was skipped. Production deployment is reserved for the account owner, followed by a new actual native connector run. |
| December 19 production re-verification and local follow-up | Production `198120d94cbadd287558b825e5b98cdd5b405cf5` accepted `logo_uri` and both reviewed consumer callback URLs. Native DCR returned 400. The isolated one-request diagnostic observed `application_type=native` with `https://agent.meta.ai/api/hatch/oauth/callback`; replay confirmed `invalid_client_metadata`. The temporary diagnostic was removed. Local backend commit `8a8735b12740d9c4c9d94231755336d33c69be61` accepts reviewed HTTPS redirects for public native clients, and 610 MCP/Muse/WAF tests passed with one skipped live staging case. The separate native manual-client production run completed OAuth and the actual five-tool report with independently matched 5 views, 2 clicks, 1 submission, and all-zero empty draft. Temporary website permission, connector, grant, and both drafts were removed. Follow-up deployment and native automatic DCR remain pending; nothing was submitted. |
| December 19 native automatic acceptance | Owner-deployed `e9979a4609f22489115a96f6eabf73423508a68e` (`prod-20261219-115217`) includes both registration fixes. Actual native Muse Agent DCR returned HTTP 201 and the real callback token exchange returned 200. First-party API-assisted synthetic consent established the exact two read scopes on the dedicated resource. Muse initialized protocol `2025-11-25`, discovered the exact five read tools, and returned a blind populated draft report of 4 views, 2 clicks and 1 submission and an empty draft of all zeros over 14 days. The results match the independent seed. Website permission, custom connector, test grant and temporary pages were removed; prior connections were preserved. A controlled lifecycle replay using the native-registered public client passed denial, resource isolation, refresh rotation and grant-family revocation. The existing hosted consumer and native Muse Code CLI walkthroughs also passed on this release. Meta review and its portal credential check remain pending. |
| December 19 persistent review fixture | The existing synthetic production reviewer authenticated and retained its Growth-plan project. Two private drafts remain with 14-day aggregate activity of 5 views, 2 clicks and 1 submission, and all zeros. Both reports passed a repeatable verification run. The dedicated public review client registered all three documented callbacks and passed the controlled credential-test callback, PKCE, read scope and resource checks, tool catalog, refresh and revocation. Temporary verification grants were removed and prior connections preserved. The secure reference is retained locally. Meta's actual Credentials-page test and submission remain pending. |
| December 19 local catalog description correction | The Muse runtime now describes the exact ID, name and publication status returned by `landing.get_project`. The authenticated local MCP test verifies the descriptor, closed response schema and matching actual structured/text response. All eight Muse backend tests passed; the Skills suite passed 438 tests with six skipped. The regenerated Muse catalog and full, ChatGPT and Muse runtime snapshot checks passed. Production deployment of the metadata correction remains pending. |
| December 20 production catalog acceptance | After the owner deployed the correction, the live production Muse endpoint returned all five exact local descriptors, including the corrected `landing.get_project` description and closed page detail schema. The synthetic reviewer authenticated via the controlled native callback protocol, and all five live structured and text responses validated against their advertised schemas. Both persistent drafts returned the exact 14-day counts of 5 views, 2 clicks and 1 submission, and all zero. Refresh, revocation and cleanup passed. The signed-in portal still displays the completed Overview and Technical specs at Review, with all three attestations unchecked. Actual Meta Credentials-page test and submission remain pending. |
| December 20 portal credential test | Meta confirmed the application and host, validated two synthetic logins, and listed five read-only tools. Technical details were submitted. Business verification, the data processing questionnaire and approval remain open. |
