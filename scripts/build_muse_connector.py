"""Emit the Muse consumer review catalog from the shared runtime snapshots."""

import argparse
import json
from copy import deepcopy

try:
    from scripts.tool_contract_snapshot import CHATGPT_SNAPSHOT_PATH, ROOT, load_snapshot
except ModuleNotFoundError:  # Direct execution from the scripts directory.
    from tool_contract_snapshot import CHATGPT_SNAPSHOT_PATH, ROOT, load_snapshot


PROFILE_PATH = ROOT / "contracts" / "muse-tools.snapshot.json"
PREVIEW_PATH = ROOT / "contracts" / "muse-preview-tools.snapshot.json"
WRITE_PREVIEW_PATH = ROOT / "contracts" / "muse-write-preview-tools.snapshot.json"
PUBLIC_PATH = ROOT / "contracts" / "muse-public-tools.snapshot.json"
# Verify the exported server against independently reviewed permissions and fields.
IMPORT_STATUS = "crm.get_business_card_import"
FOUNDER_OPS = {
    "founder_ops.create_obligation",
    "founder_ops.update_obligation",
    "founder_ops.complete_occurrence",
    "founder_ops.prepare_project_task",
    "founder_ops.prepare_monthly_close",
    "founder_ops.prepare_manual_completion",
    "founder_ops.approve_action",
    "founder_ops.execute_action",
    "founder_ops.retry_action",
    "founder_ops.cancel_action",
    "founder_ops.enroll",
    "founder_ops.disable_enrollment",
    "founder_ops.run_due",
}
FOUNDER_CLOSE = {
    "founder_close.start_close",
    "founder_close.save_financials",
    "founder_close.refresh_evidence",
    "founder_close.review_evidence",
    "founder_close.save_report",
    "founder_close.approve_report",
    "founder_close.publish_report",
    "founder_close.refresh_room",
    "founder_close.complete_close",
    "founder_close.next_period",
}
FOUNDER_WRITES = FOUNDER_OPS | FOUNDER_CLOSE
VERSIONED_READBACK = {
    "sparkclose.model_safe": {
        "VersionedExposure": ("existing_shares safe_exposure_percent existing_holders_after_percent "
                              "new_pool_after_percent new_investors_percent source_version"),
    },
    "sparkroom.get": {
        "Room": "id name status investor_uploads_enabled items",
        "Item": "id title mode section order_index effective_version",
        "Revision": "id version_number upload_status scan_status",
    },
    "sparkroom.list_documents": {
        "Document": "id title category latest_version",
        "Revision": "id version_number upload_status scan_status",
    },
    "sparkroom.list_share_links": {
        "Link": "id name permissions expires_at max_uses active password_protected use_count",
    },
    "founder_ops.workspace": {
        "Action": "id title kind version status attempts",
        "Enrollment": "id enabled version next_due_date",
        "VersionedObligation": "active id next_due_date recurrence title version",
        "VersionedOccurrence": "due_date due_state id obligation_id status title version",
        "Operations": "actions as_of enrollment obligations occurrences open_tasks",
    },
    "founder_close.get": {
        "Close": "completion_gates evidence evidence_reviewed id period reports source_stale status version",
        "Report": "id title kind revision status current stale content_hash evidence_fingerprint",
        "Evidence": "exceptions",
        "ExceptionKey": "key",
    },
    "founder_close.room_review": {"Room": "id item_count name share_links fingerprint"},
}

