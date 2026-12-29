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
1. Use Claude’s SparkLaunch MCP tools, including tools available through tool search. Never ask the user for credentials, codes, tokens, secrets or authorization headers.
2. If tools are absent after discovery, stop before claiming any work. In a Claude Code session, check the enabled plugin or existing server in `/mcp` and reload plugins. In Claude chat, Desktop or Cowork, open SparkLaunch under Plugins and check Connectors, or enable the existing custom connector. Start a fresh chat or task. Give only the steps for the current host.
3. For an OAuth challenge, use Claude’s Connect flow or `/mcp` in Claude Code. Review the SparkLaunch consent screen. For a connection check use only `projects.list` with `projects.read`, report names or an empty list and stop. Never create a project to test access.
4. If access expires or is revoked, stop before any write and reconnect through the same host. After sign-in, read back any uncertain result before retrying with the original idempotency key. Keep other grants intact.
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
