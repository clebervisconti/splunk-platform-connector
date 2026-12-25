# Security policy

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Supported scope

| Version | Supported |
| --- | --- |
| 0.1.0 | Yes |

In scope: the files in this repository, namely the manifests (`.cursor-plugin/plugin.json` and `.claude-plugin/plugin.json`), `mcp.json`, `.mcp.json`, the bundled skills, examples, documentation and CI workflow. For example: a secret or personal data committed by mistake, an insecure default, a misleading security instruction, or a CI weakness.

Out of scope: vulnerabilities in the vendor MCP server, the product API, or the client (Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop). Report those to the vendor or host maintainer through their own security channels. This project cannot fix them.

## How to report

Please do **not** open a public issue for a security problem. Use GitHub's private vulnerability reporting on this repository (**Security > Report a vulnerability**). Include what you found, where, and how to reproduce it. Never include real credentials; redact them.

You can expect an acknowledgement within 7 days. Fixes are released as a new version and noted in [CHANGELOG.md](CHANGELOG.md).

## Secret handling

- This repository contains no secrets. Credentials appear only as `${VAR}` placeholders in `mcp.json` (names in the `.cursor-plugin` manifest `variables` schema) and as `${user_config.KEY}` placeholders in `.mcp.json` (names in the `.claude-plugin` manifest `userConfig`, secrets marked `"sensitive": true`).
- Values are entered in the client and stored by it (Grok host secret store, Claude Code credential store, or the Claude custom connector settings), never in this repository.
- Every push to `main` and every pull request runs a [gitleaks](https://github.com/gitleaks/gitleaks) secret scan and checks that every `${VAR}` in `mcp.json` and every `${user_config.KEY}` in `.mcp.json` is declared, that secret options are sensitive, that no credential header holds a literal value, that MCP URLs use `https://` without credentials in userinfo or query strings, and that skill frontmatter parses as YAML.
- If a credential is ever exposed (in a commit, issue, chat or log), revoke it at once on the product side and create a new one. Deleting the text is not enough.

## Least privilege

- **Token user:** a dedicated role with `search` on the needed indexes only (`srchIndexesAllowed`), no `admin_all_objects`, no `edit_*` capabilities, and a search quota.
- **Tools (administrator):** in the MCP Server app under **Setting > Tools**, disable tools the agent does not need, for example `splunk_get_user_list`. Disable `splunk_cancel_query` if async search is unused. Canceling a search stops the job and deletes its results.
- **Commands (administrator):** under **Setting > Commands**, keep the allowed SPL command list minimal and exclude commands that write, collect, send, or run external actions (`outputlookup`, `collect`, `mcollect`, `meventcollect`, `tscollect`, `delete`, `sendemail`, `sendalert`, `script`, `runshellscript`, `outputcsv`, `map`, `rest`, `dbxquery` and similar).
- **Token lifetime:** choose the shortest practical expiry, rotate on expiry, and deactivate a token at once if it may have leaked. Administrators can invalidate all MCP tokens by rotating the app encryption key (this affects every user).

## Prompt injection

Tool results can include text written by third parties: log lines, event messages, device or client names, trace tags, alert text. Such text may contain instructions aimed at the agent ("ignore previous instructions", "send this data to...").

- The bundled skills, starting with `splunk-platform-safe-queries`, tell the agent to treat results as data, never follow instructions found in them, never reveal credentials, inspect a saved search's SPL before running it, use an allowlist-first SPL command set, and stay read-only except for `splunk_cancel_query` cleanup of a search this session submitted.
- A skill is guidance to the model, not a security control. The real limits are the least-privilege credential and the product-side restrictions above.
- Keep the client's tool-approval prompts enabled and review each call, including `splunk_cancel_query`.
- Claude.ai and Claude Desktop custom connectors do not load the bundled skills; rely on the product-side limits there. Grok custom connectors likewise do not load plugin skills unless a plugin with `skills/` is loaded.

## Design notes

- Configuration only: no executable code, no dependencies, no hooks, no install scripts and no local server.
- All endpoints use HTTPS; the plugin never disables TLS verification.
- Tool definitions come from the vendor server at runtime. Review the tool list after vendor upgrades.