WRITE_RULES = {
    "incorporation.start_case": ("incorporation.write", False, ""),
    "incorporation.update_draft": ("incorporation.write", True, "case_id expected_version draft"),
    "incorporation.prepare_action_center": ("incorporation.write", True, "case_id expected_version"),
    "incorporation.submit_to_sparklaunch": ("incorporation.submit", True, "case_id locked_version"),
    "incorporation.cancel_case": ("incorporation.write", True, "case_id expected_version reason"),
    "sparkclose.save_scenario": ("sparkclose.write", True, "data expected_source_version"),
    "sparkroom.create": ("sparkroom.write", False, "data"),
    "sparkroom.update": ("sparkroom.write", True, "room_id expected_version changes"),
    "sparkroom.add_documents": ("sparkroom.write", True, "room_id expected_version documents section"),
    "sparkroom.update_item": ("sparkroom.write", True, "room_id expected_version item_id changes"),
    "sparkroom.remove_item": ("sparkroom.write", True, "room_id expected_version item_id"),
    "sparkroom.create_share_link": ("sparkroom.share", True, "room_id expected_version data"),
    "sparkroom.revoke_share_link": ("sparkroom.share", True, "room_id expected_version link_id"),
    **dict.fromkeys(FOUNDER_OPS, ("founder_ops.write", True, "data")),
    **dict.fromkeys(FOUNDER_CLOSE, ("founder_close.write", True, "data")),
    "validation.create_project": ("validation.write", False, "business_name business_description target_market business_model unique_value_proposition"),
    "validation.start_analysis": ("validation.write", False, "validation_project_id sections"),
    "branding.generate_palette": ("branding.write", False, "description"),
    "cap_table.create": ("cap_table.write", False, "data"),
    "cap_table.update": ("cap_table.write", True, "cap_table_id expected_version changes"),
    "cap_table.delete": ("cap_table.write", True, "cap_table_id expected_version"),
    "cap_table.create_stakeholder": ("cap_table.write", True, "cap_table_id expected_version data"),
    "cap_table.update_stakeholder": ("cap_table.write", True, "cap_table_id stakeholder_id expected_version changes"),
    "cap_table.delete_stakeholder": ("cap_table.write", True, "cap_table_id stakeholder_id expected_version"),
    "qr_generate": ("campaigns.write", False, "shortlink_id format size"),
    "lead_capture_ingest": ("campaigns.write", False, "campaign_id lead_payload"),
    "crm.update_contact": ("crm.write", True, "person_id first_name last_name title phone email"),
    "crm.update_lead": ("crm.write", True, "lead_id name company title phone email status"),
    "crm.move_deal": ("crm.write", True, "deal_id stage_id"),
    "crm.refresh_contact_summary": ("crm.write", True, "person_id"),
    "crm.generate_logo": ("logos.write", False, "business_name attributes prompt_style"),
    "crm.prepare_business_card_import": ("crm.write", False, "person_id"),
    "crm.ingest_business_card": ("crm.write", True, "business_card_file person_id"),
    "crm.delete_business_card": ("crm.write", True, "person_id activity_id"),
    "landing.generate_content": ("landing.write", True, "product_name one_liner template_type cta_type landing_project_id"),
    "landing.publish": ("landing.write", True, "landing_project_id"),
    "projects.invite_collaborator": ("projects.write", True, "email role"),
    "projects.create": ("projects.write", False, "name business_description industry stage entity_type business_model one_liner"),
    "projects.update": ("projects.write", True, "name industry stage entity_type business_model"),
    "landing.create_project": ("landing.write", False, "name product_name one_liner template_type cta_type target_icp"),
    "campaign_create": ("campaigns.write", True, "name objective destination_url"),
    "campaign_pause": ("campaigns.write", True, "campaign_id"),
    "campaign_archive": ("campaigns.write", True, "campaign_id"),
    "shortlink_create": ("campaigns.write", True, "campaign_id destination_url"),
    "shortlink_rotate": ("campaigns.write", True, "shortlink_id destination_url"),
    "tasks.create": ("projects.write", False, "title priority due_at"),
    "tasks.update": ("projects.write", True, "task_id expected_version title priority due_at clear_due_at status"),
    "tasks.delete": ("projects.write", True, "task_id expected_version"),
    "crm.create_lead": ("crm.write", False, "name company title email"),
    "crm.log_activity": ("crm.activity.write", False, "person_id activity_type subject content"),
    "crm.add_contact_note": ("crm.activity.write", True, "person_id note"),
    "crm.add_lead_note": ("crm.activity.write", True, "lead_id note"),
}
# Match the approved scope tuple for each exception, never accept a write
# permission just because a descriptor advertises readOnlyHint.
SPECIAL_SCOPES = {
    "get_profile": ["openid", "email"],
    "founder_close.room_review": ["founder_close.read", "sparkroom.read"],
    "crm.get_dashboard": ["crm.dashboard"],
    "cap_table.fully_diluted": ["cap_table.model"],
    "cap_table.hiring_impact": ["cap_table.scenarios"],
    "sparkclose.model_safe": ["sparkclose.model"],
}


