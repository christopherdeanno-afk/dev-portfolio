"""Typed application-definition models used by the working generic engine."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

SUPPORTED_FIELD_TYPES = frozenset(
    {
        "text",
        "long_text",
        "integer",
        "decimal",
        "currency",
        "boolean",
        "date",
        "datetime",
        "email",
        "phone",
        "url",
        "choice",
        "multi_choice",
        "tags",
        "file",
        "image",
        "relationship",
        "computed_field",
    }
)

SUPPORTED_RELATIONSHIP_DELETE_POLICIES = frozenset({"restrict", "cascade", "set_null"})
RESERVED_FIELD_NAMES = frozenset({"_id", "_created_at", "_updated_at"})


@dataclass(frozen=True, slots=True)
class RelationshipDefinition:
    """Validated relationship metadata attached to a relationship field."""

    target_entity: str
    target_field: str = "_id"
    display_field: str = "_id"
    on_delete: str = "restrict"
    target_field_type: str = "integer"


@dataclass(frozen=True, slots=True)
class AttachmentFieldDefinition:
    """Optional field-level overrides for ``file`` and ``image`` fields."""

    max_size_bytes: int | None = None
    allowed_extensions: tuple[str, ...] = ()
    allowed_mime_types: tuple[str, ...] = ()
    preview: bool | None = None


@dataclass(frozen=True, slots=True)
class AttachmentSettings:
    """Application-wide attachment policy.

    Empty allow-lists mean "no application-wide restriction". Image fields still
    perform signature validation and use the image defaults when they do not
    declare their own allow-lists.
    """

    enabled: bool = False
    general_record_attachments: bool = True
    max_size_bytes: int = 10 * 1024 * 1024
    allowed_extensions: tuple[str, ...] = ()
    allowed_mime_types: tuple[str, ...] = ()
    image_preview: bool = True


@dataclass(frozen=True, slots=True)
class FieldDefinition:
    name: str
    field_type: str
    required: bool = False
    label: str | None = None
    options: tuple[str, ...] = ()
    default: Any = None
    unique: bool = False
    searchable: bool = True
    relationship: RelationshipDefinition | None = None
    attachment: AttachmentFieldDefinition | None = None


@dataclass(frozen=True, slots=True)
class EntityDefinition:
    name: str
    label: str
    fields: tuple[FieldDefinition, ...]

    def field(self, name: str) -> FieldDefinition:
        for field in self.fields:
            if field.name == name:
                return field
        raise KeyError(name)


@dataclass(frozen=True, slots=True)
class ApplicationDefinition:
    schema_version: int
    name: str
    package: str
    description: str
    theme: str
    entities: tuple[EntityDefinition, ...]
    features: Mapping[str, Any]
    attachments: AttachmentSettings = AttachmentSettings()

    def entity(self, name: str) -> EntityDefinition:
        for entity in self.entities:
            if entity.name == name:
                return entity
        raise KeyError(name)
