"""Public review material must describe the production handler, not the simulator."""

import pytest

from scripts.build_muse_connector import (
    PREVIEW_PATH, PROFILE_PATH, PUBLIC_PATH, ROOT, WRITE_PREVIEW_PATH,
    build_public, build_write_preview,
)
from scripts.tool_contract_snapshot import CHATGPT_SNAPSHOT_PATH, load_snapshot


@pytest.fixture()
def profiles():
    reviewed = build_write_preview(
        load_snapshot(), load_snapshot(WRITE_PREVIEW_PATH), load_snapshot(CHATGPT_SNAPSHOT_PATH),
        load_snapshot(PROFILE_PATH), load_snapshot(PREVIEW_PATH),
    )
    return load_snapshot(PUBLIC_PATH), reviewed


def test_public_muse_describes_mounted_catalog(profiles):
    live, reviewed = profiles
    public = build_public(live, reviewed)
    assert public["resource"] == "https://sparklaun.ch/api/mcp/muse/"
    assert public["status"] == "public-review-draft"
    assert reviewed["status"] == "local-write-preview"
    assert len(public["tools"]) == 121
    assert len(public["resources"]) == 2
    assert [p["name"] for p in public["prompts"]] == ["landing_report", "launch_readiness", "room_review"]
    writes = [tool for tool in public["tools"] if tool["classification"] == "write"]
    assert len(writes) == 73 and all(t["sensitive_write"] for t in writes)
    assert len(load_snapshot(PROFILE_PATH)["tools"]) == 5
    by_name = {t["name"]: t for t in reviewed["tools"]}
    for tool in public["tools"]:
        descriptor = live["tools"][tool["name"]]["descriptor"]
        assert all(tool[key] == value for key, value in descriptor.items())
        if tool in writes:
            assert tool["outputSchema"] != by_name[tool["name"]]["outputSchema"]
    text = (ROOT / "submission/muse-public-access.txt").read_text(encoding="utf-8")
    assert len(text) <= 10000 and public["resource"] in text
    assert "/muse-preview/" not in text
    assert " ".join(public["scopes"]) in text
    assert all(callback in text for callback in public["callbacks"])


@pytest.mark.parametrize("change", ["audience", "callback", "scope", "upload", "annotation", "tool", "resource", "prompt"])
def test_public_muse_rejects_drift(profiles, change):
    live, reviewed = profiles
    card = live["tools"]["crm.ingest_business_card"]["descriptor"]
    if change == "audience":
        live["resource"] = "https://sparklaun.ch/api/mcp/muse-preview/"
    elif change == "callback":
        live["callbacks"].append("https://other.example/callback")
    elif change == "scope":
        card["securitySchemes"][0]["scopes"] = ["crm.read"]
    elif change == "upload":
        card["inputSchema"]["required"].remove("business_card_file")
    elif change == "annotation":
        card["annotations"]["readOnlyHint"] = True
    elif change == "tool":
        live["tools"].pop("projects.list")
    elif change == "resource":
        live["resources"][0]["uri"] = "https://other.example/"
    else:
        live["prompts"].pop()
    with pytest.raises(ValueError, match="public Muse|Public Muse"):
        build_public(live, reviewed)


def test_default_catalog_matches_public_cli():
    import json
    import subprocess
    import sys

    def build(*options):
        return json.loads(subprocess.check_output(
            [sys.executable, str(ROOT / "scripts/build_muse_connector.py"), *options], cwd=ROOT,
        ))

    default = build()
    assert default == build("--public")
    assert default["resource"] == "https://sparklaun.ch/api/mcp/muse/"
    assert len(build("--pilot")["tools"]) == 5
