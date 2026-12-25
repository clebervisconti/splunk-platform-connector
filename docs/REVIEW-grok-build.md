# Review of the Claude Code baseline (main at d4e40de)

This review covers the repository as it stood on `main` after the initial commit, before Grok Build continued the work. It records defects, consistency gaps, and what this pull request changes. Working configuration was left in place.

Scope: both plugin formats, MCP configs, docs, skills, CI, architecture diagram, and public-repo hygiene.

## Summary

The plugin configuration itself is in good shape. Both manifests parse, names and versions match, placeholders are declared, the Claude token option is marked sensitive, and no literal credentials are present. The existing validator passes on that baseline.

The main defects are in the **tool reference**, **skill coverage**, and a few **docs claims**:

- README and USAGE list a stale, incomplete tool set, including `find_data_source` and `saia_*`.
- Only one safety skill is shipped; there are no workflow skills for investigation, alerts, or data health.
- Install docs group Grok Bot, Grok Build, and Grok, and say no public Grok plugin documentation was verified. Public docs now exist for Grok Build, Grok Bot custom connectors, and Grok custom connectors.
- Splunk MCP Server 2.2 menus use **Setting** (singular). The baseline docs say **Settings**.
- The safety skill still describes `splunk_get_metadata` as the sourcetype discovery path and hard-codes older guardrail numbers.

## Findings by severity

### High

1. **Stale tool tables in `README.md` and `docs/USAGE.md`.**  
   A live MCP Server for Splunk platform on Splunk Enterprise 10.6 exposes 23 `splunk_*` tools. The baseline tables omit most of them, including async search (`splunk_submit_query`, `splunk_get_query_results`, `splunk_cancel_query`), sourcetypes, and the later alert tools. They also list `find_data_source` and `saia_*` as available tools. Those names are not on the live 23-tool list (`find_data_source` is now documented by the vendor as `saia_find_data_source` when that app is present).  
   **Fixed in this PR:** tables rewritten to the 23 live tools, grouped by area, with one-line descriptions and read/query/action labels. `splunk_cancel_query` is marked as an action because it stops a search job and deletes its results.

2. **No workflow skills.**  
   Comparable connector plugins ship task skills, not only a safety skill. The baseline has only `splunk-platform-safe-queries`.  
   **Fixed in this PR:** added investigate-errors, review-alerts, and data-health skills that use only the 23 tools, and linked every skill from the README.

### Medium

3. **Install docs under-specify clients and over-claim missing documentation.**  
   Grok Bot, Grok Build, and Grok share one install block. The docs say no public Grok documentation for installing plugins was verified. That was already incomplete for this review: Grok Build documents `.cursor-plugin` plugins, local plugin folders, and Plugins → Configure for variables; Grok Bot documents Connect apps and custom connectors with optional HTTP headers; Grok documents custom MCP connectors at grok.com/connectors. Grok custom-connector header names are still not confirmed on that page.  
   **Fixed in this PR:** separate install, configuration, and troubleshooting sections per client. Verified menu names are used only where public docs confirm them. Unverified paths are labeled as unverified.

4. **Splunk app menu names do not match current vendor docs.**  
   Baseline text uses **Settings > Encrypted Tokens**, **Settings > Tools**, and **Settings > Commands**. Splunk MCP Server 2.2 documents **Setting > Encrypted Tokens**, **Setting > Tools**, **Setting > Commands**, and **Setting > Server**.  
   **Fixed in this PR.**

5. **Safety skill is behind the current tool set.**  
   It tells the agent to discover with indexes and metadata, does not mention `splunk_get_sourcetypes`, does not describe the async submit/results/cancel flow, and states a 1 minute / 1000 event guardrail as if it were universal. MCP Server 2.2 makes timeout and row limits administrator settings.  
   **Fixed in this PR** with a focused update to that skill. The rest of the skill was kept.

6. **Validator does not check the tool reference or require `skills/*/SKILL.md`.**  
   It already checks every `SKILL.md` for `name` and `description`, which is useful, but it would not have caught the stale tool tables.  
   **Fixed in this PR:** explicit `skills/*/SKILL.md` frontmatter check, a check that README and USAGE do not list `find_data_source` or `saia_*` as available tools, and a check that the 23 live tool names appear in those two files.

7. **`splunk_cancel_query` is an action, not a read.**  
   Vendor docs say canceling a submitted search deletes its results. Least-privilege notes should mention disabling that tool when async search is unused.  
   **Fixed in this PR.**

### Low

8. **Guardrail numbers in troubleshooting and the safety skill.**  
   Older MCP Server docs described a 1 minute / 1000 event `splunk_run_query` guardrail. Version 2.2 documents administrator timeout and row-limit settings, and a higher default row limit. The live Enterprise 10.6 deployment’s exact MCP app limits were not re-measured in this environment.  
   **Fixed in this PR** by describing administrator-configured limits instead of a single hard-coded pair of numbers.

9. **Singular “bundled skill” wording.**  
   README, USAGE, INSTALL, SECURITY, and the architecture diagram refer to one skill. After this PR there are four.  
   **Fixed in this PR**, including a small architecture SVG label change and a re-rendered PNG.

10. **CI action pins use version tags, not commit SHAs.**  
    `actions/checkout@v4.2.2` is a version tag. Tag pins are common and the workflow already sets `permissions: contents: read` and `persist-credentials: false`. SHA pinning would be stricter.  
    **Left unchanged:** not a functional defect, and rewriting the working workflow was out of scope.