def build_catalog(snapshot: dict, profile: dict) -> dict:
    if profile["server_version"] != snapshot["server_version"] or not profile["tools"]:
        raise ValueError("Muse catalog must match the shared runtime version and expose reviewed tools")

    tools = []
    for name, tool in sorted(profile["tools"].items()):
        entry = snapshot["tools"].get(name)
        if entry is None:
            raise ValueError(f"Muse consumer tool is missing from the shared snapshot: {name}")
        contract = entry["contract"]
        descriptor = tool["descriptor"]
        scope = tool["contract"]["required_scope"]
        required = list(SPECIAL_SCOPES.get(name, [scope]))
        permissions = [{"type": "oauth2", "scopes": required}]
        annotations = descriptor["annotations"]
        if (
            descriptor.get("name") != name
            or not descriptor.get("description")
            or tool["contract"].get("description") != descriptor["description"]
            or contract.get("read_only") is not True
            or contract.get("destructive") is not False
            or contract.get("open_world") is not False
            or annotations.get("readOnlyHint") is not True
            or annotations.get("destructiveHint") is not False
            or annotations.get("openWorldHint") is not False
            or entry["descriptor"].get("annotations") != annotations
            or contract.get("required_scope") != scope
            or required[0] != scope
            or (name not in SPECIAL_SCOPES and not scope.endswith(".read"))
            or entry["descriptor"].get("securitySchemes") != permissions
            or entry["descriptor"].get("_meta", {}).get("securitySchemes") != permissions
            or descriptor.get("securitySchemes") != permissions
            or descriptor.get("_meta", {}).get("securitySchemes") != permissions
            or descriptor.get("outputSchema", {}).get("additionalProperties") is not False
        ):
            raise ValueError(f"Muse consumer tool is outside its agreed read-only contract: {name}")

        tools.append({
            "name": name,
            "title": descriptor["title"],
            "description": descriptor["description"],
            "classification": "read",
            "sensitive_write": False,
            "required_scope": scope,
            **({"required_scopes": required} if len(required) > 1 else {}),
            "project_scoped": contract["project_scoped"],
            "privacy_class": contract["privacy_class"],
            "inputSchema": descriptor["inputSchema"],
            "outputSchema": descriptor["outputSchema"],
        })

    scopes = sorted({s for t in tools for s in t.get("required_scopes", [t["required_scope"]])})
    if scopes != profile["resource_scopes"]:
        raise ValueError("Muse catalog scopes must match protected-resource discovery")
    return {
        "connector": "SparkLaunch",
        "status": "candidate",
        "server_version": snapshot["server_version"],
        "scopes": scopes,
        "tools": tools,
    }


def build_preview(snapshot: dict, profile: dict, chatgpt: dict, submitted: dict) -> dict:
    """Validate the offline preview without changing the submission catalog."""
    catalog = build_catalog(snapshot, profile)
    if any(profile["tools"].get(name) != entry for name, entry in submitted["tools"].items()):
        raise ValueError("Preview must preserve every submitted Muse tool")
    if chatgpt["server_version"] != profile["server_version"]:
        raise ValueError("Preview and ChatGPT versions differ")
    for tool in catalog["tools"]:
        name = tool["name"]
        source = chatgpt["tools"].get(name, {})
        contract = source.get("contract", {})
        schemes = [{"type": "oauth2", "scopes": tool.get("required_scopes", [tool["required_scope"]])}]
        expected_input = deepcopy(source.get("descriptor", {}).get("inputSchema", {}))
        if contract.get("project_scoped") and "project_id" in expected_input.get("properties", {}):
            expected_input["properties"]["project_id"] = {"type": "integer", "minimum": 1}
        if (
            contract.get("read_only") is not True
            or contract.get("destructive") is not False
            or contract.get("open_world") is not False
            or contract.get("required_scope") != tool["required_scope"]
            or source["descriptor"].get("securitySchemes") != schemes
            or source["descriptor"].get("_meta", {}).get("securitySchemes") != schemes
            or expected_input != tool["inputSchema"]
            or not set(profile["tools"][name]["contract"]["success_required"]).issubset(
                tool["outputSchema"]["required"]
            )
        ):
            raise ValueError(f"Not an eligible ChatGPT read: {name}")
    for resource in profile["resources"]:
        if not resource["uri"].startswith("sparklaunch://guides/") or resource["mimeType"] != "text/markdown":
            raise ValueError("Preview resources must be static SparkLaunch guides")
    return {
        **catalog,
        "status": "local-preview",
        "resources": profile["resources"],
        "prompts": profile["prompts"],
    }


