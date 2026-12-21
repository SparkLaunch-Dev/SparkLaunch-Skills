import json

import pytest

from scripts.build_muse_connector import PROFILE_PATH, build_catalog
from scripts.sync_plugin import ROOT, SKILLS, _base_package_version
from scripts.tool_contract_snapshot import load_snapshot


ADAPTER = ROOT / "adapters" / "muse"
PACKAGE = ROOT / "plugins" / "muse" / "sparklaunch"


def test_muse_settings_are_disabled_optional_and_credential_free() -> None:
    settings = json.loads((ADAPTER / "settings.example.json").read_text(encoding="utf-8"))

    assert settings == {
        "schema_version": 1,
        "mcpServers": {
            "sparklaunch": {
                "type": "streamable-http",
                "url": "https://sparklaun.ch/api/mcp/",
                "enabled": False,
                "required": False,
            }
        },
    }


def test_native_plugin_registers_only_the_canonical_skills() -> None:
    manifest = json.loads((PACKAGE / ".muse-plugin/plugin.json").read_text(encoding="utf-8"))

    assert manifest["version"] == _base_package_version()
    assert set(manifest["capabilities"]) == {"skills"}
    skills = manifest["capabilities"]["skills"]
    assert [entry["id"] for entry in skills] == list(SKILLS)
    for entry in skills:
        assert entry["path"] == f"skills/{entry['id']}/SKILL.md"
        assert entry["enabledDefault"] is True
        assert (PACKAGE / entry["path"]).is_file()


@pytest.fixture
def consumer_profile() -> dict:
    return load_snapshot(PROFILE_PATH)


def test_consumer_catalog_projects_only_the_reviewed_landing_workflow(consumer_profile) -> None:
    snapshot = load_snapshot()
    catalog = build_catalog(snapshot, consumer_profile)

    assert catalog["status"] == "candidate"
    assert catalog["scopes"] == ["landing.read", "projects.read"]
    assert [tool["name"] for tool in catalog["tools"]] == [
        "landing.get_analytics",
        "landing.get_project",
        "landing.list_projects",
        "projects.get",
        "projects.list",
    ]
    for tool in catalog["tools"]:
        entry = consumer_profile["tools"][tool["name"]]
        native = entry["descriptor"]
        assert tool["inputSchema"] == native["inputSchema"]
        assert tool["outputSchema"] == native["outputSchema"]
        assert tool["description"] == native["description"] == entry["contract"]["description"]
        assert "preview_url" not in json.dumps(tool["outputSchema"])
        assert tool["classification"] == "read"
        assert tool["sensitive_write"] is False
    detail = next(tool for tool in catalog["tools"] if tool["name"] == "landing.get_project")
    assert detail["description"] == "Retrieve the ID, name, and publication status of one private landing page."
    assert set(detail["outputSchema"]["$defs"]["LandingSummary"]["properties"]) == {"id", "name", "status"}
    assert "URLs" in snapshot["tools"]["landing.get_project"]["descriptor"]["description"]


@pytest.mark.parametrize("reason", ["missing", "write", "scope", "extra scope"])
def test_consumer_catalog_rejects_contract_drift(consumer_profile, reason) -> None:
    snapshot = load_snapshot()
    name = "landing.get_analytics"
    entry = snapshot["tools"][name]
    if reason == "missing":
        del snapshot["tools"][name]
    elif reason == "write":
        entry["descriptor"]["annotations"]["readOnlyHint"] = False
    elif reason == "scope":
        entry["contract"]["required_scope"] = "landing.write"
    else:
        entry["descriptor"]["_meta"]["securitySchemes"][0]["scopes"].append("landing.write")

    with pytest.raises(ValueError, match=r"landing\.get_analytics"):
        build_catalog(snapshot, consumer_profile)


def test_consumer_catalog_requires_an_explicit_response_projection(consumer_profile) -> None:
    del consumer_profile["tools"]["landing.list_projects"]["descriptor"]["outputSchema"]

    with pytest.raises(ValueError, match=r"landing\.list_projects"):
        build_catalog(load_snapshot(), consumer_profile)


def test_consumer_catalog_rejects_description_drift(consumer_profile) -> None:
    entry = consumer_profile["tools"]["landing.get_project"]
    entry["contract"]["description"] = load_snapshot()["tools"]["landing.get_project"]["contract"]["description"]

    with pytest.raises(ValueError, match=r"landing\.get_project"):
        build_catalog(load_snapshot(), consumer_profile)
