---
name: sparklaunch-idea-validation
description: >
  Use when a connected SparkLaunch user needs to create, analyze, list, or
  inspect idea-validation projects with validation.create_project,
  validation.start_analysis, validation.list_projects, or validation.get_project.
---

# SparkLaunch Idea Validation

Create and review private market, competitor, and TAM/SAM/SOM analysis.

## Rules

<!-- sparklaunch:connection:start -->
1. Use the OAuth connection managed by Muse Code. Keep tokens, API keys, client secrets, authorization codes, and transport headers out of the conversation and package files.
2. If the required SparkLaunch tools are absent, stop before claiming execution. Ask the user to check the SparkLaunch entry in their Muse Code user settings. On supported builds, `muse mcp add sparklaunch --url https://sparklaun.ch/api/mcp/ --user` adds a missing entry. Enable the existing entry when present. Sign in using `muse mcp login sparklaunch --scope projects.read`, start a fresh session, and verify the connection with `/mcp`. Offer non-tool planning when requested.
3. If a workflow needs additional permissions, explain the exact permissions needed and ask the user to reconnect with `muse mcp login sparklaunch`, specifying each previously approved and newly needed scope. Continue after the host reports success and the required tools and permissions are available.
4. If authorization expires or access is revoked, pause protected actions until the user reconnects. Check the target's current state before retrying a write with an uncertain outcome.
<!-- sparklaunch:connection:end -->
5. Resolve the target with `projects.list`, then pass `project_id` to every validation tool. Use `projects.get` to confirm `effective_permissions` includes `validation.write` before an additional validation write; if required access is missing from the connection_permissions list, reconnect through the host and approve it. Explain an explicit plan or role denial using its stated remedy; do not infer that denial from effective permissions alone.
6. A newly created SparkLaunch business project automatically queues one included Idea Validation workspace and analysis. Do not create or start a duplicate initial run.
7. `validation.create_project` creates an explicitly requested additional or narrowed validation workspace. `validation.start_analysis` starts research only when the user explicitly requests analysis. A workspace-creation request alone does not authorize research; honor a request to create only and stop after saved-state readback. Both tools are writes and require a distinct stable `idempotency_key` for each exact mutation.
8. Keep the parent SparkLaunch `project_id` and the returned validation workspace `validation_project_id` as separate identifiers. Every `validation.get_project` call requires both.
9. `validation.start_analysis` accepts work into a background queue and returns before research finishes. Poll the returned `validation_project_id`; do not treat the accepted response as completed research.
10. Do not retry an uncertain write with a new key. Re-read with `validation.get_project` instead. A retryable error correlation id is for support and does not prove whether a write persisted.
11. Retain project/workspace identifiers and versions only as internal tool-call state. Never repeat them to the user or include identifier/version labels or columns; refer to the business and validation workspace by their human-readable names.

## Workflow

1. Gather business name, description, target market, business model, and value proposition.
2. If the business project was just created, poll `validation.list_projects(project_id=...)` about once per minute for up to 20 minutes until its automatic validation workspace appears. Retain the returned item `id` as `validation_project_id`, then poll `validation.get_project(project_id=..., validation_project_id=...)` until it is terminal. Research normally takes 10-15 minutes.
3. If the user explicitly requested an additional or narrowed validation workspace, call `validation.create_project` and retain `validation_project.id`. For a creation-only request, verify the workspace with `validation.get_project` and stop without starting research. Only if analysis was also explicitly requested, call `validation.start_analysis` with that `validation_project_id` and `sections="all"` unless the user chose a narrower section.
4. After `validation.start_analysis` returns `analyzing`, poll `validation.get_project` at the returned cadence until status is `completed`, `partial`, or `failed`. A transport timeout does not prove failure; read back before reusing the original key and never retry with a new key.
5. Wait for completed results before calling the idea validated, then translate results into the narrowest credible wedge, promising signals, and remaining proof gaps.

The supported sections are `all`, `market`, `competitor`, and `tam_sam_som`.

## Output

Report the business name, validation status, sections generated, market and competitor findings, TAM/SAM/SOM method and figures, cited sources returned by the tool, citation retrieval timestamps, any freshness warning, recommended wedge, and unresolved evidence gaps. Never invent citations or claim completion from a queued, analyzing, or partial state.
