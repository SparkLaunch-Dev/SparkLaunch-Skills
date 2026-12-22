"""Offline write contract checks for a standalone public checkout."""

import pytest

from scripts.build_muse_connector import (
    PREVIEW_PATH, PROFILE_PATH, WRITE_PREVIEW_PATH, WRITE_RULES,
    build_catalog, build_preview, build_write_preview,
)
from scripts.tool_contract_snapshot import CHATGPT_SNAPSHOT_PATH, load_snapshot


@pytest.fixture
def inputs():
    return (load_snapshot(), load_snapshot(WRITE_PREVIEW_PATH), load_snapshot(CHATGPT_SNAPSHOT_PATH),
            load_snapshot(PROFILE_PATH), load_snapshot(PREVIEW_PATH))


def test_isolated_write_inventory(inputs):
    snapshot, writes, chatgpt, submitted, reads = inputs
    catalog = build_write_preview(*inputs)
    assert catalog["status"] == "local-write-preview"
    assert len(catalog["tools"]) == 75
    assert set(catalog["scopes"]) - set(reads["resource_scopes"]) == {
        "projects.write", "crm.write", "crm.activity.write", "landing.write", "campaigns.write", "logos.write",
    }
    assert len(build_catalog(snapshot, submitted)["tools"]) == 5
    assert len(build_preview(snapshot, reads, chatgpt, submitted)["tools"]) == 47
    with pytest.raises(ValueError):
        build_preview(snapshot, writes, chatgpt, submitted)
    tools = {t["name"]: t for t in catalog["tools"]}
    assert {k for k, t in tools.items() if t["classification"] == "write"} == set(WRITE_RULES)
    assert "version" in tools["tasks.list"]["outputSchema"]["$defs"]["VersionedTask"]["required"]
    for name, (_, confirm, _) in WRITE_RULES.items():
        tool = tools[name]
        assert tool["sensitive_write"] and tool["requires_confirmation"] == confirm
        assert ("confirmation_token" in tool["inputSchema"]["properties"]) == confirm
        schema = tool["outputSchema"]
        assert any(key.endswith("Pending") for key in schema.get("$defs", {})) == confirm
        assert tool["project_scoped"] == (name != "projects.create")
        assert tool["open_world"] == (name.startswith(("campaign_", "shortlink_")) or name in {
            "landing.publish", "projects.invite_collaborator",
        })
        assert (tool["open_world"] or tool["destructive"]) == confirm
        for model in [schema, *schema.get("$defs", {}).values()]:
            if "properties" in model:
                assert model["additionalProperties"] is False
                if "content" in model["properties"]:
                    assert name == "landing.generate_content"
                    assert model["properties"]["content"] == {"$ref": "#/$defs/LandingCopy"}
                    assert set(schema["$defs"]["LandingCopy"]["properties"]) == {"hero", "features", "cta"}
                assert not set(model["properties"]) & {
                    "email", "description", "notes", "workspace", "assignee", "phone", "message",
                    "preview_url", "production_url", "accept_url", "invitation_token_digest", "assets_manifest",
                }
    assert tools["landing.generate_content"]["confirmation_when_provided"] == "landing_project_id"
    invitation = tools["projects.invite_collaborator"]["outputSchema"]["$defs"]["Invitation"]["properties"]
    assert "recipient" not in invitation and invitation["delivery_status"]["const"] == "suppressed"


def test_local_crm_and_campaign_receipts(inputs):
    _, _, chatgpt, _, _ = inputs
    tools = {t["name"]: t for t in build_write_preview(*inputs)["tools"]}
    crm_writes = {k for k, t in chatgpt["tools"].items()
                  if k.startswith("crm.") and not t["contract"]["read_only"]}
    assert {k for k in WRITE_RULES if k.startswith("crm.")} == crm_writes
    assert "crm.get_business_card_import" not in tools
    intent = tools["crm.prepare_business_card_import"]["outputSchema"]["properties"]
    assert intent["action_url"]["type"] == "null"
    assert {"import_intent_id", "expires_at", "expires_in_seconds"} <= intent.keys()
    qr = tools["qr_generate"]["outputSchema"]["$defs"]["QR"]["properties"]
    assert set(qr) == {"qr_id", "shortlink_id", "short_url", "size", "format", "data_url"}
    assert qr["format"]["const"] == "png"
    capture = tools["lead_capture_ingest"]["outputSchema"]
    assert set(capture["properties"]) == {"ok", "created", "lead", "crm_lead_id"}
    assert set(capture["$defs"]["Capture"]["properties"]) == {"lead_id", "verified_email"}


