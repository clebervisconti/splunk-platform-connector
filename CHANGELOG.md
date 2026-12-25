# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-24

### Added

- Plugin manifest `.cursor-plugin/plugin.json` for `splunk-platform` with a `variables` schema (`SPLUNK_MCP_URL`, `SPLUNK_MCP_TOKEN`).
- `mcp.json` remote MCP server entry for `${SPLUNK_MCP_URL}` (your own deployment) with credentials as `${VAR}` placeholders.
- `splunk-platform-safe-queries` skill for read-only, bounded use and prompt-injection awareness.
- Neutral logo with no vendor marks.
- Optional `examples/mcp.cloudflare-access.json` for endpoints behind Cloudflare Access.
- README, install and usage guides, architecture diagram (SVG, PNG and Mermaid), security policy.
- GitHub Actions workflow: JSON validation, `${VAR}` declaration check, hygiene check and gitleaks secret scan.
- Claude Code support: `.claude-plugin/plugin.json` (same name, version, author, license and unofficial description as the Grok manifest) with `userConfig` options `splunk_mcp_url` and `splunk_mcp_token` (marked `"sensitive": true`), and `.mcp.json` with `"type": "http"` and `${user_config.KEY}` placeholders. Both plugin formats coexist at the repository root and share `skills/` and the logo.
- Optional `examples/claude.mcp.cloudflare-access.json` (Claude Code variant for endpoints behind Cloudflare Access).
- Client matrix and separate install and configuration steps for Grok Bot, Grok Build, Grok, Claude Code and Claude.ai / Claude Desktop custom connectors, including the header limits of custom connectors (the Cloudflare Access headers are not claimed to work there).
- Architecture diagram shows both plugin formats and the custom connector route.
- Validator checks for the Claude manifest and `.mcp.json`: JSON parsing, documented `userConfig` keys, every `${user_config.KEY}` declared and used, secrets marked sensitive with no default, no literal credentials, same name and version as the Grok manifest.
- Tool reference for the 23 tools exposed by a live MCP Server for Splunk platform on Splunk Enterprise 10.6, grouped by area, with one-line descriptions and read/query/action labels. `splunk_cancel_query` is marked as an action because it stops a search job and deletes its results.
- Workflow skills `splunk-platform-investigate-errors`, `splunk-platform-review-alerts` and `splunk-platform-data-health`, using only those 23 tools.
- Separate install, configuration and troubleshooting notes for Grok Bot, Grok Build, Grok, Claude Code, and Claude.ai / Claude Desktop custom connectors.
- `docs/REVIEW-grok-build.md`: review of the Claude Code baseline on `main`.

### Changed

- README and USAGE tool tables no longer list preview or assistant tools that are absent from the live 23-tool server. Other versions or apps may expose more tools; agents should use the tool list the server returns.
- Safety skill now discovers sourcetypes with `splunk_get_sourcetypes`, describes the async submit/results/cancel flow, and treats timeout and row limits as administrator settings.
- Splunk MCP Server menu names now use **Setting**, matching current vendor docs.
- Validator now checks every `skills/*/SKILL.md` for `name` and `description` frontmatter, checks that README and USAGE list the 23 live tools, and checks that those docs do not list removed tool names as available tools.
- Architecture diagram skill label updated; `docs/architecture.png` re-rendered from the SVG.

### Notes

- Unofficial; not affiliated with or endorsed by Splunk LLC or Cisco Systems, Inc.
- Not yet tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai or Claude Desktop, and not listed in any plugin store, marketplace or connector directory.
