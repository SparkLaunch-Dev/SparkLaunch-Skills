---
name: sparklaunch-color-palettes
description: >
  Use when a connected SparkLaunch user needs to generate or inspect project
  color palettes with branding.generate_palette, branding.list_palettes, or
  branding.get_palette. Do not use for generic color advice without a tool call.
---

# SparkLaunch Color Palettes

Generate and inspect private brand palettes through the connected SparkLaunch app.

## Rules

<!-- sparklaunch:connection:start -->
1. Use the OAuth connection managed by Muse Code. Keep tokens, API keys, client secrets, authorization codes, and transport headers out of the conversation and package files.
2. If the required SparkLaunch tools are absent, stop before claiming execution. Ask the user to check the SparkLaunch entry in their Muse Code user settings. On supported builds, `muse mcp add sparklaunch --url https://sparklaun.ch/api/mcp/ --user` adds a missing entry. Enable the existing entry when present. Sign in using `muse mcp login sparklaunch --scope projects.read`, start a fresh session, and verify the connection with `/mcp`. Offer non-tool planning when requested.
3. If a workflow needs additional permissions, explain the exact permissions needed and ask the user to reconnect with `muse mcp login sparklaunch`, specifying each previously approved and newly needed scope. Continue after the host reports success and the required tools and permissions are available.
4. If authorization expires or access is revoked, pause protected actions until the user reconnects. Check the target's current state before retrying a write with an uncertain outcome.
<!-- sparklaunch:connection:end -->
5. Use `projects.list` when needed, then pass the selected `project_id` to every palette tool. Use `projects.get` to confirm `effective_permissions` includes `branding.write` before generation; if required access is missing from the connection_permissions list, reconnect through the host and approve it. Explain an explicit plan or role denial using its stated remedy; do not infer that denial from effective permissions alone.
6. `branding.generate_palette` is a write and requires a stable `idempotency_key`. Do not retry with a new key after an uncertain result.
7. Use `branding.list_palettes` or `branding.get_palette` to verify saved results.
8. Retain project and palette identifiers only as internal tool-call state. Never repeat them to the user or include identifier/version labels or columns; refer to palettes by name and colors.

## Workflow

1. Confirm the business, audience, desired feeling, and any color constraints.
2. Call `branding.generate_palette` with a concrete prompt and explicit project id.
3. Present the generated options, including primary, secondary, accent, neutral-light, and neutral-dark colors.
4. Use the saved palette id in downstream planning; do not claim favorite status because the current connected tool set does not change favorites.

## Output

Report the palette name, description, creation time, and each color's hex value and feeling. State whether the result was newly generated or retrieved.
