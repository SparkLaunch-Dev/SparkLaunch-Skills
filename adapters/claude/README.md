# SparkLaunch for Claude

Use your SparkLaunch projects in Claude to research a market, build a brand,
plan a launch, or review leads. Twelve skills guide the work, from choosing a
project to preparing an investor room. The plugin includes one remote
SparkLaunch connector. Your account permissions, project role and plan determine
which actions are available.

## Connect your account

In Claude chat, Desktop or Cowork, open the SparkLaunch plugin and find
**Connectors**. Add or connect SparkLaunch and follow the browser prompts.
If your organization manages connectors, an owner may need to enable it first.
In Claude Code, open `/mcp` and select SparkLaunch to sign in.
Both the plugin and the standalone Claude connector use
`https://sparklaun.ch/api/mcp/claude/`.

Review the permissions on SparkLaunch. Start with project read access.
Never paste a password, authorization code or token into a chat.

## Try a read-only request

> List my SparkLaunch projects by name and wait for me to choose one.
> Don’t create or change anything.

An empty list is a valid response. If the list looks wrong, check the account
and [review your connections](https://sparklaun.ch/profile#ai-agent-connections).

Once you choose a project, try “Summarize my latest validation results and
identify the assumptions I still need to test.” To review marketing results,
ask “Which landing pages attracted the most leads last month?” Claude may
request additional read permissions for these tasks.

Some actions can change project data, invite collaborators or publish a page.
Check the project name and review any proposed changes before approving them.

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

For the plugin or standalone connector, ask **“Disconnect SparkLaunch”**
while still connected. If Claude asks to use **Review SparkLaunch disconnect**,
choose **Allow once**. Open **Review and disconnect SparkLaunch**, check the
account and connection time, then confirm **Disconnect** in SparkLaunch.
Choose **Cancel** to keep access. Finally, disconnect SparkLaunch in Claude.ai.

The plugin and connector can share a connection. Confirming ends access for
both if they share it. Your installed skills stay in place.
[Already disconnected in Claude.ai or missing the link?](DISTRIBUTION.md#disconnect-in-claudeai)

See [setup and troubleshooting](DISTRIBUTION.md) for installation options.
[Privacy](https://sparklaun.ch/privacy-policy) ·
[Terms](https://sparklaun.ch/terms-and-conditions) ·
[Support](mailto:support@sparklaun.ch)
