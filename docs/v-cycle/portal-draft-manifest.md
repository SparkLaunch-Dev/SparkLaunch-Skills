# SparkLaunch draft manifest validation

On December 7, 2026, the Developer Portal rejected the 0.11.5 upload because
`.codex-plugin/plugin.json` contained `interface.screenshots`. The stored
draft was 0.11.0 before this retry.

| Requirement | Parent | Change | Verification |
| --- | --- | --- | --- |
| PRD-DRAFT-001 | Owner request | The corrected ZIP shall be uploaded to the existing SparkLaunch draft. | T-ACCEPT-DRAFT: confirm the stored draft version and publication status in the portal, or record the portal's blocking error. |
| PROD-DRAFT-001 | PRD-DRAFT-001 | The portal draft shall use the Business & Operations category and the restricted ChatGPT MCP endpoint. | T-CONTRACT-DRAFT: inspect the final ZIP, then read back the category, saved MCP URL and Review information after upload. |
| ARCH-DRAFT-001 | PROD-DRAFT-001 | The portal ZIP builder shall apply the manifest change at the public packaging boundary. | T-PORTAL-PARITY: compare the portal ZIP with the native manifest and verify native source bytes. |
| SYS-DRAFT-001 | ARCH-DRAFT-001 | The portal ZIP shall omit `interface.screenshots`. | T-PORTAL-LAYOUT: freshly built ZIP passes and the rejected manifest field produces a layout error. |
| SYS-DRAFT-002 | ARCH-DRAFT-001 | The portal ZIP shall reuse the app's configured OAuth without an archive override. | T-PORTAL-AUTH: the ACCT-CONTRACT-002 test checks that the packaged server block contains only `type` and `url`. Confirm the bound connection in the portal. |
| IMPL-DRAFT-001 | SYS-DRAFT-001 | The candidate records shall identify the corrected ZIP and source fingerprint. | T-PORTAL-IDENTITY: run both pending-mode validators and save the checked SHA-256. |

The version remains 0.11.5 because the portal rejected that version before it
was saved. The same plugin ID, OAuth resource, and suite of 12 skills and eight
review cases carry forward. The owner asked to leave the draft unsubmitted.

The product, package validation, packaging architecture, identity preservation,
compatibility and acceptance catalog groups apply. Runtime performance,
scalability, accessibility and localization are N/A for a manifest-only
projection. The portal can reject endpoint changes independently of ZIP
format. Before this attempt, the stored draft used the full MCP endpoint and
its Review information panel failed to load. Both require live readback.

The first retry exposed an additional validation error for `oauth_resource`.
SparkLaunch advertises OAuth Dynamic Client Registration in its live metadata.
The ZIP using OpenAI's current OAuth structure passed that validation, but the
portal rejected the endpoint change. A ZIP with the original endpoint then
reached a separate check that rejected overriding existing OAuth. The portal
requires the original URL and reuses the current connection when the ZIP omits
authentication settings.

## Verification on December 7, 2026

| Check | Result |
| --- | --- |
| T-PORTAL-LAYOUT, T-PORTAL-PARITY and T-PORTAL-IDENTITY | PASS. All 299 tests across the submission package, metadata and public-release suites passed. The rebuilt ZIP passes the package and pending-mode evidence validators. The native manifest retains its original bytes. The package validator rejects a portal manifest that includes `interface.screenshots`. |
| T-ACCEPT-DRAFT | PASS. The portal saved metadata draft 0.11.5 under the existing SparkLaunch plugin. Review status was Not submitted and publication was Not published. |
| T-PORTAL-AUTH | PASS for reuse. The portal still lists the original MCP connection as Authorized and Domain verified. Authenticated discovery on the restricted route is unverified. |
| T-CONTRACT-DRAFT | PARTIAL. Business & Operations saved and the previous category warning cleared. Review information loaded with five positive and three negative ZIP-managed cases. Supporting content requires a demo recording URL. The portal was still checking skills. The restricted endpoint ZIP passed the package checks, but the portal rejected its upload because the URL must match the existing app. |

The connection regression suite (`python -m pytest -q tests/test_openai_connection.py`)
passed all eight tests on Windows after aligning the ZIP assertion with
SYS-DRAFT-002.

The uploaded metadata draft differs from the restricted candidate only in the
server URL. It uses the existing connection while preserving the candidate
archive for after endpoint migration. Its SHA-256 is
`9E8FBF9878EBA42D3846651F318483A0EBC47F6BAE1204AF024CDA2054672DD9`.
The restricted candidate SHA-256 is
`11BC7D2E87CD2D45E69524868D1901017FC2C8E8D61FC1E4B110D82DB136EF29`.
