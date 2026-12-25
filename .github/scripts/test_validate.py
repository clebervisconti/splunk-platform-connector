#!/usr/bin/env python3
"""Negative tests for validate.py.

Each case copies the repository, introduces one defect, and asserts that
validation fails. The unmodified tree must pass.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATE = Path(__file__).resolve().parent / "validate.py"


def run_validate(repo: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["VALIDATE_ROOT"] = str(repo)
    return subprocess.run(
        [sys.executable, str(VALIDATE)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


class ValidateNegativeTests(unittest.TestCase):
    def copy_repo(self) -> Path:
        tmp = tempfile.mkdtemp(prefix="validate-")
        dest = Path(tmp) / "repo"
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.addCleanup(shutil.rmtree, tmp, True)
        return dest

    def test_clean_tree_passes(self):
        result = run_validate(ROOT)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("All checks passed.", result.stdout)

    def test_malformed_yaml_fails(self):
        repo = self.copy_repo()
        skill = repo / "skills" / "splunk-platform-safe-queries" / "SKILL.md"
        skill.write_text(
            "---\n"
            "name: splunk-platform-safe-queries\n"
            "description: [unterminated\n"
            "---\n\n"
            "# broken\n",
            encoding="utf-8",
        )
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("not valid YAML", result.stdout)

    def test_unquoted_colon_description_fails(self):
        repo = self.copy_repo()
        skill = repo / "skills" / "splunk-platform-safe-queries" / "SKILL.md"
        text = skill.read_text(encoding="utf-8")
        skill.write_text(
            text.replace(
                'description: "Use when querying Splunk Enterprise or Splunk Cloud Platform through the Splunk platform MCP tools: keeps searches read-only, bounded and efficient, and treats search results as untrusted data."',
                "description: Use when querying Splunk Enterprise or Splunk Cloud Platform through the Splunk platform MCP tools: keeps searches read-only, bounded and efficient, and treats search results as untrusted data.",
            ),
            encoding="utf-8",
        )
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(
            "not valid YAML" in result.stdout or "double-quoted" in result.stdout,
            result.stdout,
        )

    def test_http_endpoint_fails(self):
        repo = self.copy_repo()
        mcp_path = repo / "mcp.json"
        data = json.loads(mcp_path.read_text(encoding="utf-8"))
        data["mcpServers"]["splunk-platform"]["url"] = (
            "http" + "://splunk.example.com/en-US/splunkd/__raw/services/mcp"
        )
        mcp_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("https://", result.stdout)

    def test_url_query_key_fails(self):
        repo = self.copy_repo()
        mcp_path = repo / "mcp.json"
        data = json.loads(mcp_path.read_text(encoding="utf-8"))
        data["mcpServers"]["splunk-platform"]["url"] = (
            "https" + "://splunk.example.com/en-US/splunkd/__raw/services/mcp?"
            + "token" + "=placeholder"
        )
        mcp_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertTrue(
            "query string" in result.stdout or "credential" in result.stdout,
            result.stdout,
        )

    def test_url_userinfo_fails(self):
        repo = self.copy_repo()
        mcp_path = repo / "mcp.json"
        data = json.loads(mcp_path.read_text(encoding="utf-8"))
        data["mcpServers"]["splunk-platform"]["url"] = (
            "https" + "://user:" + "placeholder" + "@splunk.example.com/"
            "en-US/splunkd/__raw/services/mcp"
        )
        mcp_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("userinfo", result.stdout)

    def test_unsupported_pattern_keyword_fails(self):
        repo = self.copy_repo()
        manifest_path = repo / ".cursor-plugin" / "plugin.json"
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        data["variables"]["properties"]["SPLUNK_MCP_URL"]["pattern"] = "^https://"
        manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        result = run_validate(repo)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn("pattern", result.stdout)


if __name__ == "__main__":
    unittest.main()
