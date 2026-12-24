# Install: MCP connector for Splunk platform

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

This guide installs the connector in Grok Bot, Grok Build, Grok or Claude Code, or adds it to Claude.ai or Claude Desktop as a custom connector. It has not been tested inside any of these clients and is not listed in any plugin store, marketplace or connector directory; install it from this repository.

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skill | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Grok | `.cursor-plugin/plugin.json` + `mcp.json`, where Grok offers plugins in this format | Host plugin variables (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store; other options in Claude Code settings | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request headers | Stored by Claude with the connector | No | Expected to be possible (`Authorization` is a standard header); not tested. The optional Cloudflare Access headers are not claimed to work. |

No public Grok documentation for installing plugins was verified for this release. The Grok Bot, Grok Build and Grok steps apply to any plugin host that reads the `.cursor-plugin` format; use your host's own documentation for menu names.

## 1. Check the requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support.
  - Claude.ai or Claude Desktop on a plan that allows custom connectors (see the [custom connector limits](#4c-claudeai-and-claude-desktop-custom-connector)).
- Splunk Enterprise or Splunk Cloud Platform with the **MCP Server for Splunk platform** app installed from Splunkbase and token authentication enabled.
- An MCP endpoint reachable from the client over HTTPS with a certificate from a public CA. For Claude.ai and Claude Desktop custom connectors, plan for it to be reachable from the internet.
- A dedicated Splunk user with a least-privilege role, and an encrypted MCP token for that user.

## 2. Prepare credentials on the product side

These steps are the same for every client.

1. Ask your Splunk administrator to install the **MCP Server for Splunk platform** app from Splunkbase and enable token authentication.
2. Create a **dedicated Splunk user** for agent access. Give it a role that can search only the indexes the agent needs and cannot run administrative commands. Do not use an admin account.
3. In the MCP Server app, open **Settings > Encrypted Tokens**, create a token for that user and choose the shortest practical expiry. Copy it once; it is shown only once.
4. Copy the **MCP endpoint URL** from the MCP Server app. It is different for every deployment, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`.

Keep the credential somewhere safe until you configure the client in step 4. Do not save it in a file inside this repository.

## 3. Add the connector to your client

### 3A. Grok Bot, Grok Build and Grok

These steps apply to any plugin host that reads the `.cursor-plugin` format. The repository root is the plugin (`.cursor-plugin/plugin.json` at the root). Use whichever method your host supports, with the menu names from your host's documentation.

**Option A: from the Git repository.** If your host can add a plugin from a Git repository URL, use `https://github.com/clebervisconti/splunk-platform-connector` and confirm the plugin name `splunk-platform` and version `0.1.0`.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/splunk-platform-connector.git
```

Then point the host at the cloned folder, or copy it into the host's local plugin directory, as your host's documentation describes.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`. They are short and contain no code.

### 3B. Claude Code

**Option A: from the Git repository.**

```text
/plugin install clebervisconti/splunk-platform-connector
```

Installing straight from a Git address needs a recent Claude Code version. If yours does not support it, use Option B. The [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference) describes the current install commands, including marketplaces.

**Option B: from a local clone.**

```sh
git clone https://github.com/clebervisconti/splunk-platform-connector.git
claude --plugin-dir ./splunk-platform-connector
```

Optional check: `claude plugin validate ./splunk-platform-connector`.

Before enabling the plugin, review `.claude-plugin/plugin.json` and `.mcp.json`. They are short and contain no code.

### 3C. Claude.ai and Claude Desktop (custom connector)

Claude.ai and Claude Desktop do not install this repository. You add the MCP endpoint as a custom connector by URL in Claude's connector settings, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp), which also lists the plans that allow custom connectors. Then enter the values in [4C](#4c-claudeai-and-claude-desktop-custom-connector). Read the header limits there before you start.

## 4. Configure

### 4A. Grok Bot, Grok Build and Grok variables

Open the plugin settings in the host and enter:

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_MCP_URL` | Yes | No | Full HTTPS URL of the MCP endpoint shown in the MCP Server app, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`. |
| `SPLUNK_MCP_TOKEN` | Yes | Yes | Encrypted MCP token created in the MCP Server app for a dedicated least-privilege Splunk user. |

The host stores the values and substitutes them into the `${VAR}` placeholders in `mcp.json` at connection time.

### 4B. Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for these `userConfig` options when you enable the plugin. Options marked sensitive are masked when you type them and are stored in Claude Code's credential store; the other options are stored in Claude Code's settings. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `splunk_mcp_url` | Yes | No | `SPLUNK_MCP_URL` | Splunk MCP Server endpoint URL. |
| `splunk_mcp_token` | Yes | Yes | `SPLUNK_MCP_TOKEN` | Splunk MCP encrypted token. |

Claude Code substitutes them into the `${user_config.KEY}` placeholders in `.mcp.json`:

```json
{
  "mcpServers": {
    "splunk-platform": {
      "type": "http",
      "url": "${user_config.splunk_mcp_url}",
      "headers": {
        "Authorization": "Bearer ${user_config.splunk_mcp_token}"
      }
    }
  }
}
```

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`. To change the values later, use the `/plugin` command to manage the plugin and its configuration, then restart Claude Code.

### 4C. Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skill. Instead, you add the MCP endpoint yourself as a **custom connector by URL**, and send the credential as a static request header. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | Your Splunk MCP endpoint URL (the same value as `SPLUNK_MCP_URL`). |
| Request header | `Authorization` with the value `Bearer <encrypted MCP token>`. |

`Authorization` is a standard header name, so this route is expected to be possible, but it has not been tested. The endpoint must be reachable from the internet with a certificate from a public CA, because Claude may connect to custom connectors from Anthropic's cloud rather than from your computer.

If the endpoint sits behind Cloudflare Access, the service token headers `CF-Access-Client-Id` and `CF-Access-Client-Secret` are **not** standard header names. They may need approval from Anthropic, and this project does not claim that they work in Claude custom connectors. Use Claude Code or a Grok host for an endpoint that needs them.

### Optional: endpoint behind Cloudflare Access

If the Splunk web tier sits behind Cloudflare Access and you use an Access **service token**, add the two Access headers. Scope the Access policy to the service token and to the MCP path only.

**Grok Bot, Grok Build and Grok** (`examples/mcp.cloudflare-access.json`):

1. Copy `examples/mcp.cloudflare-access.json` over `mcp.json`.
2. Add these two properties to `variables.properties` in `.cursor-plugin/plugin.json` (and, if you want them enforced, to `variables.required`):

   ```json
   "CF_ACCESS_CLIENT_ID": { "type": "string", "title": "Cloudflare Access service token Client ID" },
   "CF_ACCESS_CLIENT_SECRET": { "type": "string", "title": "Cloudflare Access service token Client Secret" }
   ```

3. Enter both values in the host's plugin settings.

**Claude Code** (`examples/claude.mcp.cloudflare-access.json`), in a local clone started with `claude --plugin-dir`:

1. Copy `examples/claude.mcp.cloudflare-access.json` over `.mcp.json`.
2. Add these two options to `userConfig` in `.claude-plugin/plugin.json`:

   ```json
   "cf_access_client_id": { "type": "string", "title": "Cloudflare Access service token Client ID", "description": "Client ID of the Access service token.", "required": true, "sensitive": true },
   "cf_access_client_secret": { "type": "string", "title": "Cloudflare Access service token Client Secret", "description": "Client Secret of the Access service token.", "required": true, "sensitive": true }
   ```

3. Restart Claude Code and enter both values when it asks for the plugin configuration. Both are stored in Claude Code's credential store.

**Claude.ai and Claude Desktop custom connector:** `CF-Access-Client-Id` and `CF-Access-Client-Secret` are not standard header names. They may need approval from Anthropic, and this project does not claim that they work in Claude custom connectors.

These headers are not in the default `mcp.json` or `.mcp.json` because most deployments do not use them, and an unset placeholder could be sent as a literal header value.

## 5. Verify

1. Reload the connector:
   - Grok hosts: reload the plugin or restart the host.
   - Claude Code: restart Claude Code, then run `/mcp` and check that the `splunk-platform` server is connected.
   - Claude.ai / Claude Desktop: start a new chat and enable the custom connector for it.
2. Check that the client lists the tools from the `splunk-platform` server (see [Tools exposed](../README.md#tools-exposed)).
3. Ask a harmless read-only question, for example: *"List the Splunk indexes I can access and how much data each one received in the last 24 hours."*
4. If the client shows a tool-approval prompt, check the tool name and arguments before approving.

If something fails, see [Troubleshooting](../README.md#troubleshooting).

## Update

- **Grok hosts:** pull the latest version (or update it in the host).
- **Claude Code:** update the plugin with the `/plugin` command, or `git pull` in a local clone.
- **Claude.ai / Claude Desktop:** nothing to update in the connector, but re-check its tools.

Review [CHANGELOG.md](../CHANGELOG.md) after every update. Re-check the tool list after vendor upgrades, because tools come from the vendor server at runtime.

## Uninstall

1. Remove or disable the connector in each client: the plugin in a Grok host, the plugin in Claude Code (`/plugin`), or the custom connector in Claude's connector settings.
2. Revoke or delete the credential you created for it on the product side.
