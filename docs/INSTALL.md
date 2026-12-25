# Install: MCP connector for Splunk platform

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

This guide installs the connector in Grok Bot, Grok Build, Grok or Claude Code, or adds it to Claude.ai or Claude Desktop as a custom connector. It has not been tested inside any of these clients and is not listed in any plugin store, marketplace or connector directory; install it from this repository.

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skills | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` when the host loads this plugin format; otherwise a custom connector by URL | Plugin variables, or custom connector URL and headers | Host secret store | Yes, if the plugin is loaded | Configuration provided; not tested in-app. Custom connector menus are documented; plugin-variable menus for this host were not verified. |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | **Plugins → Configure** (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app. Local plugin and Configure menus are documented. |
| Grok | Custom connector by URL, or this plugin format if the host offers it | Connector URL and authentication | Stored by Grok with the connector | No, unless a plugin with `skills/` is loaded | Custom connector URL flow is documented; static `Authorization` header support is not confirmed. Not tested in-app. |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store; other options in Claude Code settings | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request headers | Stored by Claude with the connector | No | Expected to be possible (`Authorization` is a standard header); not tested. The optional Cloudflare Access headers are not claimed to work. |

Where a menu path is unverified, this guide says so. Do not treat unverified paths as confirmed UI.

## 1. Check the requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that can load this plugin or the same MCP endpoint.
  - Claude Code with plugin support.
  - Claude.ai or Claude Desktop on a plan that allows custom connectors (see the [custom connector limits](#4e-claudeai-and-claude-desktop-custom-connector)).
- Splunk Enterprise or Splunk Cloud Platform with the **MCP Server for Splunk platform** app installed from Splunkbase and token authentication enabled.
- An MCP endpoint reachable from the client over HTTPS with a certificate from a public CA. Local and self-hosted clients only need the endpoint to be reachable from that client. Cloud-hosted clients (Grok, Claude.ai and Claude Desktop custom connectors) need the endpoint reachable from the internet.
- A dedicated Splunk user with a least-privilege role, and an encrypted MCP token for that user.

## 2. Prepare credentials on the product side

These steps are the same for every client.

1. Ask your Splunk administrator to install the **MCP Server for Splunk platform** app from Splunkbase and enable token authentication.
2. Create a **dedicated Splunk user** for agent access. Give it a role that can search only the indexes the agent needs and cannot run administrative commands. Do not use an admin account.
3. In the MCP Server app, open **Setting > Encrypted Tokens**, create a token for that user and choose the shortest practical expiry. Copy it once; it is shown only once. Current vendor docs use the tab name **Setting**.
4. Copy the **MCP endpoint URL** from the MCP Server app. It is different for every deployment, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`.

Keep the credential somewhere safe until you configure the client in step 4. Do not save it in a file inside this repository.

## 3. Add the connector to your client

### 3A. Grok Bot

The repository root is the plugin (`.cursor-plugin/plugin.json` at the root). Whether Grok Bot loads that plugin format, and which menus it uses for plugin variables, was not verified here.

**If your Grok Bot host loads this plugin format:** add the plugin from `https://github.com/clebervisconti/splunk-platform-connector` or from a local clone, using that host's own plugin method.

**Custom connector path (documented):** in the desktop app, open **Connect apps**, choose **Add a custom connector**, enter a Name, set Type to **Remote HTTPS**, enter the Server URL, add HTTP headers if needed, then choose **Add plugin**. Those menu names come from Grok Bot's public docs.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`. They are short and contain no code.

### 3B. Grok Build

This plugin is not listed in a marketplace. Public Grok Build docs describe local plugin loading:

1. Clone the repository:

   ```sh
   git clone https://github.com/clebervisconti/splunk-platform-connector.git
   ```

2. Copy the plugin folder to `~/.cursor/plugins/local/`.
3. Restart Grok Build, or run **Developer: Reload Window**.
4. Open **Customize** and confirm the plugin components, including the `splunk-platform` MCP server and the skills.

On Enterprise, local plugin imports must be allowed. The Grok Build Terminal UI loads local plugins from `.grok/plugins/`; that path is documented for the Terminal UI.

Before enabling the plugin, review `mcp.json` and `.cursor-plugin/plugin.json`. They are short and contain no code.

### 3C. Grok

Public Grok docs describe custom MCP connectors:

1. Go to grok.com/connectors.
2. Click **New Connector**, then select **Custom**.
3. Enter the MCP server URL and complete any required authentication.

Whether that form can send a static `Authorization: Bearer` header is not confirmed. If authentication cannot be completed, use Grok Build, Grok Bot or Claude Code.

If Grok offers plugins in the `.cursor-plugin` format, you can also add this repository with that host's plugin method. That plugin path was not verified here.

### 3D. Claude Code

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

### 3E. Claude.ai and Claude Desktop (custom connector)

Claude.ai and Claude Desktop do not install this repository. You add the MCP endpoint as a custom connector by URL in Claude's connector settings, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp), which also lists the plans that allow custom connectors. Then enter the values in [4E](#4e-claudeai-and-claude-desktop-custom-connector). Read the header limits there before you start.

## 4. Configure

### 4A. Grok Bot settings

If the plugin is loaded, enter the same two values as Grok Build. If you added a custom connector, enter the MCP URL and the `Authorization` header `Bearer <encrypted MCP token>` if the form offers HTTP headers.

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_MCP_URL` | Yes | No | Full HTTPS URL of the MCP endpoint shown in the MCP Server app, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`. |
| `SPLUNK_MCP_TOKEN` | Yes | Yes | Encrypted MCP token created in the MCP Server app for a dedicated least-privilege Splunk user. |

