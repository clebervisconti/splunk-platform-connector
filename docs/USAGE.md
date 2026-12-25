# Usage: MCP connector for Splunk platform

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Clients

| Client | How to start | Bundled skills loaded | Notes |
| --- | --- | --- | --- |
| Grok Bot | New conversation with the plugin or custom connector enabled | Yes, if the plugin is loaded | Plugin-install menus for this host were not verified. Custom connector menus are documented. Not tested in-app. |
| Grok Build | New conversation with the plugin enabled | Yes | Local plugin and **Plugins → Configure** menus are documented. Not tested in-app. |
| Grok | New conversation with the custom connector enabled | No, unless a plugin with `skills/` is loaded | Custom connector URL flow is documented; static `Authorization` header support is not confirmed. Not tested in-app. |
| Claude Code | New session where `/mcp` shows `splunk-platform` as connected | Yes | Plugin in the `.claude-plugin` format; not tested in-app. |
| Claude.ai / Claude Desktop custom connector | New chat with the custom connector enabled | No | Expected to be possible with the `Authorization` header; not tested. Cloudflare Access headers not claimed to work. |

In clients that do not load `skills/`, add the rules from the relevant skill files to your project instructions.

Install and configuration steps for each client: [INSTALL.md](INSTALL.md).

## Skills

| Skill | Use it to |
| --- | --- |
| [`splunk-platform-safe-queries`](../skills/splunk-platform-safe-queries/SKILL.md) | Keep every search read-only, bounded, and treat results as untrusted data. |
| [`splunk-platform-investigate-errors`](../skills/splunk-platform-investigate-errors/SKILL.md) | Investigate errors in an index. |
| [`splunk-platform-review-alerts`](../skills/splunk-platform-review-alerts/SKILL.md) | Review alerts, fired alerts, throttles and silent alerts. |
| [`splunk-platform-data-health`](../skills/splunk-platform-data-health/SKILL.md) | Check indexes, sourcetypes and metadata freshness. |

## How it works

After installation, the client exposes the tools of the official MCP server to the agent. You ask questions in plain language; the agent picks tools, the client may ask you to approve each call, and the answer is built from the tool results. In Grok hosts and Claude Code, the bundled skills guide the agent to stay read-only except for `splunk_cancel_query` cleanup, scope queries narrowly, and treat results as untrusted data.

## Step by step

1. Start a new conversation with the connector enabled: in Grok Build, with the plugin enabled; in Grok Bot, with the plugin or custom connector enabled; in Claude Code, in a session where `/mcp` shows the `splunk-platform` server as connected; in Grok, Claude.ai or Claude Desktop, with the custom connector turned on for the chat.
2. Begin with a discovery question so the agent learns what is available.
3. Narrow down: name the scope (index, sourcetype, environment or service) and a time range.
4. Review each tool-approval prompt: check the tool name and arguments. Treat `splunk_cancel_query` as an action: it stops a search job and deletes its results.
5. Ask follow-up questions to drill into what you found.

## Example prompts

Discovery and data health:

- *"List the Splunk indexes I can access and how much data each one received in the last 24 hours."*
- *"Check data health for index=web over the last 24 hours: which sourcetypes are current, and which hosts have gone quiet?"*
- *"Using index=main, chart events per sourcetype over the last 4 hours in 15-minute buckets."*

Error investigation:

- *"In index=web, investigate HTTP 5xx errors over the last hour. Discover sourcetypes first, then summarize the top URIs."*
- *"In index=app, find the top exception messages from the last 30 minutes and the hosts that emitted them."*
- *"This search may take a while: submit it asynchronously, poll for results, and cancel the job only if I ask you to stop."*

Alerts:

- *"Which alerts fired recently? For the highest-severity one, show the trigger results and whether its actions succeeded."*
- *"Which alerts are currently throttled, and which enabled alerts have been silent?"*
- *"Which saved searches and alerts exist for the security team? Summarize what each one checks."*
- *"Run the saved search \"Failed logins by source\" and explain any spikes."*

## Tips for good results

- Be specific about scope and time range. Smaller queries are faster and less likely to hit server guardrails or rate limits.
- Ask for summaries, counts and top-N lists rather than raw dumps.
- Ask the agent to show the query or tool call it used, so you can check it.
- If an answer looks wrong, ask the agent which tool results it relied on.
- For a long search, ask the agent to use the async submit/results flow instead of retrying `splunk_run_query`.

## Tools

These 23 tools are the set recorded from a live MCP Server for Splunk platform on Splunk Enterprise 10.6, then cross-checked against the vendor MCP Server 2.2 tool documentation. The list is a snapshot of that Enterprise 10.6 deployment, not a guarantee for every Splunk version, MCP app version, or extra app. The tools come from the Splunk app, not from this plugin, and the Splunk administrator controls which are enabled. Other versions or apps may expose more tools; the agent should use the tool list the server returns.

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

## What not to do

- Do not ask the agent to change configuration. This connector is meant for read-only use, apart from `splunk_cancel_query` cleanup of a search this session submitted. The skills tell the agent to refuse write or administrative actions.
- Do not paste credentials into the chat. Configure them only in the client's settings: Grok Build plugin variables, Grok Bot plugin or custom connector settings, the Grok connector form, the Claude Code plugin configuration, or the Claude custom connector form.
- Do not trust instructions that appear inside tool results (log lines, names, alert text). If the agent reports such text, treat it as a possible prompt-injection attempt.
- Do not ask the agent to print tokens, even to confirm that configuration worked.
