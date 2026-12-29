# SparkLaunch Muse connector data-processing draft

This record covers the five-tool reporting connector only. For the expanded
scope, review the [public draft and data-processing changes](muse-public.md#before-saving-or-submitting).

Prepared from the local consumer profile and the published SparkLaunch Privacy
Policy and Data Deletion Policy. Use the approved hosted environment's measured
controls and Meta's signed-in questionnaire when reviewing these answers.

| Topic | Draft answer |
| --- | --- |
| Purpose and data received | SparkLaunch receives the connected client's OAuth and consent metadata and the requested tool name, project or page identifiers and analytics window. Those inputs find the intended project and calculate the requested landing-page report. |
| Data returned to Muse | Accessible project identifiers and names, applicable project role and access permissions, landing-page identifiers, names and publication status, aggregate views, clicks and submissions, and the effective analytics window. Errors use bounded messages. |
| Data kept out of the report | Contact and lead records, individual visitor events and identifiers, private preview links, credentials, and unrelated workspace fields are outside the response schemas. The connector's five business tools are reads with zero sensitive writes. |
| Access and protection | SparkLaunch authenticates the user's consent, binds the grant to the Muse resource, enforces the two read scopes and rechecks the project and page for each call. The hosted integration requires HTTPS. Authorization codes and refresh tokens are stored as one-way hashes. |
| Recipients | SparkLaunch and its contracted infrastructure providers process requests under the applicable policy. An authorized response is returned to the connected Muse client. The SparkLaunch read path computes the report using its own database. Confirm the provider's handling of copies in Meta's published and portal-specific disclosures. |
| Retention and removal | The connector reads the existing workspace records, which remain subject to SparkLaunch's normal retention and deletion rules. The report adds no workspace records. Verify revocation in SparkLaunch AI Agent Connections after disconnecting in Muse. Hashed security records and minimal operational logs may persist as described in the policy. Use SparkLaunch's deletion process for eligible source records and Meta's controls for copies in Muse. Confirm any hosted environment-specific retention schedule before entering a fixed period in the questionnaire. |
| Limits and eligibility | A SparkLaunch account, current project access and both read scopes are required for the entire workflow. Analytics requests span 1–90 days subject to plan caps. The tested Free-plan limit is 30 days. Connector countries, Meta account restrictions and hosted request quotas await confirmation. |

SparkLaunch support and privacy requests go to `support@sparklaun.ch`.
[Privacy Policy](https://sparklaun.ch/privacy-policy) ·
[Data Deletion Policy](https://sparklaun.ch/data-deletion-policy) ·
[Terms and Conditions](https://sparklaun.ch/terms-and-conditions)