### 4B. Grok Build variables

Open **Plugins → Configure** and enter:

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_MCP_URL` | Yes | No | Full HTTPS URL of the MCP endpoint shown in the MCP Server app, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`. |
| `SPLUNK_MCP_TOKEN` | Yes | Yes | Encrypted MCP token created in the MCP Server app for a dedicated least-privilege Splunk user. |

The host stores the values and substitutes them into the `${VAR}` placeholders in `mcp.json` at connection time.

### 4C. Grok settings

If Grok loads this plugin, use the same two variables as Grok Build. If you added a custom connector, enter the MCP URL and complete the authentication the form requests. Static `Authorization` header support on that form is not confirmed.

### 4D. Claude Code options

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

### 4E. Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skills. Instead, you add the MCP endpoint yourself as a **custom connector by URL**, and send the credential as a static request header. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | Your Splunk MCP endpoint URL (the same value as `SPLUNK_MCP_URL`). |
| Request header | `Authorization` with the value `Bearer <encrypted MCP token>`. |

`Authorization` is a standard header name, so this route is expected to be possible, but it has not been tested. The endpoint must be reachable from the internet with a certificate from a public CA, because Claude may connect to custom connectors from Anthropic's cloud rather than from your computer.

If the endpoint sits behind Cloudflare Access, the service token headers `CF-Access-Client-Id` and `CF-Access-Client-Secret` are **not** standard header names. They may need approval from Anthropic, and this project does not claim that they work in Claude custom connectors. Use Claude Code or a Grok host for an endpoint that needs them.

### Optional: endpoint behind Cloudflare Access

If the Splunk web tier sits behind Cloudflare Access and you use an Access **service token**, add the two Access headers. Scope the Access policy to the service token and to the MCP path only.

**Grok Bot, Grok Build and Grok plugin hosts** (`examples/mcp.cloudflare-access.json`):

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
   - Grok Bot: reload or reconnect the plugin or custom connector.
   - Grok Build: restart Grok Build or run **Developer: Reload Window**, then confirm the server in **Customize**.
   - Grok: start a new chat with the custom connector enabled.
   - Claude Code: restart Claude Code, then run `/mcp` and check that the `splunk-platform` server is connected.
   - Claude.ai / Claude Desktop: start a new chat and enable the custom connector for it.
2. Check that the client lists the tools from the `splunk-platform` server (see [Tools exposed](../README.md#tools-exposed)). Other versions or apps may expose more tools; use the tool list the server returns.
3. Ask a harmless read-only question, for example: *"List the Splunk indexes I can access and how much data each one received in the last 24 hours."*
4. If the client shows a tool-approval prompt, check the tool name and arguments before approving.

If something fails, see [Troubleshooting](#troubleshooting).

## Troubleshooting

**All clients: HTTP 401 or 403 from the endpoint**  
The token is wrong, expired or deactivated, or the user lacks the role the app requires. Create a new encrypted token in the MCP Server app and update it in the client.

**All clients: connection refused, timeout or TLS error**  
The endpoint must be reachable from the client over HTTPS with a certificate from a public CA. Local and self-hosted clients only need client reachability. Cloud-hosted clients need the endpoint reachable from the internet. Check DNS, firewall rules and the certificate chain. Do not work around this by disabling TLS verification.

**Grok Bot**  
If the plugin is loaded, confirm both variables are filled in. If you used **Connect apps** → **Add a custom connector**, confirm the Remote HTTPS URL and headers. Plugin-install menus for Grok Bot were not verified here.

**Grok Build**  
Open **Plugins → Configure** and confirm `SPLUNK_MCP_URL` and `SPLUNK_MCP_TOKEN`. If you installed from a clone, confirm the folder is under `~/.cursor/plugins/local/` and reload the window. On Enterprise, local plugin imports must be allowed.

**Grok**  
Confirm the MCP URL is publicly reachable. Public docs describe **New Connector** → **Custom** and completing authentication; they do not confirm a static `Authorization` header. If authentication fails, use Grok Build, Grok Bot or Claude Code.

**Claude Code**  
Run `/mcp` and check `splunk-platform`. Run `/plugin` and confirm both options are filled in. Keep `"type": "http"` in `.mcp.json`. Restart Claude Code after changing options.

**Claude.ai / Claude Desktop**  
The endpoint must be reachable from the internet. Standard header names such as `Authorization` work; custom header names such as the Cloudflare Access headers are not confirmed for Claude custom connectors.

More cases: [README troubleshooting](../README.md#troubleshooting).

## Update

- **Grok Bot:** update the plugin or custom connector with the host's own method.
- **Grok Build:** replace the local plugin folder, or pull the latest version, then reload.
- **Grok:** nothing to update in a custom connector, but re-check its tools.
- **Claude Code:** update the plugin with the `/plugin` command, or `git pull` in a local clone.
- **Claude.ai / Claude Desktop:** nothing to update in the connector, but re-check its tools.

Review [CHANGELOG.md](../CHANGELOG.md) after every update. Re-check the tool list after vendor upgrades, because tools come from the vendor server at runtime.

## Uninstall

1. Remove or disable the connector in each client: the plugin or custom connector in Grok Bot, the plugin in Grok Build, the custom connector in Grok, the plugin in Claude Code (`/plugin`), or the custom connector in Claude's connector settings.
2. Revoke or delete the credential you created for it on the product side.
