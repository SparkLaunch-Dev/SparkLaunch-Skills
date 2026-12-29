"""Keep the published setup example safe and internally consistent."""

import ast
import json
import unittest
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
GUIDE = (ROOT / "docs/custom-mcp.md").read_text(encoding="utf-8")


class CustomMcpGuideTest(unittest.TestCase):
    def test_registration_example(self):
        metadata = json.loads(GUIDE.split("```json\n")[1].split("```")[0])
        identity = urlsplit(metadata["client_id"])
        self.assertEqual(identity.scheme, "https")
        self.assertEqual(identity.path, "/.well-known/sparklaunch-mcp.json")
        self.assertEqual(metadata["scope"], "projects.read")
        self.assertEqual(metadata["token_endpoint_auth_method"], "none")
        self.assertNotIn("client_secret", metadata)
        self.assertTrue(metadata["redirect_uris"])
        for callback in metadata["redirect_uris"]:
            self.assertEqual(urlsplit(callback)[:2], identity[:2])

    def test_project_example_is_read_only(self):
        sample = GUIDE.split("```python\n")[1].split("```")[0]
        calls = [node for node in ast.walk(ast.parse(sample))
                 if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                 and node.func.attr == "call_tool"]
        self.assertEqual(sorted(ast.literal_eval(node.args[0]) for node in calls),
                         ["projects.get", "projects.list"])
        self.assertNotRegex(sample, r'"project_id":\s*\d+')
        self.assertIn("docs/custom-mcp.md", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_guided_setup_and_permission_boundaries(self):
        for instruction in (
            "https://sparklaun.ch/profile#ai-agent-connections",
            "Meta Muse (Geas) → Get Client ID", "https://agent.meta.ai/api/hatch/oauth/callback",
            "Muse Agent", "https://sparklaun.ch/api/mcp/muse/",
            "https://sparklaun.ch/api/mcp/oauth/revoke", "After disconnecting in Muse",
            "https://oauth.pstmn.io/v1/browser-callback", "Leave the client secret blank",
            "Manage Permissions", "Review changes → Copy request", "Refresh connections",
            "Disconnect", "sparkclose.model", "projects.list", "project_id",
        ):
            self.assertIn(instruction, GUIDE)
        self.assertNotIn("slk_mcp_client_", GUIDE)
        self.assertIn("custom-mcp.md#choose-a-connection",
                      (ROOT / "docs/compatibility.md").read_text(encoding="utf-8"))
