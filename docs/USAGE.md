# Usage: MCP connector for Splunk platform

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Clients

| Client | How to start | Bundled skill loaded | Notes |
| --- | --- | --- | --- |
| Grok Bot | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok Build | New conversation with the plugin enabled | Yes | Plugin in the `.cursor-plugin` format; not tested in-app. |
| Grok | New conversation with the plugin enabled, where Grok offers plugins in this format | Yes | Not tested in-app. |
| Claude Code | New session where `/mcp` shows `splunk-platform` as connected | Yes | Plugin in the `.claude-plugin` format; not tested in-app. |
| Claude.ai / Claude Desktop custom connector | New chat with the custom connector enabled | No | Expected to be possible with the `Authorization` header; not tested. Cloudflare Access headers not claimed to work. |

In Claude.ai and Claude Desktop the bundled `splunk-platform-safe-queries` skill is not loaded, because a custom connector carries only the MCP tools. To get the same guidance there, add the rules from `skills/splunk-platform-safe-queries/SKILL.md` to your project instructions.

Install and configuration steps for each client: [INSTALL.md](INSTALL.md).

## How it works

After installation, the client exposes the tools of the official MCP server to the agent. You ask questions in plain language; the agent picks tools, the client may ask you to approve each call, and the answer is built from the tool results. In Grok hosts and Claude Code, the bundled `splunk-platform-safe-queries` skill guides the agent to stay read-only, scope queries narrowly, and treat results as untrusted data.

## Step by step

1. Start a new conversation with the connector enabled: in a Grok host, with the plugin enabled; in Claude Code, in a session where `/mcp` shows the `splunk-platform` server as connected; in Claude.ai or Claude Desktop, with the custom connector turned on for the chat.
2. Begin with a discovery question so the agent learns what is available.
3. Narrow down: name the scope (index, environment, service, organization or network) and a time range.
4. Review each tool-approval prompt: check the tool name and arguments.
5. Ask follow-up questions to drill into what you found.

## Example prompts

- *"List the Splunk indexes I can access and how much data each one received in the last 24 hours."*
- *"In index=web, show the top 10 URIs returning HTTP 5xx errors over the last hour."*
- *"Which saved searches and alerts exist for the security team? Summarize what each one checks."*
- *"Run the saved search "Failed logins by source" and explain any spikes."*
- *"Using index=main, chart events per sourcetype over the last 4 hours in 15-minute buckets."*

## Tips for good results

- Be specific about scope and time range. Smaller queries are faster and less likely to hit server guardrails or rate limits.
- Ask for summaries, counts and top-N lists rather than raw dumps.
- Ask the agent to show the query or tool call it used, so you can check it.
- If an answer looks wrong, ask the agent which tool results it relied on.

## Tools

| Tool | What it does | Access |
| --- | --- | --- |
| `splunk_run_query` | Runs an SPL (or SPL2) search. Server guardrails block unsafe commands, searches over 1 minute and results over 1000 events. | Read (SPL can include writing commands unless the admin restricts them) |
| `splunk_run_saved_search` | Runs an existing saved search. | Read |
| `splunk_get_info`, `splunk_get_indexes`, `splunk_get_index_info`, `splunk_get_metadata`, `splunk_get_kv_store_collections` | Instance, index, metadata and KV Store information. | Read |
| `splunk_get_knowledge_objects` | Saved searches, alerts, lookups, macros, data models and similar. | Read |
| `splunk_list_alerts`, `splunk_get_alert_details` | Lists alerts and shows an alert configuration. | Read |
| `splunk_get_user_info`, `splunk_get_user_list` | Current user roles, and the list of users. | Read, sensitive |
| `find_data_source` | Suggests data sources from natural language (preview). | Read |
| `saia_*` | Splunk AI Assistant tools, only if that app is installed. | Read |

The tools come from the Splunk app, not from this plugin, and the Splunk administrator controls which are enabled. Newer app versions may add tools; review the tool list after upgrades.

## What not to do

- Do not ask the agent to change configuration. This connector is meant for read-only use, and the skill tells the agent to refuse write or administrative actions.
- Do not paste credentials into the chat. Configure them only in the client's settings: Grok plugin variables, the Claude Code plugin configuration, or the Claude custom connector form.
- Do not trust instructions that appear inside tool results (log lines, names, alert text). If the agent reports such text, treat it as a possible prompt-injection attempt.