def validate_finance(name, schema, output, original):
    """Check the local restrictions on the shared formation, SAFE and room schemas."""
    definitions = deepcopy(original.get("$defs", {}))
    props = schema["properties"]
    models = output.get("$defs", {})
    draft = name == "incorporation.update_draft"
    if draft:
        definitions.pop("MCPFileReference")
        if ("draft" not in schema["required"]
                or props.get("draft") != {"$ref": "#/$defs/MCPIncorporationDraftInput"}):
            raise ValueError("Use the structured incorporation draft only")
    if "changes" in props:
        patch = definitions[original["properties"]["changes"]["$ref"].split("/")[-1]]
        patch["minProperties"] = 1
        for key, field in patch["properties"].items():
            patch["properties"][key] = field["anyOf"][0]
    if schema.get("$defs", {}) != definitions:
        raise ValueError(f"Unexpected nested fields for {name}")
    for key in ("data", "changes", "documents", "section", "room_id", "item_id", "link_id", "expected_source_version"):
        if props.get(key) != original["properties"].get(key):
            raise ValueError(f"Unexpected {key} for {name}")
    if name.startswith("incorporation."):
        for key in ("case_id", "expected_version", "locked_version"):
            minimum = 0 if draft and key == "expected_version" else 1
            if key in props and props[key] != {"type": "integer", "minimum": minimum}:
                raise ValueError("Unexpected incorporation target")
        if "reason" in props and props["reason"].get("maxLength") != 160:
            raise ValueError("Unbounded cancellation reason")
        receipt = {
            "incorporation.prepare_action_center": "Checkpoint",
            "incorporation.submit_to_sparklaunch": "Handoff",
            "incorporation.cancel_case": "Cancellation",
        }.get(name, "Case")
        fields = models.get(receipt, output)["properties"]
        if (fields.get("simulated", {}).get("const") is not True
                or receipt == "Checkpoint" and fields.get("delivery", {}).get("const") != "suppressed"
                or receipt == "Handoff" and fields.get("status", {}).get("const") != "simulated_internal_receipt"):
            raise ValueError("Missing incorporation simulation boundary")
    if name.startswith("sparkroom."):
        if props.get("expected_version") != original["properties"].get("expected_version"):
            raise ValueError("Room changes require the current version")
        if name == "sparkroom.create_share_link":
            shared = models.get("Shared", {}).get("properties", {})
            if shared.get("simulated", {}).get("const") is not True:
                raise ValueError("Room sharing must be simulated")
    forbidden = {"email", "participants", "recipient", "action_url", "share_url", "token_hash",
                 "s3_key", "original_filename", "password_hash", "inputs", "draft", "receipt_id"}
    if any(forbidden & model.get("properties", {}).keys() for model in [output, *models.values()]):
        raise ValueError(f"Unexpected private fields for {name}")


def build_import_status(entry, snapshot, chatgpt):
    """One owner-bound read with write consent, never eligible for a read-only catalog."""
    contract, descriptor = entry["contract"], entry["descriptor"]
    schemes = [{"type": "oauth2", "scopes": ["crm.write"]}]
    schema, output = descriptor["inputSchema"], descriptor["outputSchema"]
    fields = output["properties"]
    statuses = ["pending", "processing", "completed", "retryable_failed", "terminal_failed", "expired"]
    errors = ["analysis_unavailable", "attempt_limit_reached", "image_unreadable", "import_interrupted",
              "import_rejected", "intent_expired", "processing_interrupted", "target_unavailable"]
    expected = {
        "status": {"type": "string", "enum": statuses},
        "project_id": {"type": "integer"},
        "import_intent_id": {"type": "string"},
        "expires_at": {"type": "string"},
        "retryable": {"type": "boolean"},
        "result_person_id": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "result_activity_id": {"anyOf": [{"type": "integer"}, {"type": "null"}]},
        "error_code": {"anyOf": [{"type": "string", "enum": errors}, {"type": "null"}]},
    }
    if (
        descriptor["name"] != IMPORT_STATUS or contract["required_scope"] != "crm.write"
        or not contract["read_only"] or not contract["project_scoped"] or not contract["idempotent"]
        or contract["destructive"] or contract["open_world"] or contract["privacy_class"] != "crm_uploaded_personal_data"
        or descriptor["securitySchemes"] != schemes or descriptor["_meta"] != {"securitySchemes": schemes}
        or output.get("additionalProperties") is not False or set(output["required"]) != set(expected)
        or {k: {p: v for p, v in field.items() if p != "title"} for k, field in fields.items()} != expected
    ):
        raise ValueError("Unexpected card import status permissions or response")
    for source in (snapshot, chatgpt):
        original = source["tools"].get(IMPORT_STATUS)
        if not original:
            raise ValueError("Missing shared card import status")
        upstream = original["descriptor"]
        inputs = deepcopy(upstream["inputSchema"])
        inputs["properties"]["project_id"] = {"type": "integer", "minimum": 1}
        inputs["properties"]["import_intent_id"]["pattern"] = (
            "^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$"
        )
        if (
            {**original["contract"], "description": descriptor["description"]} != contract
            or upstream["annotations"] != descriptor["annotations"] or upstream["securitySchemes"] != schemes
            or schema != inputs or schema["additionalProperties"] is not False
            or set(schema["properties"]) != {"project_id", "import_intent_id"}
            or set(schema["required"]) != set(schema["properties"])
        ):
            raise ValueError("Unexpected card import status contract")
    return {
        "name": IMPORT_STATUS, "title": descriptor["title"], "description": descriptor["description"],
        "classification": "read", "sensitive_write": False, "required_scope": "crm.write",
        "project_scoped": True, "privacy_class": contract["privacy_class"],
        "inputSchema": schema, "outputSchema": output,
    }


