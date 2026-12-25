from __future__ import annotations

import json
import re
import sqlite3
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest

from python_application_starter_kit.generic_app_engine.configuration import (
    ConfigurationError,
    parse_application_definition,
)
from python_application_starter_kit.generic_app_engine.database import (
    DatabaseMigrationRequiredError,
)
from python_application_starter_kit.generic_app_engine.import_export import (
    ImportExportError,
    export_csv,
    export_json,
    import_csv,
    import_json,
    import_mapping,
)
from python_application_starter_kit.generic_app_engine.repositories import (
    RelationshipDeleteRestrictedError,
    RelationshipTargetNotFoundError,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication
from python_application_starter_kit.generic_app_engine.web_ui import create_server

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def relationship_config(
    *,
    on_delete: str = "restrict",
    required: bool = True,
    target_field: str = "_id",
) -> dict[str, object]:
    parent_fields: list[dict[str, object]] = [
        {"name": "name", "type": "text", "required": True}
    ]
    display_field = "name"
    if target_field != "_id":
        parent_fields.append(
            {"name": target_field, "type": "text", "required": True, "unique": True}
        )
    return {
        "schema_version": 1,
        "application": {
            "name": "Relationship Test",
            "package": "relationship_test",
            "description": "Relationship test configuration.",
            "theme": "clean_light",
        },
        "entities": [
            {"name": "parent", "label": "Parent", "fields": parent_fields},
            {
                "name": "child",
                "label": "Child",
                "fields": [
                    {"name": "name", "type": "text", "required": True},
                    {
                        "name": "parent_ref",
                        "type": "relationship",
                        "required": required,
                        "relationship": {
                            "target_entity": "parent",
                            "target_field": target_field,
                            "display_field": display_field,
                            "on_delete": on_delete,
                        },
                    },
                ],
            },
        ],
        "features": {"relationships": True},
    }


def application_for(tmp_path: Path, config: dict[str, object]) -> GenericApplication:
    return GenericApplication(parse_application_definition(config), tmp_path / "app.sqlite3")


def test_relationship_metadata_is_resolved() -> None:
    definition = parse_application_definition(relationship_config())
    field = definition.entity("child").field("parent_ref")
    assert field.relationship is not None
    assert field.relationship.target_entity == "parent"
    assert field.relationship.target_field == "_id"
    assert field.relationship.display_field == "name"
    assert field.relationship.on_delete == "restrict"
    assert field.relationship.target_field_type == "integer"


@pytest.mark.parametrize(
    ("mutate", "code"),
    [
        (
            lambda config: config["entities"][1]["fields"][1]["relationship"].update(
                {"target_entity": "missing"}
            ),
            "CONFIG_RELATIONSHIP_TARGET_ENTITY_NOT_FOUND",
        ),
        (
            lambda config: config["entities"][1]["fields"][1]["relationship"].update(
                {"display_field": "missing"}
            ),
            "CONFIG_RELATIONSHIP_DISPLAY_FIELD_NOT_FOUND",
        ),
        (
            lambda config: config["entities"][1]["fields"][1]["relationship"].update(
                {"on_delete": "explode"}
            ),
            "CONFIG_INVALID_RELATIONSHIP_DELETE_POLICY",
        ),
    ],
)
def test_invalid_relationship_configuration_fails_loudly(mutate, code: str) -> None:  # type: ignore[no-untyped-def]
    config = relationship_config()
    mutate(config)
    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)
    assert caught.value.code == code


def test_set_null_relationship_must_be_optional() -> None:
    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(relationship_config(on_delete="set_null", required=True))
    assert caught.value.code == "CONFIG_SET_NULL_REQUIRES_OPTIONAL_FIELD"


def test_non_id_target_must_be_unique() -> None:
    config = relationship_config(target_field="code")
    parent = config["entities"][0]  # type: ignore[index]
    parent["fields"][1]["unique"] = False  # type: ignore[index]
    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)
    assert caught.value.code == "CONFIG_RELATIONSHIP_TARGET_FIELD_NOT_UNIQUE"


