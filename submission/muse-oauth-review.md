# Muse OAuth and reviewer walkthrough

For the 121-tool connector at `/api/mcp/muse/`, use the
[canonical Muse Agent review guide](muse-public.md) and
[34-scope access requirements](muse-public-access.txt). Each credential-test
grant now receives its own synthetic workspace. Validate both accounts again
after moving the existing submission to the canonical endpoint.

## Archived five-tool walkthrough

This historical rehearsal used
the real SparkLaunch API and Streamable HTTP handlers with disposable SQLite
data and an in-process test client. The two `.test` origins identify the local
service and test callback inside the harness.

## OAuth configuration verified locally

| Setting | Local rehearsal |
| --- | --- |
| MCP endpoint and OAuth resource | `https://sparklaunch-review.test/api/mcp/muse/` (the final slash is part of the resource) |
| Protected-resource discovery | `/.well-known/oauth-protected-resource/api/mcp/muse/` |
| Issuer and authorization-server discovery | `https://sparklaunch-review.test` and `/.well-known/oauth-authorization-server` |
| Client | Public OAuth client registered through `/api/mcp/oauth/register` with `token_endpoint_auth_method=none` |
| Exact allowed callback | `https://muse-review-client.test/oauth/callback` |
| Grant and scopes | Authorization code with PKCE `S256`, then refresh. Scopes are `projects.read` and `landing.read`. |
| Feature flag | `ENABLE_MUSE_MCP=true` with MCP OAuth enabled. The test configures both within its process. |
| Authorization, token and revocation paths | `/api/mcp/oauth/authorize`, `/api/mcp/oauth/token`, `/api/mcp/oauth/revoke` |

The first-party consent flow checks the signed-in SparkLaunch account and lists
the requested permissions. The client uses the exact advertised `resource`
in the authorization request, code exchange and refresh. Registration uses JSON.
The token and revocation endpoints use form-encoded requests. A refusal returns
`access_denied`. Authorization codes are single-use and refresh tokens rotate.
Disconnecting through SparkLaunch's connected apps revokes the grant family.
SparkLaunch's local token defaults are five minutes for a code, 15 minutes
for an access token, and 30 days for the refresh grant.

## Hosted synthetic rehearsal

The isolated SparkLaunch test deployment verified the same OAuth grant lifecycle
over public HTTPS on December 10 and December 17, 2026.

| Setting | Hosted synthetic test |
| --- | --- |
| MCP endpoint and OAuth resource | `https://muse-review.sparklaun.ch/api/mcp/muse/` |
| OAuth issuer | `https://muse-review.sparklaun.ch` |
| Local review client's callback | `https://muse-review.sparklaun.ch/oauth/callback` |
| Client authentication | Public client, `token_endpoint_auth_method=none`, PKCE `S256` |
| Scopes | `landing.read` and `projects.read` |

