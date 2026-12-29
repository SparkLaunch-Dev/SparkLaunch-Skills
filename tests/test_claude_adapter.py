from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path, PurePosixPath

import pytest

from scripts import sync_plugin as sync
from scripts.tool_contract_snapshot import load_tool_contracts


ROOT = Path(__file__).resolve().parents[1]
ADAPTER_ROOT = ROOT / "adapters" / "claude"
PACKAGE = ROOT / "plugins" / "claude" / "sparklaunch"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_claude_adapter_contract_is_safe_and_builder_consumable() -> None:
    adapter = _load_json(ADAPTER_ROOT / "adapter.json")

    assert adapter["host"] == "claude"
    assert adapter["format"] == "claude-code-plugin"
    assert adapter["package_path"] == "plugins/claude/sparklaunch"
    assert adapter["connection_fragment"] == "connection.md"

    destinations = set()
    for item in adapter["static_files"]:
        source = ADAPTER_ROOT / item["source"]
        destination = PurePosixPath(item["destination"])
        assert source.is_file()
        assert not destination.is_absolute()
        assert ".." not in destination.parts
        assert item["destination"] not in destinations
        destinations.add(item["destination"])

    assert destinations == {
        ".claude-plugin/plugin.json",
        ".mcp.json",
        "README.md",
        "DISTRIBUTION.md",
    }

    manifest = _load_json(ADAPTER_ROOT / "templates" / "plugin.json")
    assert manifest["$schema"] == "https://json.schemastore.org/claude-code-plugin-manifest.json"
    assert manifest["name"] == "sparklaunch"
    rendered = _load_json(PACKAGE / ".claude-plugin" / "plugin.json")
    assert rendered == {**manifest, "version": sync._base_package_version()}
    assert manifest["license"] == "Apache-2.0"
    assert manifest["skills"] == "./skills/"
    assert manifest["mcpServers"] == "./.mcp.json"

    mcp = _load_json(ADAPTER_ROOT / "templates" / ".mcp.json")
    assert set(mcp) == {"mcpServers"}
    assert set(mcp["mcpServers"]) == {"sparklaunch"}
    server = mcp["mcpServers"]["sparklaunch"]
    assert server == {
        "type": "http",
        "url": "https://sparklaun.ch/api/mcp/claude/",
    }

    serialized = json.dumps({"manifest": manifest, "mcp": mcp}).lower()
    for forbidden in ("authorization", "bearer ", "clientsecret", "client_secret", "access_token"):
        assert forbidden not in serialized


def test_claude_connection_and_distribution_text_are_truthful() -> None:
    connection = (ADAPTER_ROOT / "connection.md").read_text(encoding="utf-8")
    distribution = (ADAPTER_ROOT / "DISTRIBUTION.md").read_text(encoding="utf-8")

    assert [line.split(".", 1)[0] for line in connection.splitlines()] == ["1", "2", "3", "4"]
    assert "Claude Code" in connection
    assert "`/mcp`" in connection
    assert "Never ask the user for credentials" in connection
    assert "stop before any write" in connection
    assert "proprietary" in distribution.lower()
    assert "Apache-2.0" in distribution
    assert "does not claim public listing" in " ".join(distribution.lower().split())
    assert "claude plugin validate" in distribution
    assert "Cowork" in connection and "Connectors" in connection
    assert "projects.list" in connection and "projects.read" in connection
    assert "Upload plugin" in distribution and "CIMD" in distribution
    endpoint = "https://sparklaun.ch/api/mcp/claude/"
    assert _load_json(PACKAGE / ".mcp.json")["mcpServers"]["sparklaunch"]["url"] == endpoint
    assert f"\n{endpoint}\n" in distribution
    assert f"claude mcp add --transport http sparklaunch {endpoint}\n" in distribution
    for guide in ("README.md", "docs/compatibility.md", "docs/custom-mcp.md", "submission/claude.md"):
        assert endpoint in (ROOT / guide).read_text(encoding="utf-8")


def test_claude_directory_and_remote_connector_contracts():
    readme = (PACKAGE / "README.md").read_text(encoding="utf-8")
    prose = re.sub(r"```.*?```", "", readme, flags=re.DOTALL)
    assert len(prose.split()) >= 40
    files = [p for p in PACKAGE.rglob("*") if p.is_file()]
    assert len(files) <= 512
    assert all(p.stat().st_size < 5 * 1024 * 1024 for p in files)
    assert {p.name for p in (PACKAGE / ".claude-plugin").iterdir()} == {"plugin.json"}
    assert not any(p.name.lower() in {".ds_store", "thumbs.db", "desktop.ini"} for p in files)
    contracts = load_tool_contracts()
    assert len(contracts) == 138
    assert contracts["projects.list"].read_only
    assert contracts["projects.list"].required_scope == "projects.read"
    for name, tool in contracts.items():
        assert len(name) <= 64 and tool.descriptor["title"].strip()
        assert tool.descriptor["annotations"]["readOnlyHint"] is tool.read_only


def test_claude_changes_stay_in_the_adapter_and_preserve_manual_skill_files(tmp_path):
    fragment = (ADAPTER_ROOT / "connection.md").read_text(encoding="utf-8").strip()
    for skill in sync.SKILLS:
        manual = tmp_path / skill
        shutil.copytree(PACKAGE / "skills" / skill, manual)
        installed = (manual / "SKILL.md").read_text(encoding="utf-8")
        source = (sync.SOURCE_SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
        assert fragment in installed
        assert sync.CONNECTION_PATTERN.sub("", installed) == sync.CONNECTION_PATTERN.sub("", source)
        for path in (sync.SOURCE_SKILLS / skill).rglob("*"):
            relative = path.relative_to(sync.SOURCE_SKILLS / skill)
            if path.is_file() and relative.as_posix() not in {"SKILL.md", "agents/openai.yaml"}:
                assert (manual / relative).read_bytes() == path.read_bytes()
        for host in set(sync.HOSTS) - {"claude"}:
            other = sync._read_adapter(host).package_root / "skills" / skill / "SKILL.md"
            assert fragment not in other.read_text(encoding="utf-8")
    recipes = tmp_path / "sparklaunch-platform" / "recipes"
    assert fragment in (recipes / "connect-sparklaunch.md").read_text(encoding="utf-8")
    for path in sync.SOURCE_RECIPES.rglob("*"):
        if path.is_file():
            assert (recipes / path.relative_to(sync.SOURCE_RECIPES)).is_file()
    for name in sync.INCORPORATION_RECIPES:
        assert (tmp_path / "sparklaunch-incorporation" / "recipes" / name).is_file()


@pytest.mark.skipif(shutil.which("claude") is None, reason="Claude Code is not installed")
@pytest.mark.parametrize("target", [PACKAGE, ROOT / ".claude-plugin" / "marketplace.json"])
def test_claude_release_passes_native_strict_validation(target: Path) -> None:
    result = subprocess.run(
        ["claude", "plugin", "validate", str(target), "--strict"],
        check=False,
        capture_output=True,
        encoding="utf-8",
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
