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
# Verify the exported server against independently reviewed permissions and fields.
WRITE_RULES = {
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


def build_write_preview(snapshot, profile, chatgpt, submitted, reads):
    """Keep the write rehearsal separate from the two read-only builders."""
    entries = profile["tools"]
    if set(entries) != set(reads["tools"]) | set(WRITE_RULES):
        raise ValueError("Unexpected write preview inventory")
    for key in ("server_version", "resources", "prompts"):
        if profile[key] != reads[key]:
            raise ValueError(f"Write preview changed {key}")
    read_subset = deepcopy(reads)
    for name, entry in reads["tools"].items():
        if name != "tasks.list" and entries[name] != entry:
            raise ValueError(f"Write preview changed {name}")
    read_subset["tools"]["tasks.list"] = entries["tasks.list"]
    catalog = build_preview(snapshot, read_subset, chatgpt, submitted)
    task_list = entries["tasks.list"]["descriptor"]["outputSchema"]
    task = task_list["$defs"]["VersionedTask"]
    if (set(task["properties"]) != {"task_id", "title", "priority", "status", "due_at", "version"}
            or "version" not in task["required"] or task["additionalProperties"] is not False):
        raise ValueError("Task edits require a versioned task summary")
    for name, (scope, confirm, fields) in WRITE_RULES.items():
        contract, descriptor = entries[name]["contract"], entries[name]["descriptor"]
        schema = descriptor["inputSchema"]
        project_scoped = name != "projects.create"
        public_effect = name in {
            "landing.publish", "projects.invite_collaborator",
            "campaign_create", "campaign_pause", "campaign_archive", "shortlink_create", "shortlink_rotate",
        }
        destructive = confirm and name not in {"campaign_create", "shortlink_create"}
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
        allowed = {"idempotency_key", *fields.split()}
        if project_scoped:
            allowed.add("project_id")
        if confirm:
            allowed.add("confirmation_token")
        schemes = [{"type": "oauth2", "scopes": [scope]}]
        output = descriptor["outputSchema"]
        models = output.get("$defs", {})
        required = {"idempotency_key", "project_id" if project_scoped else "business_description"}
        if name == "crm.log_activity":
            required.add("person_id")
        properties = schema["properties"]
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
        for source in (snapshot, chatgpt):
            original = source["tools"][name]
            upstream = original["descriptor"]
            if (
                {**original["contract"], "description": descriptor["description"]} != contract
                or descriptor["annotations"] != upstream["annotations"]
                or upstream["securitySchemes"] != schemes
                or not allowed <= upstream["inputSchema"]["properties"].keys()
                or not set(upstream["inputSchema"]["required"]) <= set(schema["required"])
            ):
                raise ValueError(f"Write contract differs from shared runtime for {name}")
        catalog["tools"].append({
            "name": name, "title": descriptor["title"], "description": descriptor["description"],
            "classification": "write", "sensitive_write": True, "requires_confirmation": confirm,
            **({"confirmation_when_provided": "landing_project_id"} if name == "landing.generate_content" else {}),
            "required_scope": scope, "project_scoped": project_scoped, "privacy_class": contract["privacy_class"],
            "open_world": public_effect, "destructive": destructive,
            "inputSchema": schema, "outputSchema": descriptor["outputSchema"],
        })
    scopes = sorted(set(catalog["scopes"]) | {rule[0] for rule in WRITE_RULES.values()})
    if scopes != profile["resource_scopes"]:
        raise ValueError("Unexpected write preview scopes")
    return {**catalog, "status": "local-write-preview", "scopes": scopes}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preview", action="store_true", help="Inspect the separate local read-only expansion")
    group.add_argument("--write-preview", action="store_true", help="Inspect the isolated local write rehearsal")
    args = parser.parse_args()
    profile = load_snapshot(PROFILE_PATH)
    if args.write_preview:
        catalog = build_write_preview(load_snapshot(), load_snapshot(WRITE_PREVIEW_PATH),
                                      load_snapshot(CHATGPT_SNAPSHOT_PATH), profile, load_snapshot(PREVIEW_PATH))
    elif args.preview:
        catalog = build_preview(load_snapshot(), load_snapshot(PREVIEW_PATH), load_snapshot(CHATGPT_SNAPSHOT_PATH), profile)
    else:
        catalog = build_catalog(load_snapshot(), profile)
    print(json.dumps(catalog, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
