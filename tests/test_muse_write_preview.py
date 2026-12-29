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
    assert len(catalog["tools"]) == 121
    assert len(catalog["scopes"]) == 34
    assert len(WRITE_RULES) == 73
    assert set(WRITE_RULES) == {n for n, v in chatgpt["tools"].items() if not v["contract"]["read_only"]}
    assert set(catalog["scopes"]) - set(reads["resource_scopes"]) == {
        "projects.write", "crm.write", "crm.activity.write", "landing.write", "campaigns.write", "logos.write",
        "cap_table.write", "branding.write", "validation.write",
        "founder_ops.write", "founder_close.write", "sparkroom.write",
        "sparkclose.write", "sparkroom.share", "incorporation.write", "incorporation.submit",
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
            "sparkroom.add_documents", "sparkroom.update_item", "sparkroom.remove_item",
            "sparkroom.create_share_link", "sparkroom.revoke_share_link",
            "founder_close.refresh_room",
            "cap_table.update", "cap_table.delete", "cap_table.create_stakeholder",
            "cap_table.update_stakeholder", "cap_table.delete_stakeholder",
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


def test_local_formation_scenarios_and_rooms(inputs):
    _, _, chatgpt, _, reads = inputs
    tools = {tool["name"]: tool for tool in build_write_preview(*inputs)["tools"]}
    assert chatgpt["tools"].keys() == tools.keys()
    for name in ("sparkroom.get", "sparkroom.list_documents", "sparkroom.list_share_links", "sparkclose.model_safe"):
        assert tools[name]["outputSchema"] != reads["tools"][name]["descriptor"]["outputSchema"]
    assert tools["sparkclose.save_scenario"]["required_scopes"] == [
        "sparkclose.write", "sparkclose.read", "sparkclose.model",
    ]
    assert tools["sparkroom.create_share_link"]["required_scopes"] == ["sparkroom.share", "sparkroom.read"]
    draft = tools["incorporation.update_draft"]["inputSchema"]
    assert "confirmation_token" in draft["properties"] and "draft" in draft["required"]
    assert "draft_file" not in draft["properties"] and "MCPFileReference" not in draft["$defs"]
    assert "business_address" not in draft["$defs"]["MCPIncorporationDraftInput"]["properties"]
    assert "address" not in draft["$defs"]["MCPIncorporationFounderDraft"]["properties"]


@pytest.mark.parametrize("change", [
    "share_url", "room_patch", "room_version", "share_scope", "file", "address", "delivery", "handoff", "source",
])
def test_reject_finance_drift(inputs, change):
    entries = inputs[1]["tools"]

    def descriptor(name):
        return entries[name]["descriptor"]

    share = descriptor("sparkroom.create_share_link")
    draft = descriptor("incorporation.update_draft")["inputSchema"]
    if change == "share_url":
        share["outputSchema"]["$defs"]["Shared"]["properties"]["share_url"] = {"type": "string"}
    elif change == "room_patch":
        del descriptor("sparkroom.update")["inputSchema"]["$defs"]["RoomChanges"]["minProperties"]
    elif change == "room_version":
        descriptor("sparkroom.get")["outputSchema"]["required"].remove("version")
    elif change == "share_scope":
        share["securitySchemes"][0]["scopes"].remove("sparkroom.read")
    elif change == "file":
        draft["properties"]["draft_file"] = {"type": "object"}
    elif change == "address":
        draft["$defs"]["MCPIncorporationFounderDraft"]["properties"]["address"] = {"type": "string"}
    elif change == "delivery":
        output = descriptor("incorporation.prepare_action_center")["outputSchema"]
        output["$defs"]["Checkpoint"]["properties"]["delivery"]["const"] = "sent"
    elif change == "handoff":
        output = descriptor("incorporation.submit_to_sparklaunch")["outputSchema"]
        output["$defs"]["Handoff"]["properties"]["simulated"]["const"] = False
    elif change == "source":
        descriptor("sparkclose.model_safe")["outputSchema"]["$defs"]["VersionedExposure"]["required"].remove("source_version")
    with pytest.raises(ValueError):
        build_write_preview(*inputs)


def test_founder_contracts(inputs):
    _, _, chatgpt, _, reads = inputs
    tools = {t["name"]: t for t in build_write_preview(*inputs)["tools"]}
    for family, count in (("founder_ops", 13), ("founder_close", 10)):
        expected = {k for k, v in chatgpt["tools"].items()
                    if k.startswith(family + ".") and not v["contract"]["read_only"]}
        assert len(expected) == count
        assert expected == {k for k in WRITE_RULES if k.startswith(family + ".")}
        for name in expected:
            scopes = [family + ".write", family + ".read"]
            if name == "founder_close.refresh_room":
                scopes += ["sparkroom.read", "sparkroom.write"]
            assert tools[name]["required_scopes"] == scopes
            assert tools[name]["requires_confirmation"]
            models = tools[name]["outputSchema"]["$defs"]
            assert ("ReviewedReport" in models) == (name in {
                "founder_close.approve_report", "founder_close.publish_report",
            })
            if name == "founder_close.save_financials":
                assert {"currency", "revenue", "expenses", "cash_balance", "headcount"} <= set(
                    models["FinancialReview"]["required"]
                )
    assert "Report" not in reads["tools"]["founder_close.get"]["descriptor"]["outputSchema"]["$defs"]
    assert "markdown" not in tools["founder_close.get"]["outputSchema"]["$defs"]["Report"]["properties"]


def test_planning_contracts(inputs):
    _, _, chatgpt, _, reads = inputs
    tools = {t["name"]: t for t in build_write_preview(*inputs)["tools"]}
    domains = ("validation.", "branding.", "cap_table.")
    assert {k for k in WRITE_RULES if k.startswith(domains)} == {
        k for k, t in chatgpt["tools"].items() if k.startswith(domains) and not t["contract"]["read_only"]
    }
    assert "version" in tools["cap_table.get"]["outputSchema"]["required"]
    assert "version" not in reads["tools"]["cap_table.get"]["descriptor"]["outputSchema"]["properties"]
    for name in ("validation.start_analysis", "branding.generate_palette"):
        assert tools[name]["outputSchema"]["properties"]["simulated"]["const"] is True
    for name in [k for k in WRITE_RULES if k.startswith("cap_table.") and k != "cap_table.create"]:
        schema = tools[name]["inputSchema"]
        assert "expected_version" in schema["required"]
        assert schema["properties"]["expected_version"]["pattern"] == "^[a-f0-9]{64}$"
        assert "TablePending" in tools[name]["outputSchema"]["$defs"]


def test_local_crm_and_campaign_receipts(inputs):
    _, _, chatgpt, _, _ = inputs
    tools = {t["name"]: t for t in build_write_preview(*inputs)["tools"]}
    crm_writes = {k for k, t in chatgpt["tools"].items()
                  if k.startswith("crm.") and not t["contract"]["read_only"]}
    assert {k for k in WRITE_RULES if k.startswith("crm.")} == crm_writes
    status = tools["crm.get_business_card_import"]
    assert status["classification"] == "read" and status["required_scope"] == "crm.write"
    assert not status["sensitive_write"] and status["project_scoped"]
    assert set(status["inputSchema"]["properties"]) == {"project_id", "import_intent_id"}
    assert set(status["outputSchema"]["properties"]) == {
        "project_id", "import_intent_id", "status", "retryable", "expires_at",
        "result_person_id", "result_activity_id", "error_code",
    }
    intent = tools["crm.prepare_business_card_import"]["outputSchema"]["properties"]
    assert intent["action_url"]["type"] == "null"
    assert {"import_intent_id", "expires_at", "expires_in_seconds"} <= intent.keys()
    qr = tools["qr_generate"]["outputSchema"]["$defs"]["QR"]["properties"]
    assert set(qr) == {"qr_id", "shortlink_id", "short_url", "size", "format", "data_url"}
    assert qr["format"]["const"] == "png"
    capture = tools["lead_capture_ingest"]["outputSchema"]
    assert set(capture["properties"]) == {"ok", "created", "lead", "crm_lead_id"}
    assert set(capture["$defs"]["Capture"]["properties"]) == {"lead_id", "verified_email"}


@pytest.mark.parametrize("change", ["scope", "url", "worker", "error", "intent", "project", "open", "write"])
def test_reject_card_status_drift(inputs, change):
    _, profile, _, _, reads = inputs
    name = "crm.get_business_card_import"
    assert name not in reads["tools"]
    descriptor = profile["tools"][name]["descriptor"]
    schema, output = descriptor["inputSchema"], descriptor["outputSchema"]
    if change == "scope":
        descriptor["securitySchemes"][0]["scopes"] = ["crm.read"]
    elif change in {"url", "worker"}:
        field = "action_url" if change == "url" else "processing_token"
        output["properties"][field] = {"type": "string"}
    elif change == "error":
        output["properties"]["error_code"] = {"type": "string"}
    elif change == "intent":
        del schema["properties"]["import_intent_id"]["pattern"]
    elif change == "project":
        schema["required"].remove("project_id")
    elif change == "open":
        output["additionalProperties"] = True
    elif change == "write":
        descriptor["annotations"]["readOnlyHint"] = False
    with pytest.raises(ValueError):
        build_write_preview(*inputs)


@pytest.mark.parametrize("change", [
    "scope", "destructive", "append", "extra", "key", "read", "upstream", "permission",
    "table_version", "holder_email", "planning_patch", "sections", "simulation",
    "audience", "report_body", "room_scope", "room_version", "founder_data", "founder_receipt",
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
        profile["tools"]["unreviewed"] = chatgpt["tools"]["crm.get_business_card_import"]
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
        profile["resource_scopes"].append("unreviewed.write")
    elif change in {"audience", "founder_receipt"}:
        model = "Audience" if change == "audience" else "CloseResult"
        output = profile["tools"]["founder_close.refresh_room"]["descriptor"]["outputSchema"]
        output["$defs"][model]["properties"]["email"] = {"type": "string"}
    elif change == "report_body":
        output = profile["tools"]["founder_close.get"]["descriptor"]["outputSchema"]
        output["$defs"]["Report"]["properties"]["markdown"] = {"type": "string"}
    elif change == "room_scope":
        profile["tools"]["founder_close.refresh_room"]["descriptor"]["securitySchemes"][0]["scopes"].pop()
    elif change == "room_version":
        output = profile["tools"]["founder_close.room_review"]["descriptor"]["outputSchema"]
        output["$defs"]["Room"]["required"].remove("fingerprint")
    elif change == "founder_data":
        profile["tools"]["founder_ops.approve_action"]["descriptor"]["inputSchema"]["$defs"].clear()
    elif change == "table_version":
        profile["tools"]["cap_table.get"]["descriptor"]["outputSchema"]["required"].remove("version")
    elif change == "holder_email":
        props = profile["tools"]["cap_table.create_stakeholder"]["descriptor"]["inputSchema"]["properties"]
        props["data"]["properties"]["email"] = {"type": "string"}
    elif change == "planning_patch":
        props = profile["tools"]["cap_table.update"]["descriptor"]["inputSchema"]["properties"]
        del props["changes"]["minProperties"]
    elif change == "sections":
        props = profile["tools"]["validation.start_analysis"]["descriptor"]["inputSchema"]["properties"]
        props["sections"]["enum"].append("unreviewed")
    elif change == "simulation":
        props = profile["tools"]["branding.generate_palette"]["descriptor"]["outputSchema"]["properties"]
        props["simulated"]["const"] = False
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
