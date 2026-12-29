"""Export a deterministic MCP tool descriptor snapshot from the sibling runtime."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BACKEND = ROOT.parent / "SparkLaunch" / "backend"
OUTPUT = ROOT / "contracts" / "tools.snapshot.json"


def _isolate_import_environment(database_path: Path) -> None:
    database_url = f"sqlite:///{database_path.as_posix()}"
    os.environ.update(
        {
            "DATABASE_URL": database_url,
            "DATABASE_READ_URL": database_url,
            "JWT_SECRET_KEY": "tool-contract-snapshot-only",
            "ENABLE_MCP_SERVER": "false",
            "ENVIRONMENT": "test",
            "APP_ENV": "test",
            "SPARKLAUNCH_ENV": "test",
            "FORMATION_EXTERNAL_ACTIONS_ENABLED": "false",
            "FORMATION_FILING_OPERATIONS_WORKER": "false",
        }
    )


def build_snapshot(backend: Path = DEFAULT_BACKEND, *, surface: str = "full") -> dict[str, object]:
    if surface == "muse":
        surface = "muse-public"
    backend = backend.resolve()
    if not (backend / "mcp_server.py").is_file():
        raise ValueError(f"SparkLaunch backend not found: {backend}")
    with tempfile.TemporaryDirectory(prefix="sparklaunch-contract-snapshot-") as directory:
        _isolate_import_environment(Path(directory) / "snapshot.db")
        sys.path.insert(0, str(backend))
        try:
            from mcp_server import create_mcp_server
            from mcp_server_version import SPARKLAUNCH_MCP_SERVER_VERSION
            from mcp_tool_contracts import MCP_TOOL_CONTRACTS

            if surface == "chatgpt":
                from mcp_chatgpt_surface import CHATGPT_TOOL_NAMES, create_chatgpt_mcp_server
                server = create_chatgpt_mcp_server(streamable_http_path="/")
                expected_names = set(CHATGPT_TOOL_NAMES)
            elif surface in ("muse-preview", "muse-write-preview", "muse-public"):
                if surface == "muse-public":
                    from unittest.mock import patch
                    from mcp_muse_live import READS, create_live_muse_server
                    from mcp_muse_profile import MUSE_CONNECTOR_CALLBACKS

                    with patch.dict(os.environ, MCP_OAUTH_ENABLED="true", ENABLE_MUSE_MCP="true",
                                    ENABLE_MUSE_PREVIEW="false", MCP_RESOURCE_SERVER_URL="https://sparklaun.ch/api/mcp/"):
                        server = create_live_muse_server()
                else:
                    from mcp_muse_preview import READS, create_muse_preview

                    if surface == "muse-write-preview":
                        from mcp_muse_write_preview import create_muse_write_preview
                        server = create_muse_write_preview()
                    else:
                        server = create_muse_preview()
                expected_names = set(server.tool_scopes)
                resources = asyncio.run(server.list_resources())
                prompts = asyncio.run(server.list_prompts())
            elif surface == "muse-pilot":
                from mcp_muse_profile import MUSE_MCP_TOOL_SCOPES
                from mcp_muse_surface import create_muse_mcp_server

                server = create_muse_mcp_server()
                expected_names = set(MUSE_MCP_TOOL_SCOPES)
            elif surface == "full":
                server = create_mcp_server(streamable_http_path="/")
                expected_names = set(MCP_TOOL_CONTRACTS)
            else:
                raise ValueError("Unsupported MCP surface")
            descriptors = asyncio.run(server.list_tools())
        finally:
            database_module = sys.modules.get("database")
            if database_module is not None:
                database_module.engine.dispose()
                read_engine = getattr(database_module, "read_engine", None)
                if read_engine is not None:
                    read_engine.dispose()
            if sys.path and sys.path[0] == str(backend):
                sys.path.pop(0)

    descriptor_by_name = {tool.name: tool for tool in descriptors}
    if set(descriptor_by_name) != expected_names:
        raise ValueError("runtime descriptors do not match MCP_TOOL_CONTRACTS")
    tools: dict[str, object] = {}
    for name in sorted(expected_names):
        contract = MCP_TOOL_CONTRACTS[name]
        descriptor = descriptor_by_name[name]
        success_required = list(contract.success_required)
        if surface == "muse-public":
            success = descriptor.outputSchema if contract.read_only else descriptor.outputSchema["oneOf"][0]
            success_required = success.get("required", [])
        elif surface in ("muse-preview", "muse-write-preview") and name in READS:
            success_required = descriptor.outputSchema["required"]
        tools[name] = {
            "contract": {
                "title": contract.title,
                "description": descriptor.description if surface.startswith("muse") else contract.description,
                "required_scope": contract.required_scope,
                "project_scoped": contract.project_scoped,
                "read_only": contract.read_only,
                "open_world": contract.open_world,
                "destructive": contract.destructive,
                "idempotent": contract.idempotent,
                "privacy_class": contract.privacy_class,
                "success_required": success_required,
            },
            "descriptor": descriptor.model_dump(
                by_alias=True, exclude_none=True
            ),
        }
    snapshot = {
        "schema_version": 1,
        "server_version": SPARKLAUNCH_MCP_SERVER_VERSION,
        "tool_count": len(tools),
        "tools": tools,
    }
    if surface == "chatgpt":
        from mcp_oauth_service import MCP_OAUTH_TOOL_SCOPES
        snapshot["resource_scopes"] = sorted(MCP_OAUTH_TOOL_SCOPES)
    elif surface == "muse-pilot":
        from mcp_muse_profile import MUSE_MCP_SCOPES
        snapshot["resource_scopes"] = sorted(MUSE_MCP_SCOPES)
    elif surface in ("muse-preview", "muse-write-preview", "muse-public"):
        if surface == "muse-public":
            snapshot["resource"] = str(server.settings.auth.resource_server_url)
            snapshot["callbacks"] = sorted(MUSE_CONNECTOR_CALLBACKS)
        snapshot["resource_scopes"] = sorted(server.permission_scopes())
        for key, entries in (("resources", resources), ("prompts", prompts)):
            snapshot[key] = [
                item.model_dump(mode="json", by_alias=True, exclude_none=True)
                for item in sorted(entries, key=lambda item: item.name)
            ]
    return snapshot


def _serialized(backend: Path, surface: str = "full") -> str:
    return json.dumps(build_snapshot(backend, surface=surface), indent=2, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", type=Path, default=DEFAULT_BACKEND)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--surface", choices=("full", "chatgpt", "muse", "muse-pilot", "muse-preview", "muse-write-preview", "muse-public"), default="full")
    args = parser.parse_args(argv)
    target = {"muse": "muse-public", "muse-pilot": "muse"}.get(args.surface, args.surface)
    output = OUTPUT if target == "full" else ROOT / "contracts" / f"{target}-tools.snapshot.json"
    try:
        expected = _serialized(args.backend, args.surface)
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        print(f"Unable to export runtime contracts: {exc}", file=sys.stderr)
        return 1
    if args.check:
        try:
            current = output.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            print(f"Tool contract snapshot is missing or unreadable: {exc}", file=sys.stderr)
            return 1
        if current != expected:
            print(
                "Tool contract snapshot is stale; run scripts/export_tool_contract_snapshot.py.",
                file=sys.stderr,
            )
            return 1
        print("Tool contract snapshot matches the sibling runtime.")
        return 0
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(expected, encoding="utf-8")
    print(f"Wrote {output.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
