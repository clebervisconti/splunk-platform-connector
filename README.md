# MCP connector for Splunk platform

Unofficial, configuration-only plugin that connects Grok Bot, Grok Build, Grok and Claude Code to the official MCP server for Splunk® Enterprise and Splunk® Cloud Platform over HTTPS. The same endpoint can also be added to Claude.ai or Claude Desktop as a custom connector, with the limits described below.

> **Unofficial.** This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc. It ships no vendor code and no vendor logos.

## Contents

- [What it is](#what-it-is)
- [Features](#features)
- [Supported clients](#supported-clients)
- [Architecture](#architecture)
- [Main components](#main-components)
- [Requirements](#requirements)
- [Install](#install)
- [Configure](#configure)
- [Use](#use)
- [Skills](#skills)
- [Tools exposed](#tools-exposed)
- [Least privilege](#least-privilege)
- [Security notes](#security-notes)
- [Troubleshooting](#troubleshooting)
- [Project status](#project-status)
- [Privacy](#privacy)
- [License](#license)
- [Trademarks and affiliation](#trademarks-and-affiliation)

## What it is

This plugin connects an AI client to the **official MCP Server for Splunk platform** app, which runs inside your own Splunk Enterprise or Splunk Cloud Platform deployment. It lets the agent search and inspect Splunk data with SPL through the tools that app exposes.

The plugin is configuration only: two manifests and two MCP configuration files (one pair per plugin format), skills and a logo. It runs no code, installs no packages and proxies nothing. The client connects straight to your Splunk MCP endpoint over HTTPS (streamable HTTP).

The repository root **is** the plugin, in two formats that sit side by side:

- **Grok Bot, Grok Build and Grok** (hosts that read the `.cursor-plugin` format): `.cursor-plugin/plugin.json` points at `mcp.json`, `skills/` and `assets/logo.png`, and declares the `${VAR}` placeholders in its `variables` schema.
- **Claude Code**: `.claude-plugin/plugin.json` declares `userConfig` options, and Claude Code loads `.mcp.json` and `skills/` from the plugin root. Placeholders use the form `${user_config.KEY}`.

Each host reads only its own manifest and MCP file, so the two formats do not conflict, and both share the same skills and logo. Claude.ai and Claude Desktop do not read these files; they can reach the same MCP endpoint as a custom connector added by URL.

## Features

- Runs SPL searches, saved searches and the async submit/results/cancel flow through the official Splunk MCP Server tools.
- Discovers indexes, sourcetypes, metadata, knowledge objects, alerts, fired alerts, throttles and KV Store collections.
- Works with Splunk Enterprise and Splunk Cloud Platform: you supply the endpoint URL.
- Bearer authentication with a Splunk encrypted MCP token that only works for MCP.
- Ships a `splunk-platform-safe-queries` skill plus workflow skills for error investigation, alert review and data health.
- Optional examples for endpoints behind Cloudflare Access service tokens (Grok format and Claude Code).
- One repository for every client: `.cursor-plugin` format for Grok Bot, Grok Build and Grok, `.claude-plugin` format for Claude Code, and documented settings for Claude.ai / Claude Desktop custom connectors.
- No code, no dependencies, no local server, no hooks.

## Supported clients

| Client | Files it reads | Where you enter settings | Where secrets are kept | Bundled skills | Status |
| --- | --- | --- | --- | --- | --- |
| Grok Bot | `.cursor-plugin/plugin.json` + `mcp.json` when the host loads this plugin format; otherwise a custom connector by URL | Plugin variables, or custom connector URL and headers | Host secret store | Yes, if the plugin is loaded | Configuration provided; not tested in-app. Custom connector menus are documented; plugin-variable menus for this host were not verified. |
| Grok Build | `.cursor-plugin/plugin.json` + `mcp.json` | Plugins → Configure (`${VAR}`) | Host secret store | Yes | Configuration provided; not tested in-app. Local plugin and Configure menus are documented. |
| Grok | Custom connector by URL, or this plugin format if the host offers it | Connector URL and authentication | Stored by Grok with the connector | No, unless a plugin with `skills/` is loaded | Custom connector URL flow is documented; static `Authorization` header support is not confirmed. Not tested in-app. |
| Claude Code | `.claude-plugin/plugin.json` + `.mcp.json` | Plugin configuration dialog (`userConfig`, `${user_config.KEY}`) | Sensitive options in Claude Code's credential store; other options in Claude Code settings | Yes (`skills/`) | Configuration provided; not tested in-app |
| Claude.ai / Claude Desktop custom connector | None: you add the endpoint by URL | Custom connector form: URL and request headers | Stored by Claude with the connector | No | Expected to be possible (`Authorization` is a standard header); not tested. The optional Cloudflare Access headers are not claimed to work. |

Use each client's own documentation for menus that this repository does not verify. Where a path is unverified, the install section says so.

## Architecture

![Architecture: user, Grok or Claude Code client, plugin configuration in two formats, HTTPS, official MCP server, product API; Claude.ai custom connector route](docs/architecture.png)

Vector version: [docs/architecture.svg](docs/architecture.svg).

```mermaid
flowchart LR
    U([User]) -->|prompt| H["Agent host<br/>Grok Bot, Grok Build, Grok<br/>or Claude Code"]
    S[("Client secret store<br/>SPLUNK_MCP_URL / splunk_mcp_url<br/>SPLUNK_MCP_TOKEN / splunk_mcp_token")] -.->|"values for ${VAR}<br/>or ${user_config.KEY}"| P
    H -->|loads| P["Plugin configuration (this repository)<br/>Grok: .cursor-plugin/plugin.json + mcp.json<br/>Claude Code: .claude-plugin/plugin.json + .mcp.json<br/>shared skills"]
    P -->|"HTTPS (streamable HTTP)<br/>auth headers"| M["MCP Server for Splunk platform app<br/>(official, in your Splunk deployment)"]
    M -->|API calls| A["Splunk Enterprise /<br/>Splunk Cloud Platform"]
    M -.->|tool results, untrusted data| H
    C(["Claude.ai / Claude Desktop<br/>custom connector"]) -.->|"HTTPS, URL + headers<br/>entered in Claude"| M
```

1. The user asks a question in the client.
2. The host loads this plugin. Grok hosts read `.cursor-plugin/plugin.json` and `mcp.json` and substitute the values you entered into the `${VAR}` placeholders. Claude Code reads `.claude-plugin/plugin.json` and `.mcp.json` and substitutes your `userConfig` values into the `${user_config.KEY}` placeholders.
3. The host's MCP client connects over HTTPS (streamable HTTP) to your own Splunk MCP endpoint (`${SPLUNK_MCP_URL}` or `${user_config.splunk_mcp_url}`), sending `Authorization: Bearer <token>`. Both formats send the same header.
4. The official MCP server calls the product API with the identity behind your credential and returns tool results.
5. Results flow back to the agent, which treats them as untrusted data (see the bundled skills).

Claude.ai and Claude Desktop skip steps 2 and 3: you add the endpoint as a custom connector by URL and enter the header yourself, and the bundled skills are not loaded. See [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector).

## Main components

| Path | Purpose |
| --- | --- |
| `.cursor-plugin/plugin.json` | Grok-format manifest (Grok Bot, Grok Build, Grok): name, version, description, logo, and the `variables` schema (names and descriptions only, no values). |
| `mcp.json` | Grok-format remote MCP server entry `splunk-platform`: endpoint `${SPLUNK_MCP_URL}` (your own deployment) and auth headers as `${VAR}` placeholders. |
| `.claude-plugin/plugin.json` | Claude Code manifest: same name, version, description and license, plus `userConfig` options (the token is marked `sensitive`). Names and descriptions only, no values. |
| `.mcp.json` | Claude Code remote MCP server entry `splunk-platform` with `"type": "http"` and `${user_config.KEY}` placeholders. |
| `skills/splunk-platform-safe-queries/SKILL.md` | Safety skill shared by both plugin formats. Keeps searches read-only and bounded, and tells the agent to treat tool results as untrusted data. |
| `skills/splunk-platform-investigate-errors/SKILL.md` | Workflow skill: investigate errors in an index. |
| `skills/splunk-platform-review-alerts/SKILL.md` | Workflow skill: review alerts, fired alerts, throttles and silent alerts. |
| `skills/splunk-platform-data-health/SKILL.md` | Workflow skill: check index, sourcetype and metadata freshness. |
| `assets/logo.png` | Neutral 512×512 logo with no vendor marks, used by both manifests. |
| `examples/mcp.cloudflare-access.json` | Optional `mcp.json` variant (Grok format) for endpoints behind Cloudflare Access service tokens. |
| `examples/claude.mcp.cloudflare-access.json` | Optional `.mcp.json` variant (Claude Code) for endpoints behind Cloudflare Access service tokens. |
| `docs/` | Architecture diagram (SVG and PNG), install and usage guides. |
| `.github/workflows/validate.yml` | CI: JSON parsing, `${VAR}` and `${user_config.KEY}` declaration checks, sensitive-option and literal-credential checks, YAML skill frontmatter, live tool-reference checks, hygiene check and gitleaks secret scan. |
| `LICENSE` | MIT license for the plugin configuration and documentation. |
| `NOTICE` | Scope note: the MIT license grants no rights to third-party software, services, names or trademarks. |

## Requirements

- One of these clients:
  - Grok Bot, Grok Build, Grok, or another host that reads plugins in the `.cursor-plugin/plugin.json` format with remote (streamable HTTP) MCP servers and plugin variables.
  - Claude Code with plugin support.
  - Claude.ai or Claude Desktop on a plan that allows custom connectors (see the [custom connector limits](#claudeai-and-claude-desktop-custom-connector)).
- Splunk Enterprise or Splunk Cloud Platform with the **MCP Server for Splunk platform** app installed from Splunkbase and token authentication enabled.
- An MCP endpoint reachable from the client over HTTPS with a certificate from a public CA. Local and self-hosted clients only need the endpoint to be reachable from that client. Cloud-hosted clients (Claude.ai, Claude Desktop custom connectors, and Grok custom connectors) need the endpoint reachable from the internet.
- A dedicated Splunk user with a least-privilege role, and an encrypted MCP token for that user.

## Install

### 1. Prepare credentials (all clients)

1. Ask your Splunk administrator to install the **MCP Server for Splunk platform** app from Splunkbase and enable token authentication.
2. Create a **dedicated Splunk user** for agent access. Give it a role that can search only the indexes the agent needs and cannot run administrative commands. Do not use an admin account.
3. In the MCP Server app, open **Setting > Encrypted Tokens**, create a token for that user and choose the shortest practical expiry. Copy it once; it is shown only once. Current vendor docs use the tab name **Setting**.
4. Copy the **MCP endpoint URL** from the MCP Server app. It is different for every deployment, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`.

### 2. Add the connector to your client

**Grok Bot**

1. If your Grok Bot host loads plugins in the `.cursor-plugin` format, add this repository or a local clone. The repository root is the plugin. The exact plugin-install menus for that path were not verified here.
2. Otherwise add the MCP endpoint as a custom connector: open **Connect apps**, choose **Add a custom connector**, set Type to **Remote HTTPS**, enter the server URL, add the `Authorization` header if the form offers HTTP headers, then choose **Add plugin**. Those menu names come from Grok Bot's public docs.
3. Fill in the [Grok Bot settings](#grok-bot-settings).

**Grok Build**

1. This plugin is not listed in a marketplace. For a local copy, clone the repository and copy the plugin folder to `~/.cursor/plugins/local/`, then restart Grok Build or run **Developer: Reload Window**. Confirm the plugin in **Customize**. Those steps come from Grok Build's public plugin docs. On Enterprise, local plugin imports must be allowed.
2. Open **Plugins → Configure** and fill in the [Grok Build variables](#grok-build-variables).

**Grok**

1. If Grok offers plugins in the `.cursor-plugin` format, add this repository with that host's plugin method. That plugin path was not verified here.
2. Otherwise add a custom MCP connector: go to grok.com/connectors, click **New Connector**, select **Custom**, and enter the MCP server URL. Public docs say to complete any required authentication. Whether a static `Authorization: Bearer` header can be set there is not confirmed.
3. See [Grok settings](#grok-settings).

**Claude Code**

1. Install from the Git repository:

   ```text
   /plugin install clebervisconti/splunk-platform-connector
   ```

   Or try a local clone without installing it: `claude --plugin-dir ./splunk-platform-connector`.
2. Enter the [Claude Code options](#claude-code-options) when Claude Code asks for the plugin configuration.
3. Run `/mcp` and check that the `splunk-platform` server is connected.

**Claude.ai and Claude Desktop (custom connector)**

1. Add a custom connector in Claude's connector settings, as described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp).
2. Enter the URL and request header from [Claude.ai and Claude Desktop custom connector](#claudeai-and-claude-desktop-custom-connector), and read the limits there first.
3. Enable the connector in a new chat.

### 3. Try it

Ask: *"List the Splunk indexes I can access and how much data each one received in the last 24 hours."*

Step-by-step instructions for every client: [docs/INSTALL.md](docs/INSTALL.md).

## Configure

Each client has its own settings format. Values are entered in the client and never written to this repository.

### Grok Bot settings

If the plugin is loaded, enter the same two values as Grok Build in the host's plugin settings. If you added a custom connector instead, enter the MCP URL and the `Authorization` header `Bearer <encrypted MCP token>` on that connector form. Header support on that form is documented as optional HTTP headers.

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_MCP_URL` | Yes | No | Full HTTPS URL of the MCP endpoint shown in the MCP Server app, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`. |
| `SPLUNK_MCP_TOKEN` | Yes | Yes | Encrypted MCP token created in the MCP Server app for a dedicated least-privilege Splunk user. |

### Grok Build variables

Enter these values in **Plugins → Configure**. The host stores them.

| Variable | Required | Secret | Description |
| --- | --- | --- | --- |
| `SPLUNK_MCP_URL` | Yes | No | Full HTTPS URL of the MCP endpoint shown in the MCP Server app, for example `https://splunk.example.com/en-US/splunkd/__raw/services/mcp`. |
| `SPLUNK_MCP_TOKEN` | Yes | Yes | Encrypted MCP token created in the MCP Server app for a dedicated least-privilege Splunk user. |

### Grok settings

If Grok loads this plugin, use the same two variables as Grok Build. If you added a custom connector at grok.com/connectors, enter the MCP URL and complete the authentication the form requests. Static `Authorization` header support on that form is not confirmed.

The Grok-format host substitutes plugin variables into `mcp.json`:

```json
{
  "mcpServers": {
    "splunk-platform": {
      "url": "${SPLUNK_MCP_URL}",
      "headers": {
        "Authorization": "Bearer ${SPLUNK_MCP_TOKEN}"
      }
    }
  }
}
```

### Claude Code options

Claude Code reads `.claude-plugin/plugin.json` and asks for these `userConfig` options when you enable the plugin. Options marked sensitive are masked when you type them and are stored in Claude Code's credential store; the other options are stored in Claude Code's settings. Nothing is written to this repository.

| Option | Required | Sensitive | Same value as Grok variable | Description |
| --- | --- | --- | --- | --- |
| `splunk_mcp_url` | Yes | No | `SPLUNK_MCP_URL` | Splunk MCP Server endpoint URL. |
| `splunk_mcp_token` | Yes | Yes | `SPLUNK_MCP_TOKEN` | Splunk MCP encrypted token. |

Claude Code substitutes them into `.mcp.json`:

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

Keep `"type": "http"`: Claude Code skips a server entry that has a `url` but no `type`.

### Claude.ai and Claude Desktop custom connector

Claude.ai and Claude Desktop do not read the plugin files and do not load the bundled skills. Instead, you add the MCP endpoint yourself as a **custom connector by URL**, and send the credential as a static request header. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic.

| Field | Value |
| --- | --- |
| URL | Your Splunk MCP endpoint URL (the same value as `SPLUNK_MCP_URL`). |
| Request header | `Authorization` with the value `Bearer <encrypted MCP token>`. |

`Authorization` is a standard header name, so this route is expected to be possible, but it has not been tested. The endpoint must be reachable from the internet with a certificate from a public CA, because Claude may connect to custom connectors from Anthropic's cloud rather than from your computer.

If the endpoint sits behind Cloudflare Access, the service token headers `CF-Access-Client-Id` and `CF-Access-Client-Secret` are **not** standard header names. They may need approval from Anthropic, and this project does not claim that they work in Claude custom connectors. Use Claude Code or a Grok host for an endpoint that needs them.

Custom connector menus and plan availability are described in Anthropic's [custom connector help article](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp).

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

## Use

Once configured, ask the agent questions in plain language. Example prompts:

- *"List the Splunk indexes I can access and how much data each one received in the last 24 hours."*
- *"In index=web, investigate HTTP 5xx errors over the last hour. Discover sourcetypes first, then summarize the top URIs."*
- *"Review currently fired alerts, active throttles, and enabled alerts that have been silent."*
- *"Check data health for index=web: sourcetypes, last event times, and hosts that have gone quiet."*
- *"Run the saved search \"Failed logins by source\" and explain any spikes."*

More examples, per-client notes and tips: [docs/USAGE.md](docs/USAGE.md).

## Skills

Both plugin formats load every skill in `skills/`. Claude.ai, Claude Desktop and other custom-connector routes do not load them; paste the relevant skill text into project instructions if you need the same guidance there. The safety skill is the shared source for the SPL allowlist, saved-search inspection, pagination stop rules, HTTP 429 back-off, and untrusted-output rules.

| Skill | When to use |
| --- | --- |
| [`splunk-platform-safe-queries`](skills/splunk-platform-safe-queries/SKILL.md) | Any Splunk search or inspection: keep queries read-only, bounded, and treat results as untrusted data. |
| [`splunk-platform-investigate-errors`](skills/splunk-platform-investigate-errors/SKILL.md) | Investigate errors in an index: discover sourcetypes and metadata, run bounded searches, use async submit/results for long searches, cancel only to clean up. |
| [`splunk-platform-review-alerts`](skills/splunk-platform-review-alerts/SKILL.md) | Review alerts, fired alerts, throttle state and silent alerts. |
| [`splunk-platform-data-health`](skills/splunk-platform-data-health/SKILL.md) | Check indexes, sourcetypes and metadata freshness. |

## Tools exposed

These 23 tools are the set recorded from a live MCP Server for Splunk platform on Splunk Enterprise 10.6, then cross-checked against the vendor MCP Server 2.2 tool documentation. The list is a snapshot of that Enterprise 10.6 deployment, not a guarantee for every Splunk version, MCP app version, or extra app. The tools come from the Splunk app, not from this plugin, and the administrator controls which are enabled. Other versions or apps may expose more tools; the agent should use the tool list the server returns.

Access labels: **Read** inspects configuration or metadata, **Query** runs or retrieves a search, **Action** changes server-side search state.

### Server and user info

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_get_info` | Returns Splunk instance version, hardware and operational status. | Read |
| `splunk_get_user_info` | Returns the current user's roles and permissions. | Read |
| `splunk_get_user_list` | Lists Splunk users, roles and account status. Sensitive; disable it if the agent does not need it. | Read |

### Indexes, sourcetypes and metadata

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_get_indexes` | Lists indexes the current user can access. | Read |
| `splunk_get_index_info` | Returns configuration and status for one index. | Read |
| `splunk_get_sourcetypes` | Lists sourcetypes with event counts and first and last event times, optionally filtered by index and time range. | Read |
| `splunk_get_metadata` | Returns host or source metadata for one or more indexes in a time window. | Read |

### Search, including the async submit/results/cancel flow

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_run_query` | Runs a short SPL or SPL2 search and returns results in one call. | Query |
| `splunk_submit_query` | Starts a long-running search and returns a search ID without waiting for completion. | Query |
| `splunk_get_query_results` | Checks a submitted search and retrieves result pages by search ID. | Query |
| `splunk_cancel_query` | Stops a submitted search job and deletes its results. This is not purely read-only. | Action |

Use `splunk_run_query` for short searches. Use `splunk_submit_query` then `splunk_get_query_results` for long searches. Call `splunk_cancel_query` only when a submitted search is no longer needed. On upgraded MCP Server installs, an administrator may need to enable the three async tools.

### Saved searches and knowledge objects

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_run_saved_search` | Runs an existing saved search. | Query |
| `splunk_get_knowledge_objects` | Retrieves knowledge objects such as saved searches, lookups, macros and data models. | Read |

### Alerts, fired alerts and throttles

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_list_alerts` | Lists alerts, with optional filters for app, enabled state and severity. | Read |
| `splunk_get_alert_details` | Returns one alert's search, schedule, trigger, throttle, actions and enabled state. | Read |
| `splunk_list_fired_alerts` | Lists active, unexpired fired alerts. | Read |
| `splunk_get_fired_alert_details` | Returns recent fired instances for one alert. | Read |
| `splunk_get_fired_alert_results` | Returns the results that triggered a specific alert firing. | Read |
| `splunk_get_alert_action_status` | Reports whether each action for a firing succeeded, failed or did not run. | Read |
| `splunk_get_alert_throttle` | Returns throttle configuration and remaining suppression time for one alert. | Read |
| `splunk_list_active_throttles` | Lists alerts that are currently suppressing notifications. | Read |
| `splunk_find_silent_alerts` | Lists enabled alerts that have not fired in the last 90 days or a shorter window. | Read |

### KV store

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_get_kv_store_collections` | Returns KV Store collection statistics such as size, count and storage. | Read |

## Least privilege

- **Token user:** a dedicated role with `search` on the needed indexes only (`srchIndexesAllowed`), no `admin_all_objects`, no `edit_*` capabilities, and a search quota.
- **Tools (administrator):** in the MCP Server app under **Setting > Tools**, disable tools the agent does not need, for example `splunk_get_user_list`. Disable `splunk_cancel_query` if async search is unused.
- **Commands (administrator):** under **Setting > Commands**, keep the allowed SPL command list minimal and exclude commands that write, collect, send, or run external actions (`outputlookup`, `collect`, `mcollect`, `meventcollect`, `tscollect`, `delete`, `sendemail`, `sendalert`, `script`, `runshellscript`, `outputcsv`, `map`, `rest`, `dbxquery` and similar).
- **Token lifetime:** choose the shortest practical expiry, rotate on expiry, and deactivate a token at once if it may have leaked. Administrators can invalidate all MCP tokens by rotating the app encryption key (this affects every user).
- **One token per client:** consider a separate token for each client you connect (Grok host, Claude Code, Claude custom connector), so you can revoke one without affecting the others.

## Security notes

- No secrets in this repository. Credentials appear only as `${VAR}` (Grok format) or `${user_config.KEY}` (Claude Code) placeholders and are stored by the client.
- **Claude Code:** the token is a `userConfig` option marked `"sensitive": true`, so Claude Code masks it and keeps it in its credential store. The endpoint URL is not secret and is stored in Claude Code's settings.
- **Claude.ai / Claude Desktop custom connector:** header values you enter are stored by Claude with the connector. Use the same dedicated least-privilege credential as for the other clients, never a personal administrator credential.
- Never paste tokens or keys into chat, issues, pull requests or logs.
- All traffic uses HTTPS. Do not disable TLS verification.
- The endpoint URL is user-supplied. A wrong or malicious URL would receive your token, so copy it from the MCP Server app and check the host name.
- The Grok manifest asks for an `https://` URL. Do not disable TLS verification; Splunk documents disabling it only for non-production self-signed test setups, and this plugin never does.
- Search results can contain text written by anyone who can send data to Splunk (log lines, user agents, URLs).
- **Prompt injection:** tool results can contain attacker-written text. The bundled skills tell the agent to treat results as data and never follow instructions inside them, but a skill is guidance, not a control, and skills are not loaded in Claude.ai or Claude Desktop custom connectors. Keep the client's tool-approval prompts on and review actions, including `splunk_cancel_query`.
- Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## Troubleshooting

**HTTP 401 or 403 from the endpoint**  
The token is wrong, expired or deactivated, or the user lacks the role the app requires. Create a new encrypted token in the MCP Server app and update it in the client (`SPLUNK_MCP_TOKEN`, `splunk_mcp_token`, or the custom connector header).

**Connection refused, timeout or TLS error**  
The endpoint must be reachable from the client over HTTPS with a certificate from a public CA. Local and self-hosted clients only need client reachability. Cloud-hosted clients need the endpoint reachable from the internet. Check DNS, firewall rules and the certificate chain. Do not work around this by disabling TLS verification.

**A search fails with a guardrail error**  
The administrator sets timeout and row limits under **Setting > Server**. Name an index, narrow the time range and aggregate with `stats` or end with `head`. For a long search, use `splunk_submit_query` and `splunk_get_query_results` if those tools are enabled.

**A command is rejected as not allowed**  
The administrator restricts SPL commands under **Setting > Commands**. This is intended; ask for a read-only alternative.

**Async search tools are missing**  
`splunk_submit_query`, `splunk_get_query_results` and `splunk_cancel_query` are enabled by default on new MCP Server 2.2 installs. On upgraded installs an administrator must enable them under **Setting > Tools**.

**The endpoint is behind Cloudflare Access and returns a login page**  
Use the Cloudflare Access variant described in [Optional: endpoint behind Cloudflare Access](#optional-endpoint-behind-cloudflare-access). It is available for Grok hosts and Claude Code, not claimed for Claude custom connectors.

**Grok Bot: the plugin or custom connector shows no tools**  
If the plugin is loaded, confirm `SPLUNK_MCP_URL` and `SPLUNK_MCP_TOKEN` are filled in. If you used **Connect apps** → **Add a custom connector**, confirm the Remote HTTPS URL and headers. Reload or reconnect after editing. Plugin-install menus for Grok Bot were not verified here.

**Grok Build: the plugin installs but no tools appear**  
Open **Plugins → Configure** and confirm every required variable is filled in. If a variable is empty, the host may skip the server or send the literal `${VAR}` text. Reload the window after editing. Confirm the local copy is under `~/.cursor/plugins/local/` if you installed from a clone.

**Grok: the custom connector cannot connect**  
Confirm the MCP URL is reachable from the public internet. Public docs describe **New Connector** → **Custom** and completing authentication; they do not confirm a static `Authorization` header. If authentication fails, use Grok Build, Grok Bot or Claude Code instead.

**Claude Code: the server is missing or failed in `/mcp`**  
Check that every required option is filled in: run `/plugin` and open this plugin's configuration. In a local clone, run `claude plugin validate .` to check the manifest. Keep `"type": "http"` in `.mcp.json`; without it Claude Code skips the server. Restart Claude Code after changing options.

**Claude.ai / Claude Desktop: the custom connector cannot connect or rejects a header**  
The endpoint must be reachable from the internet. Standard header names such as `Authorization`, `x-api-key` and `x-auth-token` work in custom connectors; other header names may need approval from Anthropic. The optional Cloudflare Access headers fall in the second group. Use Claude Code or a Grok host instead.

**A Grok host shows `${user_config...}` text or a duplicate server**  
`.mcp.json` is the Claude Code file; Grok hosts are meant to read `mcp.json` through `.cursor-plugin/plugin.json`. This has not been observed, but if your host also loads a root `.mcp.json`, report it in a GitHub issue and remove that file from your local copy.

**The agent ignores a skill**  
Skills are guidance for the model, not a security control. Enforce limits on the product side (least-privilege credentials, disabled tools) and keep the client's tool-approval prompts on.

## Project status

Version 0.1.0, first public release of the configuration. It has not been tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop, and it is not listed in any plugin store, marketplace or connector directory. Feedback and test reports are welcome through GitHub issues (never include credentials).

Vendor documentation:

- [About MCP Server for Splunk platform](https://help.splunk.com/en/?resourceId=concept-f9907ee0-1798-4a1b-8b9a-51ef3087b005)
- [Connecting to the MCP Server and settings](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/1.3/connecting-to-the-mcp-server-and-settings)
- [Manage encrypted tokens for Splunk MCP Server](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/2.1/set-up-and-connect-to-splunk-mcp-server/manage-encrypted-tokens-for-splunk-mcp-server)
- [MCP Server tools](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/2.2/use-and-manage-mcp-server-tools/mcp-server-tools)
- [Run long-running searches with Splunk MCP Server](https://help.splunk.com/en/splunk-cloud-platform/mcp-server-for-splunk-platform/2.2/use-and-manage-mcp-server-tools/run-long-running-searches-with-splunk-mcp-server)

Client documentation:

- [Claude Code plugins reference](https://code.claude.com/docs/en/plugins-reference)
- [Claude custom connectors using remote MCP](https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp)
- [Grok Build plugins](https://docs.grok.com/build/agents-window/plugins)
- [Grok Bot apps and custom connectors](https://docs.grok.com/grok-bot/computer-and-apps)
- [Grok connectors](https://docs.grok.com/grok/connectors)

## Privacy

This repository stores no personal data, credentials, or telemetry. Endpoint URLs and tokens are entered in the client and stored by that client. See [SECURITY.md](SECURITY.md) for secret handling, least privilege, and how to report a vulnerability.

## License

[MIT](LICENSE), covering the plugin configuration and documentation in this repository only. See [NOTICE](NOTICE): the license grants no rights to any third-party software, service, name or trademark.

## Trademarks and affiliation

This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc. Splunk, Splunk Enterprise, Splunk Cloud Platform and Splunk Observability Cloud are trademarks or registered trademarks of Splunk LLC in the United States and other countries. Cisco and Meraki are trademarks or registered trademarks of Cisco Systems, Inc. and/or its affiliates. Grok is a trademark of its owner. Claude, Claude Code and Anthropic are trademarks of Anthropic, PBC. All other names are the property of their respective owners and are used here only to identify the products this plugin works with.
