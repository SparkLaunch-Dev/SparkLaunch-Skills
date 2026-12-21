"""Emit the Muse consumer review catalog from the shared runtime snapshots."""

import json

try:
    from scripts.tool_contract_snapshot import ROOT, load_snapshot
except ModuleNotFoundError:  # Direct execution from the scripts directory.
    from tool_contract_snapshot import ROOT, load_snapshot


PROFILE_PATH = ROOT / "contracts" / "muse-tools.snapshot.json"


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
        permissions = [{"type": "oauth2", "scopes": [scope]}]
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
            "project_scoped": contract["project_scoped"],
            "privacy_class": contract["privacy_class"],
            "inputSchema": descriptor["inputSchema"],
            "outputSchema": descriptor["outputSchema"],
        })

    scopes = sorted({tool["required_scope"] for tool in tools})
    if scopes != profile["resource_scopes"]:
        raise ValueError("Muse catalog scopes must match protected-resource discovery")
    return {
        "connector": "SparkLaunch",
        "status": "candidate",
        "server_version": snapshot["server_version"],
        "scopes": scopes,
        "tools": tools,
    }


def main() -> None:
    profile = load_snapshot(PROFILE_PATH)
    catalog = build_catalog(load_snapshot(), profile)
    print(json.dumps(catalog, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
