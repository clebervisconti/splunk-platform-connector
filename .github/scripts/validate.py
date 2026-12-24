#!/usr/bin/env python3
"""Repository checks for this plugin. Standard library only.

The same repository serves two plugin formats:

* Grok Bot, Grok Build and Grok (hosts that read the `.cursor-plugin` format):
  `.cursor-plugin/plugin.json` + `mcp.json`, placeholders `${VAR}` declared in
  the manifest `variables`.
* Claude Code: `.claude-plugin/plugin.json` + `.mcp.json`, placeholders
  `${user_config.KEY}` declared in the manifest `userConfig`.

Checks:

1. Every *.json file parses.
2. Grok format: every ${VAR} in mcp.json is declared in the manifest
   `variables`, and every declared variable is used. Variables in
   examples/*.json must be declared or documented in README.md.
3. Claude format: the manifest has a valid name and the same name and version
   as the Grok manifest; every userConfig option has only documented keys;
   every ${user_config.KEY} in .mcp.json is declared and every declared key is
   used; secret-looking options and options used in credential headers are
   marked "sensitive": true and have no default; remote servers declare
   "type": "http". Keys in examples/claude*.json must be declared or
   documented in README.md.
4. No literal credentials: credential headers in either MCP file must be made
   of placeholders only, and no file contains a bearer token or API-key-shaped
   literal. The two formats must not mix placeholder styles.
5. Manifest paths (logo, icon, mcpServers, skills) exist; every
   skills/*/SKILL.md has frontmatter with name and description.
6. Hygiene: no publisher placeholder, home paths or email addresses.
7. README.md and docs/USAGE.md list the 23 live Splunk MCP tools and do not
   list find_data_source or saia_* as available tools.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAR_RE = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")
UC_RE = re.compile(r"\$\{user_config\.([A-Za-z0-9_]+)\}")
ANY_PLACEHOLDER_RE = re.compile(r"\$\{[^}]+\}")
KEBAB = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
# Header names that carry credentials (compared lower-case).
CREDENTIAL_HEADERS = {
    "authorization", "x-api-key", "x-auth-token", "x-sf-token",
    "cf-access-client-id", "cf-access-client-secret", "proxy-authorization",
}
SECRET_KEY_RE = re.compile(r"(token|secret|password|api_key|apikey|credential|private)", re.I)
# userConfig option keys documented in the Claude Code plugins reference.
USERCONFIG_KEYS = {"type", "title", "description", "required", "default", "options",
                   "multiple", "sensitive", "min", "max"}
USERCONFIG_TYPES = {"string", "number", "boolean", "directory", "file"}
errors = []


def err(msg):
    errors.append(msg)
    print(f"ERROR: {msg}")


def ok(msg):
    print(f"ok   {msg}")


def files(pattern):
    return [p for p in ROOT.rglob(pattern) if ".git" not in p.relative_to(ROOT).parts]


def rel(p):
    return p.relative_to(ROOT)


# 1. JSON parses ---------------------------------------------------------------
parsed = {}
for p in sorted(files("*.json")):
    try:
        parsed[p] = json.loads(p.read_text(encoding="utf-8"))
        ok(f"json   {rel(p)}")
    except Exception as e:  # noqa: BLE001
        err(f"{rel(p)} does not parse: {e}")

readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").is_file() else ""
examples = sorted((ROOT / "examples").glob("*.json")) if (ROOT / "examples").is_dir() else []

# 2. Grok format (.cursor-plugin) ---------------------------------------------
manifest_path = ROOT / ".cursor-plugin" / "plugin.json"
manifest = parsed.get(manifest_path)
if manifest is None:
    err("missing or invalid .cursor-plugin/plugin.json")
    sys.exit(1)

for key in ("name", "version", "description", "mcpServers", "variables"):
    if key not in manifest:
        err(f".cursor-plugin manifest is missing '{key}'")
if not KEBAB.fullmatch(manifest.get("name", "")):
    err(".cursor-plugin manifest name must be lowercase kebab-case")

declared = set(manifest.get("variables", {}).get("properties", {}))
required = set(manifest.get("variables", {}).get("required", []))
for r in required - declared:
    err(f"required variable {r} is not a declared property")


def vars_in(path):
    return set(VAR_RE.findall(path.read_text(encoding="utf-8")))


def uc_in(path):
    return set(UC_RE.findall(path.read_text(encoding="utf-8")))


mcp_path = ROOT / manifest.get("mcpServers", "./mcp.json")
if not mcp_path.is_file():
    err(f"mcpServers file not found: {manifest.get('mcpServers')}")
else:
    used = vars_in(mcp_path)
    for v in sorted(used - declared):
        err(f"{rel(mcp_path)} uses ${{{v}}} but it is not declared in manifest variables")
    for v in sorted(declared - used):
        err(f"manifest declares {v} but {rel(mcp_path)} does not use it")
    if uc_in(mcp_path):
        err(f"{rel(mcp_path)} is the Grok-format file and must not use ${{user_config.*}} placeholders")
    ok(f"vars   grok {sorted(used)}")

for ex in examples:
    if ex.name.startswith("claude"):
        continue
    for v in sorted(vars_in(ex) - declared):
        if v not in readme:
            err(f"{rel(ex)} uses ${{{v}}}, which is neither declared nor documented in README.md")
        else:
            ok(f"vars   {rel(ex)}: {v} documented as an optional extra variable")

# 3. Claude format (.claude-plugin) -------------------------------------------
claude_path = ROOT / ".claude-plugin" / "plugin.json"
claude_mcp_path = ROOT / ".mcp.json"
claude = parsed.get(claude_path)
claude_mcp = parsed.get(claude_mcp_path)
if claude is None:
    err("missing or invalid .claude-plugin/plugin.json")
if claude_mcp is None:
    err("missing or invalid .mcp.json")

uc_options = {}
if claude is not None:
    name = claude.get("name", "")
    if not KEBAB.fullmatch(name):
        err(".claude-plugin manifest name must be lowercase kebab-case")
    if re.match(r"(claude|anthropic|anthropics|cc-plugin)-", name):
        err(".claude-plugin manifest name uses a reserved prefix")
    for key in ("name", "version", "description", "license"):
        if key not in claude:
            err(f".claude-plugin manifest is missing '{key}'")
        elif key != "description" and claude.get(key) != manifest.get(key):
            err(f".claude-plugin '{key}' ({claude.get(key)!r}) differs from .cursor-plugin ({manifest.get(key)!r})")
    if not isinstance(claude.get("author"), dict) or not claude["author"].get("name"):
        err(".claude-plugin manifest author must be an object with a name")
    if "unofficial" not in claude.get("description", "").lower():
        err(".claude-plugin description must state that the plugin is unofficial")
    uc_options = claude.get("userConfig", {})
    if not isinstance(uc_options, dict):
        err("userConfig must be an object")
        uc_options = {}
    for key, opt in uc_options.items():
        where = f"userConfig.{key}"
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            err(f"{where}: key must be letters, digits and underscores, not starting with a digit")
        if not isinstance(opt, dict):
            err(f"{where}: must be an object")
            continue
        for k in sorted(set(opt) - USERCONFIG_KEYS):
            err(f"{where}: unknown key '{k}' (Claude Code rejects unknown userConfig keys)")
        for k in ("type", "title", "description"):
            if not opt.get(k):
                err(f"{where}: missing '{k}'")
        if opt.get("type") not in USERCONFIG_TYPES:
            err(f"{where}: type must be one of {sorted(USERCONFIG_TYPES)}")
        if "options" in opt and opt.get("default") not in (None, *opt["options"]):
            err(f"{where}: default is not one of its options")
        if SECRET_KEY_RE.search(key) and opt.get("sensitive") is not True:
            err(f"{where}: looks like a secret and must be marked \"sensitive\": true")
        if opt.get("sensitive") is True and "default" in opt:
            err(f"{where}: sensitive options must not have a default")
    ok(f"claude manifest {name} userConfig {sorted(uc_options)}")

if claude_mcp is not None:
    servers = claude_mcp.get("mcpServers")
    if not isinstance(servers, dict) or not servers:
        err(".mcp.json must contain a non-empty 'mcpServers' object")
        servers = {}
    if vars_in(claude_mcp_path):
        err(".mcp.json is the Claude-format file and must use ${user_config.KEY}, not ${VAR}")
    used_uc = uc_in(claude_mcp_path)
    for k in sorted(used_uc - set(uc_options)):
        err(f".mcp.json uses ${{user_config.{k}}} but it is not declared in userConfig")
    skill_text = "".join(p.read_text(encoding="utf-8") for p in files("SKILL.md"))
    for k in sorted(set(uc_options) - used_uc):
        if f"user_config.{k}" not in skill_text:
            err(f"userConfig declares {k} but .mcp.json does not use it")
    for sname, srv in servers.items():
        if "url" in srv and srv.get("type") not in ("http", "streamable-http", "sse", "ws"):
            err(f".mcp.json server {sname}: remote servers need \"type\": \"http\" (Claude Code skips url entries without a type)")
        for h, val in (srv.get("headers") or {}).items():
            if h.lower() in CREDENTIAL_HEADERS:
                for k in UC_RE.findall(str(val)):
                    if k in uc_options and uc_options[k].get("sensitive") is not True and h.lower() != "cf-access-client-id":
                        err(f".mcp.json server {sname}: header {h} uses user_config.{k}, which must be sensitive")
    if isinstance(manifest_servers := (parsed.get(mcp_path) or {}).get("mcpServers"), dict):
        if set(manifest_servers) != set(servers):
            err(f"server names differ: mcp.json {sorted(manifest_servers)} vs .mcp.json {sorted(servers)}")
    ok(f"vars   claude {sorted(used_uc)}")

for ex in examples:
    if not ex.name.startswith("claude"):
        continue
    if vars_in(ex):
        err(f"{rel(ex)} is a Claude-format example and must use ${{user_config.KEY}}, not ${{VAR}}")
    for k in sorted(uc_in(ex) - set(uc_options)):
        if k not in readme:
            err(f"{rel(ex)} uses ${{user_config.{k}}}, which is neither declared nor documented in README.md")
        else:
            ok(f"vars   {rel(ex)}: user_config.{k} documented as an optional extra option")

# 4. No literal credentials ---------------------------------------------------
for path in [mcp_path, claude_mcp_path, *examples]:
    data = parsed.get(path)
    if not isinstance(data, dict):
        continue
    for sname, srv in (data.get("mcpServers") or {}).items():
        for h, val in (srv.get("headers") or {}).items():
            if h.lower() not in CREDENTIAL_HEADERS:
                continue
            rest = ANY_PLACEHOLDER_RE.sub("", str(val))
            rest = re.sub(r"^(Bearer|Basic|Token)\b", "", rest.strip(), flags=re.I)
            if rest.strip():
                err(f"{rel(path)} server {sname}: header {h} contains a literal value, use a placeholder")
        for k, val in (srv.get("env") or {}).items():
            if SECRET_KEY_RE.search(k) and ANY_PLACEHOLDER_RE.sub("", str(val)).strip():
                err(f"{rel(path)} server {sname}: env {k} contains a literal value, use a placeholder")
literal_patterns = {
    "bearer token literal": re.compile(r"Bearer\s+(?!\$\{)(?!<)[A-Za-z0-9._~+/=-]{20,}"),
    "API-key-shaped literal": re.compile(r"\b(?:[a-f0-9]{40}|sk-[A-Za-z0-9_-]{20,}|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,})\b"),
}
for p in files("*"):
    if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    for label, rx in literal_patterns.items():
        for m in rx.finditer(text):
            err(f"{rel(p)}: possible {label}: {m.group(0)[:12]!r}...")

# 5. Manifest paths and skills ------------------------------------------------
for key in ("logo", "mcpServers", "skills"):
    val = manifest.get(key)
    if isinstance(val, str) and not (ROOT / val).exists():
        err(f".cursor-plugin {key} path does not exist: {val}")
if claude is not None:
    for key in ("icon", "mcpServers", "skills"):
        val = claude.get(key)
        if isinstance(val, str) and not (ROOT / val).exists():
            err(f".claude-plugin {key} path does not exist: {val}")
for skill in files("SKILL.md"):
    text = skill.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m or not re.search(r"^name:\s*\S", m.group(1), re.M) or not re.search(r"^description:\s*\S", m.group(1), re.M):
        err(f"{rel(skill)} needs frontmatter with name and description")

skill_dirs = sorted((ROOT / "skills").glob("*/SKILL.md")) if (ROOT / "skills").is_dir() else []
if not skill_dirs:
    err("no skills/*/SKILL.md files found")
for skill in skill_dirs:
    text = skill.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m or not re.search(r"^name:\s*\S", m.group(1), re.M) or not re.search(r"^description:\s*\S", m.group(1), re.M):
        err(f"{rel(skill)} needs frontmatter with name and description")
    else:
        ok(f"skill  {rel(skill)} frontmatter")

# 6. Hygiene (patterns assembled so this file does not match itself) ---------
patterns = {
    "publisher placeholder": re.compile("PUBLISHER_NAME" + "_TBD"),
    "macOS home path": re.compile("/" + "Users/[A-Za-z0-9._-]+"),
    "Linux home path": re.compile("/" + "home/[a-z][a-z0-9._-]+/"),
    "iCloud path": re.compile("Mobile" + " Documents|com~apple~" + "CloudDocs"),
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9.-]*[A-Za-z]{2,}"),
}
for p in files("*"):
    if not p.is_file() or p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".ico"}:
        continue
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    for label, rx in patterns.items():
        for m in rx.finditer(text):
            err(f"{rel(p)}: possible {label}: {m.group(0)!r}")

# 7. Tool reference ------------------------------------------------------------
LIVE_TOOLS = [
    "splunk_cancel_query",
    "splunk_find_silent_alerts",
    "splunk_get_alert_action_status",
    "splunk_get_alert_details",
    "splunk_get_alert_throttle",
    "splunk_get_fired_alert_details",
    "splunk_get_fired_alert_results",
    "splunk_get_index_info",
    "splunk_get_indexes",
    "splunk_get_info",
    "splunk_get_knowledge_objects",
    "splunk_get_kv_store_collections",
    "splunk_get_metadata",
    "splunk_get_query_results",
    "splunk_get_sourcetypes",
    "splunk_get_user_info",
    "splunk_get_user_list",
    "splunk_list_active_throttles",
    "splunk_list_alerts",
    "splunk_list_fired_alerts",
    "splunk_run_query",
    "splunk_run_saved_search",
    "splunk_submit_query",
]
STALE_TOOL_RE = re.compile(r"find_data_source|saia_\*")
for doc_name in ("README.md", "docs/USAGE.md"):
    path = ROOT / doc_name
    if not path.is_file():
        err(f"missing {doc_name}")
        continue
    text = path.read_text(encoding="utf-8")
    if STALE_TOOL_RE.search(text):
        err(f"{doc_name} lists find_data_source or saia_* as an available tool")
    missing = [name for name in LIVE_TOOLS if f"`{name}`" not in text]
    if missing:
        err(f"{doc_name} is missing live tools: {', '.join(missing)}")
    else:
        ok(f"tools  {doc_name} lists {len(LIVE_TOOLS)} live tools")

if errors:
    print(f"\n{len(errors)} problem(s) found.")
    sys.exit(1)
print("\nAll checks passed.")
