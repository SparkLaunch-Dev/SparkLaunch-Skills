"""Verify the proposed catalog offline, without a mounted server or private checkout."""

from copy import deepcopy

import pytest

from scripts.build_muse_connector import PREVIEW_PATH, PROFILE_PATH, build_preview
from scripts.tool_contract_snapshot import CHATGPT_SNAPSHOT_PATH, load_snapshot


@pytest.fixture
def inputs():
    return load_snapshot(), load_snapshot(PREVIEW_PATH), load_snapshot(CHATGPT_SNAPSHOT_PATH), load_snapshot(PROFILE_PATH)


def test_preview_inventory(inputs):
    catalog = build_preview(*inputs)
    assert catalog["status"] == "local-preview"
    assert catalog["scopes"] == [
        "branding.read", "campaigns.read", "cap_table.model", "cap_table.read", "cap_table.scenarios",
        "crm.dashboard", "crm.read", "email", "founder_close.read", "founder_ops.read", "incorporation.read",
        "landing.read", "openid", "projects.read", "sparkclose.model", "sparkclose.read", "sparkroom.read",
        "validation.read",
    ]
    tools = {t["name"]: t for t in catalog["tools"]}
    reads = {name for name, entry in inputs[2]["tools"].items() if entry["contract"]["read_only"]}
    assert len(tools) == 47
    assert set(tools) == reads - {"crm.get_business_card_import"}
    assert tools["founder_close.room_review"]["required_scopes"] == ["founder_close.read", "sparkroom.read"]
    assert tools["get_profile"]["required_scopes"] == ["openid", "email"]
    assert tools["crm.get_dashboard"]["required_scope"] == "crm.dashboard"
    assert all(not scope.endswith(".write") for scope in catalog["scopes"])
    assert {r["uri"] for r in catalog["resources"]} == {
        "sparklaunch://guides/landing-metrics", "sparklaunch://guides/launch-readiness",
    }
    assert {p["name"] for p in catalog["prompts"]} == {"landing_report", "launch_readiness", "room_review"}
    for tool in catalog["tools"]:
        schema = tool["outputSchema"]
        for model in [schema, *schema.get("$defs", {}).values()]:
            if model.get("type") == "object":
                assert model["additionalProperties"] is False
                assert not model["properties"].keys() & {
                    "prompt", "email", "assignee", "notes", "share_url", "token_hash", "password_hash",
                    "stakeholders", "markdown", "image_path", "preview_url", "phone", "message", "content",
                    "attachments", "agreement_text", "investor_name", "financials", "owner_name", "events_by_type",
                }


@pytest.mark.parametrize("change", ["submission", "missing", "scope", "write", "input", "output", "resource", "dashboard"])
def test_preview_rejects_drift(inputs, change):
    _, preview, chatgpt, _ = inputs
    name = "tasks.list"
    entry = preview["tools"][name]
    if change == "submission":
        del preview["tools"]["projects.get"]
    elif change == "missing":
        del chatgpt["tools"][name]
    elif change == "scope":
        chatgpt["tools"][name]["contract"]["required_scope"] = "projects.write"
    elif change == "write":
        chatgpt["tools"][name]["contract"]["read_only"] = False
    elif change == "input":
        entry["descriptor"]["inputSchema"]["required"].remove("project_id")
    elif change == "output":
        entry["contract"]["success_required"].append("version")
    elif change == "resource":
        preview["resources"][0]["uri"] = "sparklaunch://projects/1"
    elif change == "dashboard":
        # The dashboard must retain its independent permission, even if all sources drift together.
        for document in inputs[:3]:
            extra = deepcopy(document["tools"][name])
            extra["descriptor"]["name"] = "crm.get_dashboard"
            document["tools"]["crm.get_dashboard"] = extra
    with pytest.raises(ValueError):
        build_preview(*inputs)


@pytest.mark.parametrize("name", ["founder_close.room_review", "get_profile"])
def test_preview_requires_both_scopes(inputs, name):
    for doc in inputs[:3]:
        desc = doc["tools"][name]["descriptor"]
        for source in [desc, desc["_meta"]]:
            source["securitySchemes"][0]["scopes"] = source["securitySchemes"][0]["scopes"][:1]
    with pytest.raises(ValueError, match=name):
        build_preview(*inputs)


def test_preview_rejects_write_scope_even_with_read_hint(inputs):
    for doc in inputs[:3]:
        entry = doc["tools"]["tasks.list"]
        entry["contract"]["required_scope"] = "crm.write"
        for source in [entry["descriptor"], entry["descriptor"]["_meta"]]:
            source["securitySchemes"][0]["scopes"] = ["crm.write"]
    with pytest.raises(ValueError, match="tasks.list"):
        build_preview(*inputs)