def test_fresh_database_contains_real_foreign_key_and_index(tmp_path: Path) -> None:
    application = application_for(tmp_path, relationship_config())
    application.initialize()
    with application.database.connection() as connection:
        foreign_keys = connection.execute('PRAGMA foreign_key_list("child")').fetchall()
        indexes = connection.execute('PRAGMA index_list("child")').fetchall()
    assert len(foreign_keys) == 1
    foreign_key = foreign_keys[0]
    assert foreign_key["table"] == "parent"
    assert foreign_key["from"] == "parent_ref"
    assert foreign_key["to"] == "_id"
    assert foreign_key["on_delete"] == "RESTRICT"
    assert any(row["name"] == "ix_child_parent_ref" for row in indexes)


def test_missing_relationship_target_is_rejected_before_sqlite_error(tmp_path: Path) -> None:
    application = application_for(tmp_path, relationship_config())
    application.initialize()
    with pytest.raises(RelationshipTargetNotFoundError) as caught:
        application.repository("child").create({"name": "orphan", "parent_ref": 999})
    assert "RELATIONSHIP_TARGET_NOT_FOUND" in str(caught.value)
    assert application.repository("child").count() == 0


@pytest.mark.parametrize("policy", ["restrict", "cascade", "set_null"])
def test_delete_policies_are_enforced(tmp_path: Path, policy: str) -> None:
    application = application_for(
        tmp_path,
        relationship_config(on_delete=policy, required=policy != "set_null"),
    )
    application.initialize()
    parent = application.repository("parent").create({"name": "Parent A"})
    child = application.repository("child").create(
        {"name": "Child A", "parent_ref": parent["_id"]}
    )

    if policy == "restrict":
        with pytest.raises(RelationshipDeleteRestrictedError):
            application.repository("parent").delete(parent["_id"])
        assert application.repository("parent").count() == 1
        assert application.repository("child").count() == 1
    elif policy == "cascade":
        application.repository("parent").delete(parent["_id"])
        assert application.repository("parent").count() == 0
        assert application.repository("child").count() == 0
    else:
        application.repository("parent").delete(parent["_id"])
        assert application.repository("parent").count() == 0
        assert application.repository("child").get(child["_id"])["parent_ref"] is None


def test_unique_text_target_is_enforced_and_readable(tmp_path: Path) -> None:
    application = application_for(tmp_path, relationship_config(target_field="code"))
    application.initialize()
    application.repository("parent").create({"name": "Parent A", "code": "P-A"})
    child = application.repository("child").create({"name": "Child", "parent_ref": "P-A"})
    field = application.definition.entity("child").field("parent_ref")
    assert child["parent_ref"] == "P-A"
    assert application.repository("child").relationship_label(field, "P-A") == "Parent A"
    with pytest.raises(RelationshipTargetNotFoundError):
        application.repository("child").create({"name": "Bad", "parent_ref": "MISSING"})


def test_existing_unconstrained_table_requires_explicit_reconstruction(tmp_path: Path) -> None:
    old_config = relationship_config()
    child = old_config["entities"][1]  # type: ignore[index]
    child["fields"][1] = {"name": "parent_ref", "type": "integer"}  # type: ignore[index]
    old_application = application_for(tmp_path, old_config)
    old_application.initialize()

    new_application = application_for(tmp_path, relationship_config())
    with pytest.raises(DatabaseMigrationRequiredError) as caught:
        new_application.initialize()
    assert "RELATIONSHIP_MIGRATION_REQUIRED" in str(caught.value)
    assert "table reconstruction" in str(caught.value).lower()


def test_relationship_import_remaps_source_ids_transactionally(tmp_path: Path) -> None:
    application = application_for(tmp_path, relationship_config())
    counts = import_mapping(
        application,
        {
            "parent": [{"_id": 100, "name": "Imported parent"}],
            "child": [{"_id": 900, "name": "Imported child", "parent_ref": 100}],
        },
        replace=True,
    )
    assert counts == {"parent": 1, "child": 1}
    parent = application.repository("parent").list()[0]
    child = application.repository("child").list()[0]
    assert parent["_id"] != 100
    assert child["parent_ref"] == parent["_id"]
    assert application.database.foreign_key_check() == []


