"""Load and validate version-1 JSON application definitions."""

from __future__ import annotations

import json
import re
from dataclasses import replace
from pathlib import Path
from typing import Any

from .errors import ConfigurationError
from .models import (
    RESERVED_FIELD_NAMES,
    SUPPORTED_FIELD_TYPES,
    SUPPORTED_RELATIONSHIP_DELETE_POLICIES,
    ApplicationDefinition,
    AttachmentFieldDefinition,
    AttachmentSettings,
    EntityDefinition,
    FieldDefinition,
    RelationshipDefinition,
)

_IDENTIFIER = re.compile(r"^[a-z][a-z0-9_]*$")
_MIME = re.compile(r"^[a-z0-9!#$&^_.+-]+/[a-z0-9!#$&^_.+-]+$")
_UNSUPPORTED_RELATIONSHIP_TARGET_TYPES = frozenset(
    {
        "computed_field",
        "relationship",
        "multi_choice",
        "tags",
        "file",
        "image",
        "long_text",
        "choice",
        "boolean",
    }
)
_MAX_CONFIGURED_ATTACHMENT_SIZE = 1024 * 1024 * 1024


def _require_mapping(value: object, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ConfigurationError("CONFIG_EXPECTED_OBJECT", "expected an object", path)
    return value


def _require_list(value: object, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise ConfigurationError("CONFIG_EXPECTED_ARRAY", "expected an array", path)
    return value


def _require_string(value: object, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigurationError("CONFIG_EXPECTED_STRING", "expected a non-empty string", path)
    return value.strip()


def _require_identifier(value: object, path: str) -> str:
    result = _require_string(value, path)
    if not _IDENTIFIER.fullmatch(result):
        raise ConfigurationError(
            "CONFIG_INVALID_IDENTIFIER",
            "use lowercase letters, numbers, and underscores; start with a letter",
            path,
        )
    return result


def _optional_boolean(data: dict[str, Any], key: str, default: bool, path: str) -> bool:
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise ConfigurationError("CONFIG_EXPECTED_BOOLEAN", "expected true or false", path)
    return value


def _positive_size(value: object, path: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ConfigurationError(
            "CONFIG_INVALID_ATTACHMENT_SIZE", "expected a positive integer byte count", path
        )
    if value > _MAX_CONFIGURED_ATTACHMENT_SIZE:
        raise ConfigurationError(
            "CONFIG_ATTACHMENT_SIZE_TOO_LARGE",
            f"configured maximum cannot exceed {_MAX_CONFIGURED_ATTACHMENT_SIZE} bytes",
            path,
        )
    return value


def _extension_list(value: object, path: str) -> tuple[str, ...]:
    result: list[str] = []
    for index, item in enumerate(_require_list(value, path)):
        extension = _require_string(item, f"{path}[{index}]").lower()
        if not extension.startswith(".") or "/" in extension or "\\" in extension:
            raise ConfigurationError(
                "CONFIG_INVALID_ATTACHMENT_EXTENSION",
                "extensions must start with a dot and contain no path separators",
                f"{path}[{index}]",
            )
        result.append(extension)
    return tuple(dict.fromkeys(result))


def _mime_list(value: object, path: str) -> tuple[str, ...]:
    result: list[str] = []
    for index, item in enumerate(_require_list(value, path)):
        mime = _require_string(item, f"{path}[{index}]").lower()
        if not _MIME.fullmatch(mime):
            raise ConfigurationError(
                "CONFIG_INVALID_ATTACHMENT_MIME_TYPE",
                "expected a MIME type such as application/pdf",
                f"{path}[{index}]",
            )
        result.append(mime)
    return tuple(dict.fromkeys(result))


def _parse_attachment_settings(features: dict[str, Any]) -> AttachmentSettings:
    raw = features.get("attachments", False)
    if isinstance(raw, bool):
        return AttachmentSettings(enabled=raw)
    data = _require_mapping(raw, "$.features.attachments")
    return AttachmentSettings(
        enabled=_optional_boolean(data, "enabled", True, "$.features.attachments.enabled"),
        general_record_attachments=_optional_boolean(
            data,
            "general_record_attachments",
            True,
            "$.features.attachments.general_record_attachments",
        ),
        max_size_bytes=_positive_size(
            data.get("max_size_bytes", 10 * 1024 * 1024),
            "$.features.attachments.max_size_bytes",
        ),
        allowed_extensions=_extension_list(
            data.get("allowed_extensions", []), "$.features.attachments.allowed_extensions"
        ),
        allowed_mime_types=_mime_list(
            data.get("allowed_mime_types", []), "$.features.attachments.allowed_mime_types"
        ),
        image_preview=_optional_boolean(
            data, "image_preview", True, "$.features.attachments.image_preview"
        ),
    )


def _parse_attachment_field(data: dict[str, Any], path: str) -> AttachmentFieldDefinition | None:
    raw = data.get("attachment")
    if raw is None:
        return None
    settings = _require_mapping(raw, f"{path}.attachment")
    max_size = settings.get("max_size_bytes")
    preview = settings.get("preview")
    if preview is not None and not isinstance(preview, bool):
        raise ConfigurationError(
            "CONFIG_EXPECTED_BOOLEAN", "expected true or false", f"{path}.attachment.preview"
        )
    return AttachmentFieldDefinition(
        max_size_bytes=(
            _positive_size(max_size, f"{path}.attachment.max_size_bytes")
            if max_size is not None
            else None
        ),
        allowed_extensions=_extension_list(
            settings.get("allowed_extensions", []), f"{path}.attachment.allowed_extensions"
        ),
        allowed_mime_types=_mime_list(
            settings.get("allowed_mime_types", []), f"{path}.attachment.allowed_mime_types"
        ),
        preview=preview,
    )


def _parse_relationship(data: dict[str, Any], path: str) -> RelationshipDefinition:
    raw = data.get("relationship")
    if raw is None:
        flat_keys = {"target_entity", "target_field", "display_field", "on_delete"}
        if any(key in data for key in flat_keys):
            raw = {key: data[key] for key in flat_keys if key in data}
        else:
            raise ConfigurationError(
                "CONFIG_RELATIONSHIP_REQUIRED",
                "relationship fields require relationship metadata",
                f"{path}.relationship",
            )
    relationship = _require_mapping(raw, f"{path}.relationship")
    target_entity = _require_identifier(
        relationship.get("target_entity"), f"{path}.relationship.target_entity"
    )
    target_field_raw = relationship.get("target_field", "_id")
    target_field = (
        "_id"
        if target_field_raw == "_id"
        else _require_identifier(target_field_raw, f"{path}.relationship.target_field")
    )
    display_field_raw = relationship.get("display_field", target_field)
    display_field = (
        "_id"
        if display_field_raw == "_id"
        else _require_identifier(display_field_raw, f"{path}.relationship.display_field")
    )
    on_delete = _require_string(
        relationship.get("on_delete", "restrict"), f"{path}.relationship.on_delete"
    ).lower()
    if on_delete not in SUPPORTED_RELATIONSHIP_DELETE_POLICIES:
        allowed = ", ".join(sorted(SUPPORTED_RELATIONSHIP_DELETE_POLICIES))
        raise ConfigurationError(
            "CONFIG_INVALID_RELATIONSHIP_DELETE_POLICY",
            f"expected one of: {allowed}",
            f"{path}.relationship.on_delete",
        )
    return RelationshipDefinition(
        target_entity=target_entity,
        target_field=target_field,
        display_field=display_field,
        on_delete=on_delete,
    )


def _parse_field(raw: object, path: str) -> FieldDefinition:
    data = _require_mapping(raw, path)
    name = _require_identifier(data.get("name"), f"{path}.name")
    if name in RESERVED_FIELD_NAMES:
        raise ConfigurationError(
            "CONFIG_RESERVED_FIELD_NAME",
            f"{name!r} is reserved by the database engine",
            f"{path}.name",
        )

    field_type = _require_string(data.get("type"), f"{path}.type").lower()
    if field_type not in SUPPORTED_FIELD_TYPES:
        allowed = ", ".join(sorted(SUPPORTED_FIELD_TYPES))
        raise ConfigurationError(
            "CONFIG_UNSUPPORTED_FIELD_TYPE",
            f"unsupported type {field_type!r}; allowed: {allowed}",
            f"{path}.type",
        )

    required = _optional_boolean(data, "required", False, f"{path}.required")
    unique = _optional_boolean(data, "unique", False, f"{path}.unique")
    searchable_default = field_type not in {"file", "image", "computed_field"}
    searchable = _optional_boolean(data, "searchable", searchable_default, f"{path}.searchable")

    label_raw = data.get("label")
    label = None if label_raw is None else _require_string(label_raw, f"{path}.label")

    options_raw = data.get("options", [])
    options_list = _require_list(options_raw, f"{path}.options")
    options = tuple(
        _require_string(option, f"{path}.options[{index}]")
        for index, option in enumerate(options_list)
    )
    if field_type in {"choice", "multi_choice"} and not options:
        raise ConfigurationError(
            "CONFIG_OPTIONS_REQUIRED",
            "choice fields require at least one option",
            f"{path}.options",
        )

    default = data.get("default")
    if field_type == "computed_field" and (required or unique or default is not None):
        raise ConfigurationError(
            "CONFIG_INVALID_COMPUTED_FIELD",
            "computed fields cannot be required, unique, or have stored defaults",
            path,
        )
    if field_type in {"file", "image"} and (default is not None or unique or searchable):
        raise ConfigurationError(
            "CONFIG_INVALID_ATTACHMENT_FIELD",
            "file/image fields cannot have defaults, uniqueness, or text-search indexing",
            path,
        )

    relationship = _parse_relationship(data, path) if field_type == "relationship" else None
    if field_type != "relationship" and (
        "relationship" in data
        or any(
            key in data for key in ("target_entity", "target_field", "display_field", "on_delete")
        )
    ):
        raise ConfigurationError(
            "CONFIG_RELATIONSHIP_METADATA_ON_NON_RELATIONSHIP",
            "relationship metadata is only valid on fields with type 'relationship'",
            path,
        )
    if relationship and relationship.on_delete == "set_null" and required:
        raise ConfigurationError(
            "CONFIG_SET_NULL_REQUIRES_OPTIONAL_FIELD",
            "on_delete 'set_null' cannot be used on a required relationship",
            path,
        )
    if relationship and default is not None:
        raise ConfigurationError(
            "CONFIG_RELATIONSHIP_DEFAULT_UNSUPPORTED",
            "relationship defaults are not supported; create the referenced record explicitly",
            f"{path}.default",
        )

    attachment = _parse_attachment_field(data, path) if field_type in {"file", "image"} else None
    if field_type not in {"file", "image"} and "attachment" in data:
        raise ConfigurationError(
            "CONFIG_ATTACHMENT_METADATA_ON_NON_ATTACHMENT",
            "attachment metadata is only valid on file and image fields",
            f"{path}.attachment",
        )

    return FieldDefinition(
        name=name,
        field_type=field_type,
        required=required,
        label=label,
        options=options,
        default=default,
        unique=unique,
        searchable=searchable,
        relationship=relationship,
        attachment=attachment,
    )


def _parse_entity(raw: object, path: str) -> EntityDefinition:
    data = _require_mapping(raw, path)
    name = _require_identifier(data.get("name"), f"{path}.name")
    label = _require_string(data.get("label", name.replace("_", " ").title()), f"{path}.label")
    raw_fields = _require_list(data.get("fields"), f"{path}.fields")
    if not raw_fields:
        raise ConfigurationError(
            "CONFIG_FIELDS_REQUIRED", "an entity needs at least one field", f"{path}.fields"
        )

    fields = tuple(
        _parse_field(field, f"{path}.fields[{index}]") for index, field in enumerate(raw_fields)
    )
    names = [field.name for field in fields]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ConfigurationError(
            "CONFIG_DUPLICATE_FIELD",
            f"duplicate field names: {', '.join(duplicates)}",
            f"{path}.fields",
        )
    return EntityDefinition(name=name, label=label, fields=fields)


def _resolve_relationships(entities: tuple[EntityDefinition, ...]) -> tuple[EntityDefinition, ...]:
    entity_map = {entity.name: entity for entity in entities}
    resolved_entities: list[EntityDefinition] = []
    for entity_index, entity in enumerate(entities):
        resolved_fields: list[FieldDefinition] = []
        for field_index, field in enumerate(entity.fields):
            relationship = field.relationship
            if relationship is None:
                resolved_fields.append(field)
                continue
            path = f"$.entities[{entity_index}].fields[{field_index}].relationship"
            target_entity = entity_map.get(relationship.target_entity)
            if target_entity is None:
                raise ConfigurationError(
                    "CONFIG_RELATIONSHIP_TARGET_ENTITY_NOT_FOUND",
                    f"target entity {relationship.target_entity!r} does not exist",
                    f"{path}.target_entity",
                )

            if relationship.target_field == "_id":
                target_field_type = "integer"
            else:
                try:
                    target_field = target_entity.field(relationship.target_field)
                except KeyError as exc:
                    raise ConfigurationError(
                        "CONFIG_RELATIONSHIP_TARGET_FIELD_NOT_FOUND",
                        f"target field {relationship.target_entity}.{relationship.target_field} does not exist",
                        f"{path}.target_field",
                    ) from exc
                if not target_field.unique:
                    raise ConfigurationError(
                        "CONFIG_RELATIONSHIP_TARGET_FIELD_NOT_UNIQUE",
                        "target_field must be _id or a field declared unique",
                        f"{path}.target_field",
                    )
                if target_field.field_type in _UNSUPPORTED_RELATIONSHIP_TARGET_TYPES:
                    raise ConfigurationError(
                        "CONFIG_RELATIONSHIP_TARGET_FIELD_UNSUPPORTED",
                        f"cannot target field type {target_field.field_type!r}",
                        f"{path}.target_field",
                    )
                target_field_type = target_field.field_type

            if relationship.display_field != "_id":
                try:
                    display_field = target_entity.field(relationship.display_field)
                except KeyError as exc:
                    raise ConfigurationError(
                        "CONFIG_RELATIONSHIP_DISPLAY_FIELD_NOT_FOUND",
                        f"display field {relationship.target_entity}.{relationship.display_field} does not exist",
                        f"{path}.display_field",
                    ) from exc
                if display_field.field_type == "computed_field":
                    raise ConfigurationError(
                        "CONFIG_RELATIONSHIP_DISPLAY_FIELD_UNSUPPORTED",
                        "computed fields cannot be used as relationship display fields",
                        f"{path}.display_field",
                    )

            resolved_relationship = replace(relationship, target_field_type=target_field_type)
            resolved_fields.append(replace(field, relationship=resolved_relationship))
        resolved_entities.append(replace(entity, fields=tuple(resolved_fields)))
    return tuple(resolved_entities)


def parse_application_definition(raw: object) -> ApplicationDefinition:
    """Parse a Python object into a validated application definition."""

    root = _require_mapping(raw, "$")
    schema_version = root.get("schema_version")
    if not isinstance(schema_version, int) or isinstance(schema_version, bool):
        raise ConfigurationError(
            "CONFIG_INVALID_SCHEMA_VERSION", "schema_version must be an integer", "$.schema_version"
        )
    if schema_version != 1:
        raise ConfigurationError(
            "CONFIG_UNSUPPORTED_SCHEMA_VERSION",
            "only schema_version 1 is supported",
            "$.schema_version",
        )

    app = _require_mapping(root.get("application"), "$.application")
    name = _require_string(app.get("name"), "$.application.name")
    package = _require_identifier(app.get("package"), "$.application.package")
    description = _require_string(
        app.get("description", "No description supplied."), "$.application.description"
    )
    theme = _require_identifier(app.get("theme", "clean_light"), "$.application.theme")

    raw_entities = _require_list(root.get("entities"), "$.entities")
    if not raw_entities:
        raise ConfigurationError(
            "CONFIG_ENTITIES_REQUIRED", "at least one entity is required", "$.entities"
        )
    parsed_entities = tuple(
        _parse_entity(entity, f"$.entities[{index}]") for index, entity in enumerate(raw_entities)
    )
    entity_names = [entity.name for entity in parsed_entities]
    duplicates = sorted({name for name in entity_names if entity_names.count(name) > 1})
    if duplicates:
        raise ConfigurationError(
            "CONFIG_DUPLICATE_ENTITY",
            f"duplicate entity names: {', '.join(duplicates)}",
            "$.entities",
        )
    entities = _resolve_relationships(parsed_entities)

    features = _require_mapping(root.get("features", {}), "$.features")
    attachment_settings = _parse_attachment_settings(features)
    if any(field.field_type in {"file", "image"} for entity in entities for field in entity.fields):
        attachment_settings = replace(attachment_settings, enabled=True)

    return ApplicationDefinition(
        schema_version=schema_version,
        name=name,
        package=package,
        description=description,
        theme=theme,
        entities=entities,
        features=features,
        attachments=attachment_settings,
    )


def load_application_definition(path: str | Path) -> ApplicationDefinition:
    """Load a UTF-8 JSON file and validate it."""

    config_path = Path(path)
    if not config_path.is_file():
        raise ConfigurationError(
            "CONFIG_FILE_NOT_FOUND", f"file does not exist: {config_path}", "$"
        )
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except UnicodeDecodeError as exc:
        raise ConfigurationError(
            "CONFIG_ENCODING_ERROR", "configuration must be UTF-8", "$"
        ) from exc
    except json.JSONDecodeError as exc:
        raise ConfigurationError(
            "CONFIG_INVALID_JSON", exc.msg, f"$ (line {exc.lineno}, column {exc.colno})"
        ) from exc
    return parse_application_definition(raw)
