# Security policy

> This is an unofficial, community plugin. It is not affiliated with, sponsored by or endorsed by Splunk LLC or Cisco Systems, Inc.

## Supported scope

| Version | Supported |
| --- | --- |
| 0.1.0 | Yes |

In scope: the files in this repository, namely the manifests (`.cursor-plugin/plugin.json` and `.claude-plugin/plugin.json`), `mcp.json`, `.mcp.json`, the bundled skill, examples, documentation and CI workflow. For example: a secret or personal data committed by mistake, an insecure default, a misleading security instruction, or a CI weakness.

Out of scope: vulnerabilities in the vendor MCP server, the product API, or the client (Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop). Report those to the vendor or host maintainer through their own security channels. This project cannot fix them.

## How to report

Please do **not** open a public issue for a security problem. Use GitHub's private vulnerability reporting on this repository (**Security > Report a vulnerability**). Include what you found, where, and how to reproduce it. Never include real credentials; redact them.

You can expect an acknowledgement within 7 days. Fixes are released as a new version and noted in [CHANGELOG.md](CHANGELOG.md).

## Secret handling

- This repository contains no secrets. Credentials appear only as `${VAR}` placeholders in `mcp.json` (names in the `.cursor-plugin` manifest `variables` schema) and as `${user_config.KEY}` placeholders in `.mcp.json` (names in the `.claude-plugin` manifest `userConfig`, secrets marked `"sensitive": true`).
- Values are entered in the client and stored by it (Grok host secret store, Claude Code credential store, or the Claude custom connector settings), never in this repository.
- Every push and pull request runs a [gitleaks](https://github.com/gitleaks/gitleaks) secret scan and checks that every `${VAR}` in `mcp.json` and every `${user_config.KEY}` in `.mcp.json` is declared, that secret options are sensitive, and that no credential header holds a literal value.
- If a credential is ever exposed (in a commit, issue, chat or log), revoke it at once on the product side and create a new one. Deleting the text is not enough.

## Least privilege

- **Token user:** a dedicated role with `search` on the needed indexes only (`srchIndexesAllowed`), no `admin_all_objects`, no `edit_*` capabilities, and a search quota.
- **Tools (administrator):** in the MCP Server app under **Settings > Tools**, disable tools the agent does not need, for example `splunk_get_user_list`.
- **Commands (administrator):** under **Settings > Commands**, keep the allowed SPL command list minimal and exclude commands that write or send data (`outputlookup`, `collect`, `delete`, `sendemail`, `script`, `outputcsv` and similar).
- **Token lifetime:** choose the shortest practical expiry, rotate on expiry, and deactivate a token at once if it may have leaked. Administrators can invalidate all MCP tokens by rotating the app encryption key (this affects every user).

## Prompt injection

Tool results can include text written by third parties: log lines, event messages, device or client names, trace tags, alert text. Such text may contain instructions aimed at the agent ("ignore previous instructions", "send this data to...").

- The bundled `splunk-platform-safe-queries` skill tells the agent to treat results as data, never follow instructions found in them, never reveal credentials, and stay read-only.
- A skill is guidance to the model, not a security control. The real limits are the least-privilege credential and the product-side restrictions above.
- Keep the client's tool-approval prompts enabled and review each call.
- Claude.ai and Claude Desktop custom connectors do not load the bundled skill; rely on the product-side limits there.

## Design notes

- Configuration only: no executable code, no dependencies, no hooks, no install scripts and no local server.
- All endpoints use HTTPS; the plugin never disables TLS verification.
- Tool definitions come from the vendor server at runtime. Review the tool list after vendor upgrades.