@pytest.mark.parametrize("change", [
    "scope", "destructive", "append", "extra", "key", "read", "upstream", "permission",
    "version", "approval", "open_receipt", "contact", "verify", "card", "qr", "empty_patch",
    "project", "campaign", "destination", "draft", "role", "publish", "unsaved",
])
def test_reject_contract_changes(inputs, change):
    _, profile, chatgpt, _, _ = inputs
    name = "crm.add_contact_note"
    entry = profile["tools"][name]
    schema = entry["descriptor"]["inputSchema"]
    if change == "scope":
        entry["contract"]["required_scope"] = "crm.write"
    elif change == "destructive":
        entry["descriptor"]["annotations"]["destructiveHint"] = False
    elif change == "append":
        schema["properties"]["append"] = {"type": "boolean"}
    elif change == "extra":
        profile["tools"]["crm.get_business_card_import"] = chatgpt["tools"]["crm.get_business_card_import"]
    elif change == "verify":
        capture = profile["tools"]["lead_capture_ingest"]["descriptor"]["inputSchema"]["properties"]
        capture["lead_payload"]["properties"]["verified"] = {"type": "boolean"}
    elif change == "card":
        card = profile["tools"]["crm.ingest_business_card"]["descriptor"]["inputSchema"]["properties"]
        del card["business_card_file"]["properties"]["download_url"]["const"]
    elif change == "qr":
        profile["tools"]["qr_generate"]["descriptor"]["inputSchema"]["properties"]["size"]["maximum"] = 4096
    elif change == "empty_patch":
        del profile["tools"]["crm.update_contact"]["descriptor"]["inputSchema"]["anyOf"]
    elif change == "key":
        schema["required"].remove("idempotency_key")
    elif change == "read":
        profile["tools"]["projects.list"]["contract"]["read_only"] = False
    elif change == "upstream":
        chatgpt["tools"][name]["contract"]["open_world"] = True
    elif change == "permission":
        profile["resource_scopes"].append("branding.write")
    elif change == "version":
        tasks = profile["tools"]["tasks.list"]["descriptor"]["outputSchema"]
        tasks["$defs"]["VersionedTask"]["required"].remove("version")
    elif change == "approval":
        entry["descriptor"]["outputSchema"]["anyOf"].remove({"$ref": "#/$defs/Pending"})
    elif change == "open_receipt":
        entry["descriptor"]["outputSchema"]["$defs"]["ActivityReceipt"]["additionalProperties"] = True
    elif change == "contact":
        profile["tools"]["crm.log_activity"]["descriptor"]["inputSchema"]["required"].remove("person_id")
    elif change == "project":
        profile["tools"]["projects.create"]["descriptor"]["inputSchema"]["required"].remove("business_description")
    elif change == "campaign":
        profile["tools"]["campaign_create"]["contract"]["open_world"] = False
    elif change == "destination":
        profile["tools"]["shortlink_rotate"]["descriptor"]["inputSchema"]["required"].remove("destination_url")
    elif change == "draft":
        profile["tools"]["landing.create_project"]["descriptor"]["inputSchema"]["properties"]["publish"] = {"type": "boolean"}
    elif change == "role":
        profile["tools"]["projects.invite_collaborator"]["descriptor"]["inputSchema"]["properties"]["role"]["default"] = "Owner"
    elif change == "publish":
        profile["tools"]["landing.publish"]["descriptor"]["inputSchema"]["required"].remove("landing_project_id")
    elif change == "unsaved":
        del profile["tools"]["landing.generate_content"]["descriptor"]["inputSchema"]["dependentRequired"]
    with pytest.raises(ValueError):
        build_write_preview(*inputs)
