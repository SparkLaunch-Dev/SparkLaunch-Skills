# SparkLaunch for Muse Code

Install the native plugin to get all twelve SparkLaunch founder skills and their
workflow recipes. The consumer Muse connector has its own
[review guide](https://github.com/SparkLaunch-Dev/SparkLaunch-Skills/blob/main/submission/muse-connector.md) in the source repository.

## Install the plugin

Use a [Muse Code build with plugin support](https://meta-models.github.io/muse-code-sdk/1.4/guides/plugins/).
From the SparkLaunch-Skills checkout, run:

```text
muse plugins validate ./plugins/muse/sparklaunch
muse plugins install ./plugins/muse/sparklaunch
muse plugins list
muse skills list
```

For a release ZIP, extract it to a directory and use that directory's path
instead. Start a fresh Muse Code session to use the installed skills. If your
build has only standalone skills, install the complete skill directories with
`muse skills install <skill-directory> --scope user`. Install all twelve for
workflows that use more than one skill.

## Connect SparkLaunch

The plugin installs instructions and recipes. Configure the MCP connection in
your user settings so Muse Code can handle browser sign-in. See the
[Muse Code OAuth guide](https://meta-models.github.io/muse-code-sdk/1.4/guides/extend/mcp-servers/#sign-in-to-a-remote-server-with-oauth).

On Muse Code 1.5 or later, check your configured servers with
`muse mcp list --user`. If SparkLaunch is absent, add it and start OAuth:

```text
muse mcp add sparklaunch --url https://sparklaun.ch/api/mcp/ --user
muse mcp login sparklaunch --scope projects.read
```

If `sparklaunch` already exists, inspect it with `muse mcp get sparklaunch`.
Enable the entry in your settings and verify its URL before signing in.

For Muse Code builds without `mcp add`, use the settings example:

1. Merge the `sparklaunch` entry from `settings.example.json` into `mcpServers`
   in `~/.config/muse/settings.json`, or `$XDG_CONFIG_HOME/muse/settings.json`.
   Keep the existing settings and set `schema_version` to `1` if absent.
2. Change the entry's `enabled` flag to `true` when you want to connect.
3. Run `muse mcp login sparklaunch --scope projects.read`. Complete SparkLaunch
   sign-in and review the requested access in your browser.
After signing in, start a fresh session and check `/mcp`. Ask for your accessible
SparkLaunch projects to verify the read path. An empty project list is a valid
result.

Request additional scopes as a workflow needs them. Include scopes you intend
to retain when you reconnect. Use `muse mcp logout sparklaunch` to clear the
local grant and request server revocation. Review grants in SparkLaunch if remote
revocation fails. Keep credentials out of the settings entry and conversation.

SparkLaunch account access, project roles, and plan entitlements apply.
The December 18, 2026 Muse Code 1.5.0 production walkthrough verified OAuth
sign-in, reads with a synthetic account and logout. The full native workflow
checks remain pending for this package.