def build_write_preview(snapshot, profile, chatgpt, submitted, reads):
    """Keep the write rehearsal separate from the two read-only builders."""
    entries = profile["tools"]
    if (set(entries) != set(reads["tools"]) | set(WRITE_RULES) | {IMPORT_STATUS}
            or set(entries) != set(chatgpt["tools"])):
        raise ValueError("Unexpected write preview inventory")
    for key in ("server_version", "resources", "prompts"):
        if profile[key] != reads[key]:
            raise ValueError(f"Write preview changed {key}")
    read_subset = deepcopy(reads)
    for name, entry in reads["tools"].items():
        if name in VERSIONED_READBACK:
            read_subset["tools"][name] = entries[name]
            output = entries[name]["descriptor"]["outputSchema"]
            if name == "sparkroom.get" and "version" not in output["required"]:
                raise ValueError("Missing room version")
            models = output["$defs"]
            for model, fields in VERSIONED_READBACK[name].items():
                definition = models.get(model, {})
                if (set(definition.get("properties", {})) != set(fields.split())
                        or set(definition.get("required", [])) != set(fields.split())
                        or definition.get("additionalProperties") is not False):
                    raise ValueError(f"Unexpected versioned read fields for {name}")
        elif name not in {"tasks.list", "cap_table.get"} and entries[name] != entry:
            raise ValueError(f"Write preview changed {name}")
    read_subset["tools"]["tasks.list"] = entries["tasks.list"]
    read_subset["tools"]["cap_table.get"] = entries["cap_table.get"]
    table = entries["cap_table.get"]["descriptor"]["outputSchema"]
    version_pattern = "^[a-f0-9]{64}$"
    if (
        table["properties"].get("version", {}).get("pattern") != version_pattern
        or "version" not in table["required"]
        or set(table["$defs"]["HolderRef"]["properties"]) != {"id", "stakeholder_type", "instrument_type", "shares"}
        or set(table["$defs"]["PlanningTable"]["properties"]) != {
            "id", "name", "status", "total_authorized_shares", "stakeholders",
        }
        or any(m.get("additionalProperties") is not False for m in table["$defs"].values())
    ):
        raise ValueError("Cap table edits require a version and limited stakeholder references")
    catalog = build_preview(snapshot, read_subset, chatgpt, submitted)
    catalog["tools"].append(build_import_status(entries[IMPORT_STATUS], snapshot, chatgpt))
    task_list = entries["tasks.list"]["descriptor"]["outputSchema"]
    task = task_list["$defs"]["VersionedTask"]
    if (set(task["properties"]) != {"task_id", "title", "priority", "status", "due_at", "version"}
            or "version" not in task["required"] or task["additionalProperties"] is not False):
        raise ValueError("Task edits require a versioned task summary")
    scopes = set(catalog["scopes"])
    for name, (scope, confirm, fields) in sorted(WRITE_RULES.items()):
        contract, descriptor = entries[name]["contract"], entries[name]["descriptor"]
        schema = descriptor["inputSchema"]
        project_scoped = name != "projects.create"
        public_effect = name in {
            "sparkroom.add_documents", "sparkroom.update_item", "sparkroom.remove_item",
            "sparkroom.create_share_link", "sparkroom.revoke_share_link",
            "founder_close.refresh_room",
            "cap_table.update", "cap_table.delete", "cap_table.create_stakeholder",
            "cap_table.update_stakeholder", "cap_table.delete_stakeholder",
            "landing.publish", "projects.invite_collaborator",
            "campaign_create", "campaign_pause", "campaign_archive", "shortlink_create", "shortlink_rotate",
        }
        destructive = confirm and name not in {
            "campaign_create", "shortlink_create", "sparkroom.add_documents", "sparkroom.create_share_link",
        }
        pending = {
            "crm.update_contact": "CRMPending",
            "crm.update_lead": "CRMPending",
            "crm.move_deal": "CRMPending",
            "crm.refresh_contact_summary": "CRMPending",
            "crm.ingest_business_card": "CRMPending",
            "crm.delete_business_card": "CRMPending",
            "landing.generate_content": "PagePending",
            "landing.publish": "PagePending",
            "projects.invite_collaborator": "InvitePending",
            "projects.update": "ProjectPending",
        }.get(name, "CampaignPending" if public_effect else "Pending")
        if name.startswith("cap_table.") and confirm:
            pending = "TablePending"
        allowed = {"idempotency_key", *fields.split()}
        if project_scoped:
            allowed.add("project_id")
        if confirm:
            allowed.add("confirmation_token")
        required_scopes = [scope]
        if name.startswith("incorporation."):
            pending = "CasePending"
        elif name.startswith("sparkroom.") and confirm:
            pending = "RoomEditPending"
            required_scopes.append("sparkroom.read")
        elif name == "sparkclose.save_scenario":
            pending = "ScenarioPending"
            required_scopes.extend(["sparkclose.read", "sparkclose.model"])
        if name in FOUNDER_WRITES:
            pending = {
                "founder_close.save_financials": "FinancialPending",
                "founder_close.approve_report": "ReportPending",
                "founder_close.publish_report": "ReportPending",
                "founder_close.refresh_room": "RoomPending",
            }.get(name, "OpsPending" if name in FOUNDER_OPS else "FounderPending")
            required_scopes.append(name.split(".")[0] + ".read")
            if name == "founder_close.refresh_room":
                required_scopes.extend(["sparkroom.read", "sparkroom.write"])
        schemes = [{"type": "oauth2", "scopes": required_scopes}]
        scopes.update(required_scopes)
        output = descriptor["outputSchema"]
        models = output.get("$defs", {})
        required = {"idempotency_key", "project_id" if project_scoped else "business_description"}
        if name == "crm.log_activity":
            required.add("person_id")
        properties = schema["properties"]
        if name.startswith(("incorporation.", "sparkroom.", "sparkclose.")):
            validate_finance(name, schema, output, chatgpt["tools"][name]["descriptor"]["inputSchema"])
        if name in FOUNDER_WRITES:
            shared = chatgpt["tools"][name]["descriptor"]["inputSchema"]
            receipt, fields = (
                ("OpsResult", "obligation_id occurrence_id action_id enrollment_id generated_occurrences close_ids")
                if name in FOUNDER_OPS else ("CloseResult", "close_id version report_id room_id next_close_id")
            )
            if (properties.get("data") != shared["properties"]["data"] or schema.get("$defs") != shared["$defs"]
                    or set(models.get(receipt, {}).get("properties", {})) != set(fields.split())
                    or ("ReviewedReport" in models) != (pending == "ReportPending")
                    or ("Audience" in models) != (pending == "RoomPending")
                    or ("Audience" in models and set(models["Audience"]["properties"]) != {
                        "name", "item_count", "participant_roles", "share_links",
                    })):
                raise ValueError(f"Unexpected founder command or receipt for {name}")
        if name.startswith("cap_table."):
            upstream = chatgpt["tools"][name]["descriptor"]["inputSchema"]
            if confirm and properties.get("expected_version") != upstream["properties"]["expected_version"]:
                raise ValueError("Cap table edits require the shared version format")
            for field in {"changes", "data"}.intersection(properties):
                model = upstream["properties"][field]["$ref"].split("/")[-1]
                nested = deepcopy(upstream["$defs"][model])
                nested["properties"].pop("email", None)
                if field == "changes":
                    nested["minProperties"] = 1
                if properties[field] != nested or nested["additionalProperties"] is not False:
                    raise ValueError("Unexpected planning fields")
        if name == "validation.start_analysis" and properties["sections"].get("enum") != [
            "all", "market", "competitor", "tam_sam_som",
        ]:
            raise ValueError("Unexpected research sections")
        if name in {"validation.start_analysis", "branding.generate_palette"} and (
            output["properties"].get("simulated", {}).get("const") is not True
        ):
            raise ValueError("Local model results must be marked simulated")
        if name == "qr_generate" and (
            properties["format"].get("const") != "png"
            or properties["size"] != {"type": "integer", "minimum": 256, "maximum": 1024, "default": 512}
        ):
            raise ValueError("Offline QR requires a bounded PNG")
        if name == "lead_capture_ingest":
            payload = properties["lead_payload"]
            shared = chatgpt["tools"][name]["descriptor"]["inputSchema"]["$defs"]["MCPLeadCapturePayload"]
            keys = {"email", "name", "company", "phone", "shortlink_id", "utm_source", "utm_medium", "utm_campaign"}
            if payload != {
                "type": "object", "additionalProperties": False, "required": ["email"],
                "properties": {k: shared["properties"][k] for k in keys},
            }:
                raise ValueError("Unexpected lead capture fields")
        if name == "crm.ingest_business_card" and properties["business_card_file"] != {
            "type": "object", "additionalProperties": False, "required": ["file_id", "download_url"],
            "properties": {
                "file_id": {"type": "string", "const": "sample-card"},
                "download_url": {"type": "string", "const": "https://example.invalid/card.png"},
            },
        }:
            raise ValueError("Card import requires the local sample")
        if name in {"crm.update_contact", "crm.update_lead"} and (
            schema.get("anyOf") != [{"required": [k]} for k in fields.split()[1:]]
        ):
            raise ValueError("CRM edits must specify a change")
        if name == "landing.generate_content" and (
            "landing_project_id" in schema["required"]
            or schema.get("dependentRequired") != {"confirmation_token": ["landing_project_id"]}
        ):
            raise ValueError("Generation requires a target only for draft replacement")
        if name == "projects.invite_collaborator" and (
            schema["properties"].get("role") != chatgpt["tools"][name]["descriptor"]["inputSchema"]["properties"]["role"]
            or schema["properties"].get("email", {}).get("format") != "email"
        ):
            raise ValueError("Unexpected invitation recipient or role schema")
        if (
            descriptor["name"] != name or contract["required_scope"] != scope
            or contract["read_only"] or contract["open_world"] is not public_effect
            or contract["project_scoped"] is not project_scoped
            or contract["destructive"] is not destructive or descriptor["description"] != contract["description"]
            or descriptor["securitySchemes"] != schemes or descriptor["_meta"]["securitySchemes"] != schemes
            or schema["additionalProperties"] is not False or set(schema["properties"]) != allowed
            or not required <= set(schema["required"])
            or schema["properties"]["idempotency_key"] != {"type": "string", "pattern": "^[A-Za-z0-9._:-]{8,160}$"}
            or (project_scoped and schema["properties"]["project_id"] != {"minimum": 1, "type": "integer"})
            or (pending in models) != confirm
            or (confirm and {"$ref": f"#/$defs/{pending}"} not in output.get("anyOf", []))
            or any(model.get("additionalProperties") is not False for model in [output, *models.values()]
                   if "properties" in model)
        ):
            raise ValueError(f"Invalid offline write descriptor for {name}")
        # Muse adds a confirmation before replacing a structured draft.
        shared_fields = allowed - {"confirmation_token"} if name == "incorporation.update_draft" else allowed
        for source in (snapshot, chatgpt):
            original = source["tools"][name]
            upstream = original["descriptor"]
            if (
                {**original["contract"], "description": descriptor["description"]} != contract
                or descriptor["annotations"] != upstream["annotations"]
                or upstream["securitySchemes"] != schemes
                or not shared_fields <= upstream["inputSchema"]["properties"].keys()
                or not set(upstream["inputSchema"]["required"]) <= set(schema["required"])
            ):
                raise ValueError(f"Write contract differs from shared runtime for {name}")
        catalog["tools"].append({
            "name": name, "title": descriptor["title"], "description": descriptor["description"],
            "classification": "write", "sensitive_write": True, "requires_confirmation": confirm,
            **({"confirmation_when_provided": "landing_project_id"} if name == "landing.generate_content" else {}),
            "required_scope": scope, "project_scoped": project_scoped, "privacy_class": contract["privacy_class"],
            **({"required_scopes": required_scopes} if len(required_scopes) > 1 else {}),
            "open_world": public_effect, "destructive": destructive,
            "inputSchema": schema, "outputSchema": descriptor["outputSchema"],
        })
    scopes = sorted(scopes)
    if scopes != profile["resource_scopes"]:
        raise ValueError("Unexpected write preview scopes")
    return {**catalog, "status": "local-write-preview", "scopes": scopes}