def test_unresolved_relationship_rolls_back_entire_import(tmp_path: Path) -> None:
    application = application_for(tmp_path, relationship_config())
    with pytest.raises(ImportExportError) as caught:
        import_mapping(
            application,
            {
                "parent": [{"_id": 100, "name": "Would roll back"}],
                "child": [{"name": "Broken", "parent_ref": 999}],
            },
            replace=True,
        )
    assert "UNRESOLVED_RELATIONSHIP_IMPORT" in str(caught.value)
    assert application.repository("parent").count() == 0
    assert application.repository("child").count() == 0



def test_append_import_rejects_existing_numeric_target_ids_by_default(
    tmp_path: Path,
) -> None:
    application = application_for(tmp_path, relationship_config())
    application.initialize()
    existing_parent = application.repository("parent").create({"name": "Existing parent"})

    with pytest.raises(ImportExportError) as caught:
        import_mapping(
            application,
            {
                "parent": [],
                "child": [
                    {
                        "_id": 50,
                        "name": "Ambiguous child",
                        "parent_ref": existing_parent["_id"],
                    }
                ],
            },
        )

    assert "UNRESOLVED_RELATIONSHIP_IMPORT" in str(caught.value)
    assert "--allow-existing-relationship-ids" in str(caught.value)
    assert application.repository("parent").count() == 1
    assert application.repository("child").count() == 0


def test_append_import_can_explicitly_use_existing_numeric_target_ids(
    tmp_path: Path,
) -> None:
    application = application_for(tmp_path, relationship_config())
    application.initialize()
    existing_parent = application.repository("parent").create({"name": "Existing parent"})

    counts = import_mapping(
        application,
        {
            "parent": [],
            "child": [
                {
                    "_id": 50,
                    "name": "Deliberate child",
                    "parent_ref": existing_parent["_id"],
                }
            ],
        },
        allow_existing_relationship_ids=True,
    )

    assert counts == {"parent": 0, "child": 1}
    child = application.repository("child").list()[0]
    assert child["parent_ref"] == existing_parent["_id"]
    assert application.database.foreign_key_check() == []

def test_cyclic_relationship_import_is_rejected_without_partial_data(tmp_path: Path) -> None:
    config = {
        "schema_version": 1,
        "application": {
            "name": "Cycle",
            "package": "cycle",
            "description": "Cycle test.",
            "theme": "clean_light",
        },
        "entities": [
            {
                "name": "alpha",
                "label": "Alpha",
                "fields": [
                    {"name": "name", "type": "text", "required": True},
                    {
                        "name": "beta_id",
                        "type": "relationship",
                        "relationship": {
                            "target_entity": "beta",
                            "display_field": "name",
                            "on_delete": "restrict",
                        },
                    },
                ],
            },
            {
                "name": "beta",
                "label": "Beta",
                "fields": [
                    {"name": "name", "type": "text", "required": True},
                    {
                        "name": "alpha_id",
                        "type": "relationship",
                        "relationship": {
                            "target_entity": "alpha",
                            "display_field": "name",
                            "on_delete": "restrict",
                        },
                    },
                ],
            },
        ],
        "features": {},
    }
    application = application_for(tmp_path, config)
    with pytest.raises(ImportExportError) as caught:
        import_mapping(application, {"alpha": [], "beta": []})
    assert "RELATIONSHIP_IMPORT_CYCLE_UNSUPPORTED" in str(caught.value)
    assert application.repository("alpha").count() == 0
    assert application.repository("beta").count() == 0


def _post(
    url: str,
    values: dict[str, str],
    *,
    token: str,
    origin: str,
) -> str:
    request = Request(
        url,
        data=urlencode({"_csrf": token, **values}).encode("utf-8"),
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": origin,
        },
    )
    with urlopen(request, timeout=5) as response:
        return response.read().decode("utf-8")