11. **Grok manifest does not mark `SPLUNK_MCP_TOKEN` with a secret flag.**  
    The Grok Build variables schema documented for this format does not include a `sensitive` field. The Claude `userConfig` token **is** marked `"sensitive": true`.  
    **Left unchanged.**

12. **Claude Code Git install command.**  
    `/plugin install clebervisconti/splunk-platform-connector` matches current Claude Code docs for installing from a GitHub `owner/repo` address on recent versions. `--plugin-dir` remains the local path.  
    **Left unchanged**, with the existing note that Git install needs a recent Claude Code version.

### Informational / remaining

13. **In-app testing is still unverified.**  
    The baseline correctly says the plugin has not been tested inside Grok Bot, Grok Build, Grok, Claude Code, Claude.ai, or Claude Desktop, and is not listed in a plugin store. This PR does not claim otherwise.

14. **Claude custom connectors and Cloudflare Access headers.**  
    Anthropic documents standard header names and custom-header approval. `CF-Access-Client-Id` and `CF-Access-Client-Secret` remain unconfirmed for Claude custom connectors. The baseline note is accurate and is kept.

15. **Grok (grok.com) custom connector authentication.**  
    Public docs describe adding a custom MCP URL and completing “any required authentication.” They do not confirm that a static `Authorization: Bearer` header can be set. That remains unverified.

16. **Live MCP tool discovery in this environment failed.**  
    The 23-tool list used here is the list supplied for the live Splunk Enterprise 10.6 MCP Server, cross-checked against vendor tool docs. Other app versions or extra apps may expose more tools; agents should use the tool list the server returns.

17. **Repository visibility.**  
    The GitHub repository is private. This PR does not change visibility.

## Manifests and MCP configs (baseline)

| Check | Result |
| --- | --- |
| `.cursor-plugin/plugin.json`, `mcp.json`, `.claude-plugin/plugin.json`, `.mcp.json` parse as JSON | Pass |
| Name `splunk-platform` and version `0.1.0` match across both manifests | Pass |
| `${SPLUNK_MCP_URL}` and `${SPLUNK_MCP_TOKEN}` declared and used in the Grok format | Pass |
| `${user_config.splunk_mcp_url}` and `${user_config.splunk_mcp_token}` declared and used in the Claude format | Pass |
| Claude token option marked `"sensitive": true` with no default | Pass |
| Credential headers are placeholders only; no bearer or API-key literals found | Pass |
| Formats do not mix `${VAR}` and `${user_config.KEY}` | Pass |
| Claude `.mcp.json` sets `"type": "http"` | Pass |
| Optional Cloudflare Access examples use placeholders only | Pass |

No configuration defects were found in these four files. They were not rewritten.

## Docs consistency (baseline)

- README, INSTALL, USAGE, SECURITY, and CHANGELOG agree on version 0.1.0, unofficial status, both plugin formats, and the two required settings.
- INSTALL and README repeat the same client matrix and Cloudflare Access limits.
- USAGE and README share the same stale tool table, so they were consistently wrong rather than divergent.
- CHANGELOG describes the initial release accurately for what was shipped, including the stale implication that the tool list lived only on the vendor server. It did not list the 23 tools.
- Example host `splunk.example.com` is a documentation placeholder, not a private hostname.

## CI and validator (baseline)

`python3 .github/scripts/validate.py` passed on the baseline. It checks JSON parsing, Grok and Claude placeholder declaration, sensitive Claude secrets, literal credentials, manifest paths, skill frontmatter, and hygiene patterns for publisher placeholders, home paths, iCloud paths, and email addresses.

Gaps on the baseline:

- No check that docs list the live tools, or that they do not list `find_data_source` / `saia_*`.
- Hygiene does not look for private hostnames or local usernames beyond home-path patterns.
- The workflow runs gitleaks in CI via a pinned container image. gitleaks was not preinstalled in this review environment.

## Architecture diagram (baseline)

`docs/architecture.svg` and `docs/architecture.png` match the documented flow: user, Grok or Claude Code host, two plugin formats, HTTPS to the official MCP Server app, product API, untrusted tool results, and the Claude custom-connector route. The diagram still said “safe-queries skill,” which was accurate for the baseline and incomplete after workflow skills were added.

## Security and hygiene (baseline)

- No personal emails, local usernames, home paths, homelab hostnames, or real tokens were found in the tree.
- Git history for the initial commit uses the publisher’s GitHub noreply address.
- Credentials appear only as placeholders.
- The safety skill already treats tool output as untrusted data and forbids printing tokens.
- Prompt-injection guidance is present; it needed to be repeated in the new workflow skills.

## What this PR changes versus what remains

**Changed:** tool tables, workflow skills, safety-skill accuracy, per-client install/configure/troubleshoot docs, Splunk **Setting** menu names, validator coverage, CHANGELOG notes, SECURITY wording for `splunk_cancel_query` and multiple skills, architecture skill label and PNG.

**Unchanged on purpose:** both plugin manifests, both default MCP files, Cloudflare Access examples, license, logo, CI workflow pins.

**Still unverified:** in-app behavior on every listed client; Grok.com custom-connector support for a static Authorization header; Claude custom-connector support for Cloudflare Access headers; exact timeout and row-limit values on the live MCP app; whether upgraded MCP installs have the async search tools enabled.