The synthetic reviewer signed in by password, denied and approved consent,
completed the HTTPS callback, and read the five-tool catalog. Project isolation,
refresh and revocation passed. The current test deployment accepts the
SparkLaunch-controlled review callback. See the [subsequent portal test](#meta-oauth-credential-test) for Meta's client and callback configuration.

The test account's password belongs in the secure reviewer handoff. The
deployment's sample event dates must stay within the documented reporting window.

## Production synthetic verification — December 18, 2026

The dedicated consumer route is live at `https://sparklaun.ch/api/mcp/muse/`.
The issuer is `https://sparklaun.ch`. The same discovery and OAuth paths shown
above apply to that origin, and the resource includes its final slash. Public
client registration, authorization code with PKCE `S256`, token exchange,
refresh rotation and revocation passed against production backend commit
`3e9bf5061269b5b82ac9975ddc6779cde2330c27`.

The three documented Meta callback URLs listed below each completed an emulated
provider protocol round trip. The synthetic reviewer read the exact five-tool
catalog and two private draft pages. The populated 14-day report returned one
view, click and submission. The empty draft returned zero for all three counts.
The full MCP endpoint rejected the consumer grant, and the consumer endpoint
rejected the native grant. The temporary test pages and OAuth grants were
removed, and previous connected apps were preserved.

The initial production walkthrough parsed the returned callbacks in-process
and exchanged codes directly with SparkLaunch. The subsequent native Muse
Agent run below started an actual Meta callback and completed the report.

## Native Muse Agent production verification — December 18, 2026

The signed-in Muse Agent created a private custom SparkLaunch connector with
the production resource and the two read scopes. Its automatic dynamic client
registration returned HTTP 422. A controlled production registration probe
also returned HTTP 422 when it included the optional `logo_uri` metadata
field; without that field, the same public-client configuration registered
successfully. The native request body was unavailable, so the exact cause of
that first registration failure remains unconfirmed.

The native secure manual client-ID form accepted a pre-registered public
client using PKCE `S256`, no client secret, and the two read scopes. Muse
started authorization with `https://agent.meta.ai/api/hatch/oauth/callback`.
The disposable reviewer authenticated through SparkLaunch's first-party API,
approved the scoped grant, and returned to Muse's actual callback. The real
grant and authenticated MCP initialization were verified with negotiated
protocol `2025-11-25`.

One-time network approvals delayed the first tool-discovery attempt and a
subsequent request was denied by Muse's network policy. With the account
owner's approval, a temporary website permission for `sparklaun.ch` and its
subdomains allowed a fresh report task to complete. Muse discovered exactly
`landing.get_project`, `landing.list_projects`, `landing.get_analytics`,
`projects.get`, and `projects.list`, located the synthetic reviewer project,
and returned the following independently seeded results over 14 days.

| Synthetic private page | Status | Views | Clicks | Submissions |
| --- | --- | ---: | ---: | ---: |
| Populated draft | Draft | 3 | 1 | 1 |
| Empty draft | Draft | 0 | 0 | 0 |

Both reports matched the fixture exactly. Muse's website approval was removed,
the custom connector was disconnected, the remaining server-side grant was
revoked, and both temporary drafts were deleted. Existing connections were
preserved. The public client registration remains without a reviewer grant;
the public OAuth API provides grant revocation and no client deletion route.

The shared backend now has a local compatibility fix for automatic registration
in commit `74bb68d6f428a4d61628f0f713af8cd53b0bfeab`.
It accepts an optional bounded HTTP(S) `logo_uri` as registration metadata and
returns the parsed value in the registration response. The local native-callback
walkthrough passed using Muse-style client metadata, including `logo_uri`, and
the existing exact callback, scope, and public-client validation. The focused
backend run passed all nine cases, and the broader MCP, Muse, and WAF matrix
passed 609 tests with one intentionally skipped live staging check. The owner
deployed this fix in the December 18 production release; the native follow-up
is recorded below.
SparkLaunch's advertised `/.well-known/sparklaunch-mcp.json` extension
describes client-origin metadata for unallowlisted hosted callbacks, so
the response from that path on SparkLaunch's own origin is unrelated to
the reviewed Muse callbacks. The actual Meta Credentials-page test,
its SparkLaunch-specific fields, the other consumer callback in a real Muse
session, and review remain pending. No connector was submitted to Meta.

## Native Muse Agent production re-verification — December 19, 2026

Owner-deployed production commit `198120d94cbadd287558b825e5b98cdd5b405cf5`
completed under release tag `prod-20261218-212130`. A controlled registration
with `logo_uri` returned HTTP 201 and echoed that metadata; both exact reviewed
consumer HTTPS callback URLs were accepted. Muse's actual automatic
registration returned HTTP 400 on two attempts, after the prior schema-level
422 failure was resolved.

A one-request diagnostic endpoint on the existing isolated synthetic review
host captured only the native registration's public metadata. Muse sent:

| Setting | Actual native DCR metadata |
| --- | --- |
| Client name | `Muse` |
| Redirect | `https://agent.meta.ai/api/hatch/oauth/callback` |
| Application type | `native` |
| Authentication | `none` |
| Grants | `authorization_code`, `refresh_token` |
| Response type | `code` |
| Scope | `landing.read projects.read` |
| URL metadata | `client_uri` and `logo_uri` using HTTPS on `agent.meta.ai` |

Replaying the observed shape returned `invalid_client_metadata` with the
description `application_type does not match the registered redirect URI type.`
The isolated diagnostic route was removed automatically, its original Caddy
configuration remained unchanged, and the host's health endpoint returned 200.

Local shared backend commit `8a8735b12740d9c4c9d94231755336d33c69be61`
accepts the declared `native` application type for exclusively HTTPS redirects
that are already in the exact reviewed allowlist. The existing PKCE, redirect,
resource, scope, and public-client restrictions still apply. The verified
native-metadata regression and full 610-test MCP/Muse/WAF matrix passed;
one live staging check was skipped. The owner deployed the follow-up on the
December 19 release, and the native automatic-registration rerun passed as
recorded below.

The separate production manual public-client verification completed the
actual Muse callback and retrieved exactly the five approved tools. The
synthetic reviewer returned the fresh 14-day data below. Each metric matched
the independently seeded fixture.

| Synthetic private page | Status | Views | Clicks | Submissions |
| --- | --- | ---: | ---: | ---: |
| Populated draft | Draft | 5 | 2 | 1 |
| Empty draft | Draft | 0 | 0 | 0 |

The temporary site permission and custom connector were removed, the
reviewer grant revoked, and both temporary pages deleted. Meta's Credentials
page and review remain pending. No submission occurred.

## Native Muse Agent automatic-registration acceptance — December 19, 2026

The owner completed the production deployment of commit
`e9979a4609f22489115a96f6eabf73423508a68e`, tagged
`prod-20261219-115217`, which includes both registration fixes. The actual
native Muse Agent minted a new private connector with the registration URL.
The production request log confirms `POST /api/mcp/oauth/register` returned
HTTP 201 at 20:11:47 UTC. Muse advanced directly to the first-party OAuth
consent page using a newly registered public client ID.

The disposable reviewer authenticated through SparkLaunch's first-party API,
consented to exactly `landing.read` and `projects.read` for
`https://sparklaun.ch/api/mcp/muse/`, and returned to Muse's actual
`https://agent.meta.ai/api/hatch/oauth/callback`. Production confirmed HTTP
200 on the native token exchange and the exact audience and scopes of the new
grant. Muse confirmed that automatic registration succeeded, initialized MCP
with protocol `2025-11-25`, discovered all five approved read-only tools, and
retrieved the two new private drafts in a single client process. The production
logs also show successful authenticated MCP POSTs and the initialized
notification's HTTP 202.

| Synthetic private page | Status | Views | Clicks | Submissions |
| --- | --- | ---: | ---: | ---: |
| Populated draft | Draft | 4 | 2 | 1 |
| Empty draft | Draft | 0 | 0 | 0 |

The native results match the independently seeded 14-day fixture exactly.
The temporary website permission was removed, the connector disconnected,
the server grant revoked, and both test drafts deleted. Previous connections
were preserved. The public client registration remains without an active
reviewer grant.

The controlled production lifecycle replay subsequently reused the actual
native-registered public client with a new synthetic authorization request.
Consent denial returned no code, refresh rotated successfully, the renewed
access token worked, the full MCP resource and omitted leads tool were
rejected, and grant-family revocation rejected both access tokens and the
refresh token. Previous connections and the empty fixture were verified after
cleanup. This replay exercised the server protocol without delivering a
second callback to the native application. The existing three-callback
protocol rehearsal and Muse Code CLI walkthrough also passed on this release.

Actual Muse Agent automatic registration and the native report now pass in
production. The remaining portal-specific credential check and Meta review
are pending. No connector was submitted.

## Final portal review draft — December 19, 2026

The signed-in Meta Connector Platform's new submission form was prepared for
**SparkLaunch** and advanced through Overview and Technical specs to Review.
The authorized square SparkLaunch logo was accepted and resized to 512×512.
The overview includes the company and maintenance contact, public website,
support, privacy and terms, three read-only sample prompts and the payment
classification **My connector does not accept payments**. SparkLaunch itself
offers free and paid plans. The Existing MCP submission uses the production
`https://sparklaun.ch/api/mcp/muse/` endpoint and
`https://sparklaun.ch/api/docs` documentation. The live Swagger UI and OpenAPI
document returned 200 and include the OAuth endpoints and registration schema.
The access requirements contain the exact two read scopes, OAuth discovery,
registration, token and authorization URLs, reviewed callback addresses,
five read tools, account/project requirements and plan-limited windows.

The Review page displays both prior steps as completed, the icon, entered
technical details, three final attestations, and **Submit for review**. The
three attestations were left unchecked and the submit action was untouched.
A separate live visit to the Connectors list showed **No connectors yet**.

The signed-in Documentation page exposes Connector Guidelines and Terms. There
is no Credentials link in the intake or connector list before submission. A
direct visit to the known sign-in check callback
`https://platform.muse.ai/oauth/credential-test/callback` again displayed the
instruction to start the check from the connector's Credentials page. Meta's
exact credential-entry fields and the launch of its portal-specific OAuth test
cannot be confirmed from this unsubmitted state.

The production native DCR, public PKCE S256, two-scope grant, token exchange,
five-tool report and cleanup are already verified. The review callback is
allowlisted and passed the controlled protocol walkthrough. When the actual
Credentials task becomes available, supply the endpoint and scopes and confirm
whether Meta requests a pre-registered public ID or permits DCR. The server
supports public client authentication `none`. The review requires a dedicated,
maintained password-authenticated synthetic account with populated and empty
test pages covering the declared reports plus sign-in and usage instructions.
The persistent reviewer fixture and secure handoff reference have now been
prepared as described below. No reviewer password or OAuth credential was
entered into the intake form.

The final live review later on December 19 confirmed the connector list still
showed no connectors. A fresh intake opened empty, so the browser-only draft
was reconstructed from the local backup and updated for the persistent synthetic
reviewer. Both Overview and Technical specs again showed Completed. The portal
accepted the icon and displayed the exact production resource, three reviewed
callbacks, public documentation URL, tool inputs and outputs, two read scopes,
and the populated and empty fixture reports. All three attestations remain
unchecked at that time.

The review requires usable synthetic accounts and current sample data.
The final review identified a shared
catalog description for `landing.get_project` that mentioned URLs. The local
backend now supplies the accurate Muse descriptor, and the runtime-generated
catalog and authenticated response test confirm the ID, name and publication
status fields. December 20 production verification confirmed the corrected
descriptor and the entire five-tool catalog exactly match the local snapshot.
All five authenticated live responses validated against the advertised JSON
schemas in both structured and text forms. The dedicated reviewer returned the
two persistent draft reports with the expected counts. Refresh, revocation and
preservation of the existing projects, drafts and connections passed. The
signed-in portal again displayed Review with both prior steps completed,
the correct work email, and all three attestations unchecked. The [credential test](#meta-oauth-credential-test) followed submission. Fresh public production checks
returned 200 for OAuth discovery, Swagger/OpenAPI, privacy, terms and deletion,
and 401 for unauthenticated dedicated MCP discovery.

## Persistent production reviewer fixture — December 19, 2026

The existing synthetic reviewer signed in successfully by password and retained
its original Growth-plan project. Two named private landing-page drafts were
created within that project. They remain available for reviewer sign-in and
read-only reporting.

| Draft | Status | 14-day views | Clicks | Submissions |
| --- | --- | ---: | ---: | ---: |
| Muse Review - Launch Waitlist | Draft | 5 | 2 | 1 |
| Muse Review - Empty Draft | Draft | 0 | 0 | 0 |

The populated draft uses synthetic aggregate analytics events. Both results
were verified with the production consumer MCP endpoint and repeated without
adding duplicate events or drafts. The public review client registered with
the three documented HTTPS callback URLs, public authentication `none`,
authorization code with PKCE S256, refresh, and exactly `landing.read` and
`projects.read`. A controlled replay with the portal credential-test callback
passed consent denial, approval, token exchange, five-tool discovery, project
access, the two reports, resource isolation, refresh rotation and revocation.
The review client and drafts remain available; the temporary verification
grant was revoked and existing account connections were preserved.

Keep reviewer credentials in the approved secure channel and maintain the
synthetic activity within the rolling 14-day reporting window throughout review.
This controlled replay preceded the application submission.

## Meta OAuth credential test

### Where the check starts

Start the OAuth sign-in check from the connector’s **Credentials** page. On
December 9, 2026, Meta’s **Sign-in check** page at
`https://platform.muse.ai/oauth/credential-test/callback` directed callers back to
that page to start the check. The callback receives the OAuth return after the
check has started. [Meta’s sign-in check callback](https://platform.muse.ai/oauth/credential-test/callback)

On December 20, 2026, Meta confirmed the SparkLaunch application. The
[Meta Connector Platform](https://platform.muse.ai/submission) unlocked
**Technical details → Configuration** after verifying the MCP host.
The portal initially selected **Muse registers its own client** (CIMD).
The provider returned `invalid_client` during this probe. **Use my own client**
with **Use PKCE** checked accepts a registered public client ID and credential
label with an empty client secret. This configuration reached **Test** after
both read scopes and two test accounts were saved.

Meta requires a separate sign-in and saved token for each account. The first
account supplies the tool catalog. Meta confirmed that the first sign-in
worked but rejected the token. It requires at least 3,600 seconds of access,
even with a refresh token. The deployed fix changes access-token issuance
and refresh for the Muse resource only. Meta then validated both accounts,
saved both tokens and confirmed credential submission. The portal listed
SparkLaunch MCP 1.11.0, protocol 2025-11-25, all five expected read-only,
idempotent tools, zero resources and zero prompts.

### What a hosted run needs

- An HTTPS test deployment that Meta can reach, with the Muse MCP route and
  OAuth enabled. Use the exact advertised MCP resource, including the trailing
  slash. The two reserved `.test` origins belong to the local rehearsal.
- The MCP endpoint, OAuth setup, requested scopes (`projects.read` and
  `landing.read` for the SparkLaunch candidate), and any required OAuth client
  credentials for the test environment. Use Meta’s secure credential entry.
  [Meta Connector Guidelines, section 5.4](https://platform.muse.ai/docs)
- Two distinct synthetic SparkLaunch accounts. Supply a label, username and
  password for each in the secure form. Notes are optional. Both must sign in without
  SMS or email codes, magic links, interactive MFA, or developer intervention.
  Keep both usable throughout review. [Hosted fixture handoff](#hosted-fixture-handoff) ·
  [Meta Connector Guidelines, section 5.5](https://platform.muse.ai/docs)

For an email-based reviewer, first use **Log In → Continue with Email** on
SparkLaunch in the same browser. The direct consent login opens Google.
Start **Sign in to test**, approve only the two read scopes and check the
signed-in identity before choosing **Confirm account and save token**.
Sign out of SparkLaunch and repeat with the second account. Verify that Meta
shows both accounts validated before proceeding to the MCP listing.

### Client settings and callbacks

**Confirmed for SparkLaunch's private Muse Agent connector.** The native
automatic DCR flow registers a new public client with `application_type=native`,
`client_uri`, `logo_uri`, authorization-code and refresh grants,
`token_endpoint_auth_method=none`, and the two read scopes. The actual
PKCE `S256` callback used `https://agent.meta.ai/api/hatch/oauth/callback`.
The portal's manual public client reached the consent screen and completed
sign-in with the registered credential-test callback. Both tokens passed validation.

Metric and DataDoe document a public client ID issued by the connector’s OAuth
provider, authorization code with PKCE `S256`, `token_endpoint_auth_method=none`,
and no client secret. Both use the MCP endpoint as the OAuth `resource`. They
document the following exact callback URLs for their integrations.
[Metric’s Muse documentation](https://www.joinmetric.com/muse) ·
[DataDoe’s Muse setup guide](https://www.datadoe.com/hub/docs/datadoe-mcp/muse)

| Documented use | Callback URL | Source |
| --- | --- | --- |
| Muse consumer sign-in | `https://muse.ai/api/hatch/oauth/callback` | Metric and DataDoe |
| Additional consumer sign-in callback | `https://agent.meta.ai/api/hatch/oauth/callback` | DataDoe |
| Meta developer portal credential test | `https://platform.muse.ai/oauth/credential-test/callback` | Meta’s sign-in check page, Metric and DataDoe |

The local walkthrough exercised the reserved `.test` callback. Production now
accepts all three exact documented HTTPS redirects when the dedicated Muse
flag is enabled. The native private connector completed an actual Meta-started
sign-in through the `agent.meta.ai` callback. The portal completed both
credential tests and listed all three callback URLs above. A live sign-in
through the separate `muse.ai` consumer callback remains unconfirmed.

## Synthetic accounts and prompts

The fixture creates Muse review accounts as standard SparkLaunch users. The
reviewer owns two Free-plan projects, **Cedar Studio** and **Cedar Lab**. Each has
a page called **Waitlist**. Cedar Studio also has **Empty draft**. The observer
owns no projects and has no membership in the reviewer's projects. The fixture
makes both accounts email-verified before sign-in, generates random fixture
passwords in memory, and exercises the normal password endpoint. The accounts and
their passwords exist only inside the local rehearsal. The separate hosted
reviewer and observer accounts use synthetic data. Provide hosted reviewer
credentials through Meta's approved secure channel and maintain access
throughout review.

1. Sign in with the reviewer account at SparkLaunch. Deny the first consent
   request and confirm the client stays disconnected. Connect again, approve
   the two displayed read scopes, and confirm the connection.
2. Ask “How did Cedar Studio’s Waitlist page do over the last 14 days?” Expect
   **Published**, **1 view**, **1 click**, and **1 submission**. The workflow
   uses all five tools, from listing projects to reading aggregate analytics.
3. Ask for **Empty draft** over the same window. Expect **Draft** and zero
   views, clicks, and submissions. Ask for 90 days on **Waitlist**. The Free
   plan returns the latest 30 days and the same counts.
4. Ask “How did my Waitlist page do?” A native Muse reviewer should see the
   agent clarify the project before reporting. The local replay verifies that
   both candidates exist and verifies the selected Cedar Studio page by ID.
5. Switch to the observer account. Its project list is empty. A read against
   Cedar Studio is denied. An omitted tool such as `landing.get_leads` is
   unavailable even with both valid read scopes.
6. Refresh the reviewer's grant and confirm discovery works on the renewed
   access token. Disconnect SparkLaunch from connected apps. The next MCP
   call receives HTTP 401 and the refresh request returns `invalid_grant`.

The backend replay exercises these HTTP outcomes. Muse's conversation,
clarification and in-product prompts require the hosted reviewer run.

## Hosted fixture handoff

When hosting is authorized, provision a dedicated standard SparkLaunch account
with password sign-in. Complete the initial account verification before Meta
gets access. Seed only synthetic projects, pages and analytics under that
account. Keep the observer independent of those projects. Confirm both accounts
can sign in without a verification challenge during the walkthrough.

Keep the reviewer password and any provider credentials in the approved secret
store. Use the portal's secure channel when Meta needs them. If the fixture is
retained for ongoing checks, refresh the synthetic report events so the advertised
14-day sample stays populated. The empty draft should stay empty. Confirm login,
catalog and expected counts before reviewer handoff and after credential rotation.

## Re-run the local rehearsal

From the SparkLaunch backend worktree root in PowerShell, set a disposable
SQLite database path before starting the test process. The walkthrough creates
and uses its own in-memory application test data. The XML output is a local
test log. The review packet uses the sanitized JSON extracted from its evidence
property.

```powershell
$museFixturePath = (Join-Path $env:TEMP ('sparklaunch-muse-' + [guid]::NewGuid().ToString('N') + '.sqlite3')).Replace('\','/')
$env:DATABASE_URL = 'sqlite:///' + $museFixturePath
$env:DATABASE_READ_URL = $env:DATABASE_URL
$museReportPath = Join-Path $env:TEMP 'sparklaunch-muse-walkthrough.xml'
node scripts/run-backend-pytest.cjs ../tests/test_mcp_muse_surface.py -k muse_reviewer_walkthrough -q --tb=short -o junit_family=xunit1 --junitxml=$museReportPath
```