def test_browser_relationship_selector_display_and_restrict_error(tmp_path: Path) -> None:
    config = PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"
    application = GenericApplication.from_config(config, tmp_path / "inventory.sqlite3")
    application.initialize()
    item = application.repository("item").create(
        {"name": "Hammer", "serial_number": "HAM-1", "status": "available"}
    )
    borrower = application.repository("borrower").create(
        {"name": "Taylor", "email": "taylor@example.com"}
    )

    server = create_server(application, port=0)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    base = f"http://{host}:{port}"
    try:
        with urlopen(base + "/entity/loan/new", timeout=5) as response:
            form = response.read().decode("utf-8")
        assert '<select name="item_id" required>' in form
        assert "Hammer" in form
        assert "Taylor" in form
        assert "on delete: restrict" in form
        match = re.search(r'name="_csrf" value="([^"]+)"', form)
        assert match
        token = match.group(1)

        page = _post(
            base + "/entity/loan/create",
            {
                "item_id": str(item["_id"]),
                "borrower_id": str(borrower["_id"]),
                "checked_out_at": "2026-08-02T12:00",
                "due_date": "2026-08-20",
                "returned_at": "",
                "notes": "Browser relationship test",
            },
            token=token,
            origin=base,
        )
        assert f"Hammer ({item['_id']})" in page
        assert f"Taylor ({borrower['_id']})" in page

        request = Request(
            base + f"/entity/item/{item['_id']}/delete",
            data=urlencode({"_csrf": token}).encode("utf-8"),
            method="POST",
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Origin": base,
            },
        )
        with pytest.raises(HTTPError) as caught:
            urlopen(request, timeout=5)
        assert caught.value.code == 409
        body = caught.value.read().decode("utf-8")
        assert "RELATIONSHIP_DELETE_RESTRICTED" in body
    finally:
        shutdown_thread = threading.Thread(target=server.shutdown, daemon=True)
        shutdown_thread.start()
        shutdown_thread.join(timeout=5)
        server.server_close()
        thread.join(timeout=5)
        assert not shutdown_thread.is_alive(), "HTTP server shutdown stalled"
        assert not thread.is_alive(), "HTTP server thread did not stop"


def test_inventory_example_sample_data_is_relationship_aware(tmp_path: Path) -> None:
    config_path = PROJECT_ROOT / "examples" / "inventory_and_lending" / "app_config.json"
    sample_path = (
        PROJECT_ROOT / "examples" / "inventory_and_lending" / "sample_data" / "sample_data.json"
    )
    application = GenericApplication.from_config(config_path, tmp_path / "example.sqlite3")
    raw = json.loads(sample_path.read_text(encoding="utf-8"))
    counts = import_mapping(application, raw, replace=True)
    assert counts == {"item": 2, "borrower": 2, "loan": 1}
    loan = application.repository("loan").list()[0]
    assert loan["item_id"] == application.repository("item").list()[0]["_id"]
    assert loan["borrower_id"] == application.repository("borrower").list()[0]["_id"]


@pytest.mark.parametrize("export_format", ["json", "csv"])
def test_relationship_export_import_round_trip_remaps_ids(
    tmp_path: Path, export_format: str
) -> None:
    definition = parse_application_definition(relationship_config())
    source = GenericApplication(definition, tmp_path / "source.sqlite3")
    source.initialize()
    source_parent = source.repository("parent").create({"name": "Round-trip parent"})
    source.repository("child").create(
        {"name": "Round-trip child", "parent_ref": source_parent["_id"]}
    )

    destination = GenericApplication(definition, tmp_path / "destination.sqlite3")
    destination.initialize()
    dummy_parent = destination.repository("parent").create({"name": "Dummy parent"})
    destination.repository("child").create(
        {"name": "Dummy child", "parent_ref": dummy_parent["_id"]}
    )

    if export_format == "json":
        exported = export_json(source, tmp_path / "export.json")
        counts = import_json(destination, exported, replace=True)
    else:
        exported = export_csv(source, tmp_path / "csv-export")
        counts = import_csv(destination, exported, replace=True)

    assert counts == {"parent": 1, "child": 1}
    imported_parent = destination.repository("parent").list()[0]
    imported_child = destination.repository("child").list()[0]
    assert imported_parent["_id"] > dummy_parent["_id"]
    assert imported_child["parent_ref"] == imported_parent["_id"]
    assert destination.database.foreign_key_check() == []
