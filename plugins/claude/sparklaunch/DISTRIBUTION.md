# Install SparkLaunch in Claude

Use the plugin for all twelve skills and a remote connection. If you already
have the skills or only want access to SparkLaunch tools, you can connect the
same server directly. Reuse an existing SparkLaunch connection when available.

For either setup, [disconnect in Claude.ai](#disconnect-in-claudeai) by asking
Claude for a review link before you remove the connection.

## Claude chat, Desktop and Cowork

1. In [Plugins](https://claude.ai/plugins), choose **Add → Upload plugin**.
   Select the `sparklaunch-claude-<version>.zip` file. A repository download
   includes multiple packages and cannot serve as the plugin ZIP.
2. Open SparkLaunch. Under **Connectors**, add or connect SparkLaunch.
   On managed accounts an owner may need to enable the connector first.
3. Start a new conversation or Cowork task and try the
   [read-only project check](README.md#try-a-read-only-request).

After the reviewed revision is available on GitHub, **Add marketplace** also
accepts `SparkLaunch-Dev/SparkLaunch-Skills`. Choose SparkLaunch from that
marketplace. Use one installation method per account to avoid duplicates.

## Connect without the plugin

Existing connections on `/api/mcp/` can stay in place. To switch to the
dedicated Claude URL, sign in again through Claude. Check the project list
before retiring an older connection. Keep any manually installed skills.

In Claude’s **Connectors** settings, add a custom connector named
**SparkLaunch**. Use this exact remote MCP URL, including the final slash.

```text
https://sparklaun.ch/api/mcp/claude/
```

Choose **OAuth** and **Claude’s OAuth client (CIMD)** if prompted. Leave
manual client credentials empty. Select **Connect**, review the SparkLaunch
consent screen and start with `projects.read`. Ask Claude to list project
names and stop. Adding a connector alone leaves installed skills unchanged.

## Business cards and incorporation drafts

The plugin and standalone connector cannot transfer chat attachments directly.
To import a card, ask Claude to start a business card import for your project.
Open the private SparkLaunch link, sign in, select the image and choose
**Upload and import**. A pending link leaves your contacts unchanged.
Ask Claude to check the import status after you finish.

For incorporation, provide the non-address draft fields as structured data.
Review the complete replacement before approving it. Enter addresses only in
the SparkLaunch Action Center. Do not paste file links or encoded files into chat.

## Disconnect in Claude.ai

Use these steps for the **SparkLaunch plugin** or a **custom connector**.
Claude.ai’s Disconnect button alone can leave access active in SparkLaunch.

1. While connected, send this message in Claude.ai.

   > Disconnect SparkLaunch

2. If Claude asks to use **Review SparkLaunch disconnect**, choose **Allow once**.
   This only requests a link. You can also choose **+ → Plugins → Disconnect
   sparklaunch** and send the attached prompt.
3. Open **Review and disconnect SparkLaunch**. Sign in to SparkLaunch if needed.
   Check the account and the time the connection was created. If the plugin
   and connector share this connection, both will lose access.
4. Confirm **Disconnect** in SparkLaunch to end access immediately. Opening the
   link or choosing **Cancel** leaves access unchanged.
5. In [Claude.ai Plugins](https://claude.ai/plugins/yours), open SparkLaunch
   and choose **Disconnect** from its menu to finish cleanup. You can leave
   the plugin and any manually installed skills in place.

**Already disconnected, missing the link, or seeing an expired link?** Open
[SparkLaunch Profile → AI Agent Connections](https://sparklaun.ch/profile#ai-agent-connections).
Find the matching **Claude.ai** entry by its connection time and confirm
**Disconnect** there. If it is already gone, leave other connections alone.

## Claude Code

From the repository root, try the generated package for one session.

```sh
claude --plugin-dir ./plugins/claude/sparklaunch
```

For an extracted release ZIP, pass the directory containing `.claude-plugin/`
instead. For a released Git revision, run these commands inside Claude Code.

```text
/plugin marketplace add SparkLaunch-Dev/SparkLaunch-Skills
/plugin install sparklaunch@sparklaunch-skills
```

Reload plugins or start a fresh session. Use `/mcp` to check the SparkLaunch
server and sign in. Try `/sparklaunch:sparklaunch-projects List my projects by
name and stop.` Review the installed version when updating a cached plugin.

For a manual Claude Code skill installation, copy the **entire** selected
directory from `skills/` into `~/.claude/skills/`. Keep assets, references
and recipes together. Keep your existing server. If you have no SparkLaunch
server and want a direct Claude connection, run this command.

```sh
claude mcp add --transport http sparklaunch https://sparklaun.ch/api/mcp/claude/
```

## If sign-in fails

- If tools are missing, check that the plugin or connector is enabled for this
  conversation. Installation alone grants no project access.
- If the browser reports an invalid or expired request, start a new connection
  in Claude. Never edit or reuse the sign-in URL. If the server rejects the
  client metadata, check the deployed OAuth version with SparkLaunch support.
- If a project is missing, check the signed-in account. For missing permissions,
  review [AI Agent Connections](https://sparklaun.ch/profile#ai-agent-connections).
  Keep unrelated grants intact. A role or plan restriction can still apply.

## Package maintainers

Build from the repository root and validate both entry points.

```sh
python scripts/build_release_bundles.py
claude plugin validate plugins/claude/sparklaunch --strict
claude plugin validate .claude-plugin/marketplace.json --strict
```

The archive is in `dist/release/`. The plugin is Apache-2.0. The hosted
service and backend remain proprietary. This package does not claim public
listing, approval or publication by Anthropic.

[Claude plugin installation](https://claude.com/docs/plugins/overview) ·
[Remote connectors](https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp) ·
[OAuth requirements](https://claude.com/docs/connectors/building/authentication)
