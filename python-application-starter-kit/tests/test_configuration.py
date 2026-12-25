from __future__ import annotations

import json
from pathlib import Path

import pytest

from python_application_starter_kit.generic_app_engine.configuration import (
    ConfigurationError,
    load_application_definition,
    parse_application_definition,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def valid_config() -> dict[str, object]:
    return {
        "schema_version": 1,
        "application": {
            "name": "Test App",
            "package": "test_app",
            "description": "Test configuration.",
            "theme": "clean_light",
        },
        "entities": [
            {
                "name": "record",
                "label": "Record",
                "fields": [
                    {"name": "title", "type": "text", "required": True},
                    {
                        "name": "status",
                        "type": "choice",
                        "options": ["open", "closed"],
                    },
                ],
            }
        ],
        "features": {"search": True},
    }


def test_parse_valid_definition() -> None:
    definition = parse_application_definition(valid_config())
    assert definition.name == "Test App"
    assert definition.package == "test_app"
    assert definition.entities[0].fields[1].options == ("open", "closed")


def test_rejects_duplicate_fields() -> None:
    config = valid_config()
    entities = config["entities"]
    assert isinstance(entities, list)
    entity = entities[0]
    assert isinstance(entity, dict)
    fields = entity["fields"]
    assert isinstance(fields, list)
    fields.append({"name": "title", "type": "long_text"})

    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)

    assert caught.value.code == "CONFIG_DUPLICATE_FIELD"
    assert caught.value.path == "$.entities[0].fields"


def test_rejects_choice_without_options() -> None:
    config = valid_config()
    entities = config["entities"]
    assert isinstance(entities, list)
    entity = entities[0]
    assert isinstance(entity, dict)
    fields = entity["fields"]
    assert isinstance(fields, list)
    fields[1] = {"name": "status", "type": "choice"}

    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)

    assert caught.value.code == "CONFIG_OPTIONS_REQUIRED"


def test_rejects_unsupported_field_type() -> None:
    config = valid_config()
    entities = config["entities"]
    assert isinstance(entities, list)
    entity = entities[0]
    assert isinstance(entity, dict)
    fields = entity["fields"]
    assert isinstance(fields, list)
    fields[0] = {"name": "title", "type": "magic"}

    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)

    assert caught.value.code == "CONFIG_UNSUPPORTED_FIELD_TYPE"


def test_reports_invalid_json_location(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text('{"schema_version":', encoding="utf-8")

    with pytest.raises(ConfigurationError) as caught:
        load_application_definition(path)

    assert caught.value.code == "CONFIG_INVALID_JSON"
    assert "line" in caught.value.path


@pytest.mark.parametrize(
    "config_path",
    sorted((PROJECT_ROOT / "examples").glob("*/app_config.json")),
)
def test_all_example_configs_validate(config_path: Path) -> None:
    definition = load_application_definition(config_path)
    assert definition.entities


def test_configuration_error_serializes() -> None:
    error = ConfigurationError("CODE", "message", "$.path")
    assert error.to_dict() == {"code": "CODE", "path": "$.path", "message": "message"}
    assert str(error) == "CODE at $.path: message"


@pytest.mark.parametrize(
    "config_path",
    sorted((PROJECT_ROOT / "customization_examples").glob("*/*.json")),
)
def test_all_customization_configs_validate(config_path: Path) -> None:
    definition = load_application_definition(config_path)
    assert definition.entities


def test_attachment_settings_and_field_policy_are_parsed() -> None:
    config = valid_config()
    config["features"] = {
        "attachments": {
            "enabled": True,
            "general_record_attachments": False,
            "max_size_bytes": 12345,
            "allowed_extensions": [".TXT", ".txt"],
            "allowed_mime_types": ["TEXT/PLAIN"],
            "image_preview": False,
        }
    }
    entities = config["entities"]
    assert isinstance(entities, list)
    entity = entities[0]
    assert isinstance(entity, dict)
    fields = entity["fields"]
    assert isinstance(fields, list)
    fields.append(
        {
            "name": "document",
            "type": "file",
            "attachment": {
                "max_size_bytes": 500,
                "allowed_extensions": [".md"],
                "allowed_mime_types": ["text/markdown"],
            },
        }
    )

    definition = parse_application_definition(config)
    assert definition.attachments.enabled is True
    assert definition.attachments.general_record_attachments is False
    assert definition.attachments.allowed_extensions == (".txt",)
    document = definition.entity("record").field("document")
    assert document.searchable is False
    assert document.attachment is not None
    assert document.attachment.max_size_bytes == 500


def test_rejects_attachment_metadata_on_text_field() -> None:
    config = valid_config()
    entities = config["entities"]
    assert isinstance(entities, list)
    entity = entities[0]
    assert isinstance(entity, dict)
    fields = entity["fields"]
    assert isinstance(fields, list)
    fields[0]["attachment"] = {"max_size_bytes": 100}  # type: ignore[index]

    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)
    assert caught.value.code == "CONFIG_ATTACHMENT_METADATA_ON_NON_ATTACHMENT"


def test_rejects_searchable_file_field() -> None:
    config = valid_config()
    entities = config["entities"]
    assert isinstance(entities, list)
    entity = entities[0]
    assert isinstance(entity, dict)
    fields = entity["fields"]
    assert isinstance(fields, list)
    fields.append({"name": "document", "type": "file", "searchable": True})

    with pytest.raises(ConfigurationError) as caught:
        parse_application_definition(config)
    assert caught.value.code == "CONFIG_INVALID_ATTACHMENT_FIELD"