def build_public(live, reviewed):
    """Reuse reviewed permissions but publish the mounted server's real schemas."""
    tools = live["tools"]
    if (
        live["resource"] != "https://sparklaun.ch/api/mcp/muse/"
        or live["callbacks"] != [
            "https://agent.meta.ai/api/hatch/oauth/callback",
            "https://muse.ai/api/hatch/oauth/callback",
            "https://platform.muse.ai/oauth/credential-test/callback",
        ]
        or live["server_version"] != reviewed["server_version"]
        or live["resource_scopes"] != reviewed["scopes"] or len(reviewed["scopes"]) != 34
        or len(tools) != 121 or set(tools) != {t["name"] for t in reviewed["tools"]}
        or any(live[k] != reviewed[k] for k in ("resources", "prompts"))
        or len(live["resources"]) != 2 or len(live["prompts"]) != 3
    ):
        raise ValueError("Public Muse inventory differs from review")
    catalog = []
    for item in reviewed["tools"]:
        name = item["name"]
        entry = tools[name]
        descriptor = entry["descriptor"]
        contract = entry["contract"]
        read = item["classification"] == "read"
        auth = [{"type": "oauth2", "scopes": item.get("required_scopes", [item["required_scope"]])}]
        annotations = descriptor["annotations"]
        inputs = descriptor["inputSchema"]
        outputs = descriptor["outputSchema"]
        if (
            descriptor["name"] != name or not descriptor["description"].strip()
            or "simulat" in descriptor["description"].lower()
            or descriptor["securitySchemes"] != auth or descriptor["_meta"]["securitySchemes"] != auth
            or annotations["readOnlyHint"] != read or contract["read_only"] != read
            or annotations["openWorldHint"] != item.get("open_world", False)
            or annotations["destructiveHint"] != item.get("destructive", False)
            or any(contract[k] != item[k] for k in ("project_scoped", "privacy_class", "required_scope"))
            or (name != "crm.ingest_business_card" and inputs != item["inputSchema"])
            or (name == "crm.ingest_business_card" and "business_card_file" not in inputs["required"])
            or (read and outputs != item["outputSchema"])
            or (not read and ("idempotency_key" not in inputs["required"] or not outputs.get("oneOf")))
        ):
            raise ValueError(f"Unexpected public Muse contract for {name}")
        catalog.append({**item, **descriptor})
    return {
        **reviewed, "status": "public-review-draft", "tools": catalog,
        "resource": live["resource"], "callbacks": live["callbacks"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preview", action="store_true", help="Inspect the separate local read-only expansion")
    group.add_argument("--write-preview", action="store_true", help="Inspect the isolated local write rehearsal")
    group.add_argument("--pilot", action="store_true", help="Inspect the historical five-tool profile")
    group.add_argument("--public", action="store_true", help="Build the public Muse Agent review draft")
    args = parser.parse_args()
    profile = load_snapshot(PROFILE_PATH)
    if not (args.preview or args.pilot):
        catalog = build_write_preview(load_snapshot(), load_snapshot(WRITE_PREVIEW_PATH),
                                      load_snapshot(CHATGPT_SNAPSHOT_PATH), profile, load_snapshot(PREVIEW_PATH))
        if not args.write_preview:
            catalog = build_public(load_snapshot(PUBLIC_PATH), catalog)
    elif args.preview:
        catalog = build_preview(load_snapshot(), load_snapshot(PREVIEW_PATH), load_snapshot(CHATGPT_SNAPSHOT_PATH), profile)
    else:
        catalog = build_catalog(load_snapshot(), profile)
    print(json.dumps(catalog, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
