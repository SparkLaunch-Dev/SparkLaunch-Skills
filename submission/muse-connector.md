# SparkLaunch for the Muse consumer app

For the proposed 121-tool update, use the [public Muse Agent review draft](muse-public.md).
This page archives the original five-tool submission. Its counts and permissions are historical.

**Application submitted December 20, 2026.** SparkLaunch's consumer connector lets founders check
landing-page status and private aggregate analytics in Muse. It uses the shared
SparkLaunch MCP runtime. [Meta Connector Guidelines](https://platform.muse.ai/docs)

## Connector overview

SparkLaunch helps founders see whether a launch is getting attention. Ask Muse
to find a landing page in an accessible SparkLaunch project, check its
publication status and summarize views, clicks and submissions for a chosen
period. This combines current private analytics with the page's status in one
answer, including when the page has no activity.

A founder could ask, “How did the waitlist page in my SparkLaunch project do
over the last 14 days? Give me the page status, views, clicks and submissions.”

The workflow requires a SparkLaunch account, access to the selected project and
the two read scopes. The local rehearsal uses Free-plan synthetic projects. The
hosted region list, account restrictions and request quotas remain open.

## Tool documentation

Run `python scripts/build_muse_connector.py --pilot` from the repo root for a JSON catalog
with the endpoint's input and output schemas, permissions and classification.
Its exported contract is in [muse-tools.snapshot.json](../contracts/muse-tools.snapshot.json).
The candidate exposes `/api/mcp/muse/` when explicitly enabled. Its OAuth
resource and tool list are scoped to the consumer pilot. The submitted application
uses the verified production endpoint `https://sparklaun.ch/api/mcp/muse/`.
The isolated synthetic review deployment exposes
`https://muse-review.sparklaun.ch/api/mcp/muse/`.

| Tool | Access | Purpose |
| --- | --- | --- |
| `projects.list` | Read · `projects.read` | Find projects the signed-in founder can access. |
| `projects.get` | Read · `projects.read` | Verify the selected project's role and effective permissions. |
| `landing.list_projects` | Read · `landing.read` | Find landing pages in that project. |
| `landing.get_project` | Read · `landing.read` | Verify the page status. |
| `landing.get_analytics` | Read · `landing.read` | Read aggregate views, clicks and submissions. The service bounds requests to 1–90 days, with shorter windows on some plans. |

When names are ambiguous, confirm the project and page before reading metrics.
Use the same project ID for every dependent call. Report the actual window and
counts. A zero count means no activity in the window. A missing page and denied
access produce handled errors. Expired or revoked grants receive an HTTP 401
challenge. The connector has five reads, zero writes and zero sensitive writes.
The landing-page list defaults to 20 results and caps the requested limit at
100. Analytics requests are capped by the plan and the 90-day tool limit.

## Review materials

- Configuration, test accounts and results of the
  [Meta OAuth credential test](muse-oauth-review.md#meta-oauth-credential-test).
- Local and hosted OAuth walkthroughs, synthetic test accounts, and reviewer prompts.
  [OAuth and walkthrough](muse-oauth-review.md)
- Data access, recipients, retention and deletion. [Data-processing draft](muse-review-data-processing.md)
- Public product details and candidate branding. [SparkLaunch](https://sparklaun.ch) ·
  [SparkLaunch mark](../adapters/openai/assets/sparklaunch.png) ·
  [Support and security](mailto:support@sparklaun.ch)

The December 10 and December 17, 2026 hosted walkthroughs passed password sign-in,
consent, PKCE, all five read tools, account isolation, refresh, and revocation.
Cedar Studio's published Waitlist returned one view, one click and one submission
over 14 days. Its empty draft returned zero activity. The hosted catalog matched
the local runtime contract.

The December 19 production native Muse Agent automatic registration returned
HTTP 201 and its actual callback token exchange returned HTTP 200. Muse
discovered all five tools and matched the fresh synthetic 14-day report of
four views, two clicks and one submission; the empty draft returned zero.
The separate controlled OAuth lifecycle replay verified refresh and revocation.

On December 19 the signed-in Meta intake form reached the final **Review** step
with the authorized icon, production endpoint, public API documentation and
the three exact reviewed callback addresses. Its public documentation URL is
`https://sparklaun.ch/api/docs`; the public OpenAPI document returned HTTP 200
and contains the MCP OAuth registration, discovery, authorization, token and
revocation endpoints. The local consumer-specific tool contract and walkthrough
were ready for reviewer handoff. The existing synthetic production reviewer
now has two persistent private drafts with verified populated and empty reports.
A dedicated public OAuth client passed the controlled credential-test callback
replay, and the secure local handoff reference is ready for the Credentials
page. Keep the reviewer active and its rolling synthetic data current during
review and for the connector's continued availability. The final live portal
check reconstructed the browser-only draft from its local backup and verified
both completed intake steps, the accepted icon and three unchecked attestations.
It added the five tools' actual input/output fields, read classifications, OAuth
setup rate limit and persistent reviewer walkthrough to Access requirements.
The public endpoint, OAuth discovery, API docs, privacy, terms and deletion
policy passed fresh checks. The local shared backend now supplies a Muse-specific
`landing.get_project` descriptor for the projected ID, name and publication
status. On December 20, the owner-deployed production endpoint returned the
corrected description and an exact match to the regenerated five-tool catalog.
All five live structured and text responses validated against their advertised
schemas. Both persistent draft reports matched the synthetic fixture, and the
temporary verification grant was revoked.

Meta confirmed receipt of the application and verified the production MCP host.
The [OAuth credential test](muse-oauth-review.md#meta-oauth-credential-test)
requires two separate test logins and access tokens valid for at least one hour.
Both accounts passed after the token lifetime update. Meta accepted the
credentials, listed the five read-only tools and marked Technical details
submitted. Business verification and the data processing questionnaire
remain open. Approval is pending.
