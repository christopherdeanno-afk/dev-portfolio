"""Runtime value validation and storage normalization."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any
from urllib.parse import urlparse

from rowfoundry.generic_app_engine.configuration.models import (
    EntityDefinition,
    FieldDefinition,
)

_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class ValidationError(ValueError):
    """Raised when record data does not satisfy its entity definition."""

    def __init__(self, code: str, message: str, field: str | None = None) -> None:
        self.code = code
        self.message = message
        self.field = field
        prefix = f"{field}: " if field else ""
        super().__init__(f"{code}: {prefix}{message}")

    def to_dict(self) -> dict[str, str | None]:
        return {"code": self.code, "field": self.field, "message": self.message}


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _default_value(field: FieldDefinition) -> Any:
    if field.default == "$now":
        return utc_now()
    if field.default == "$today":
        return date.today().isoformat()
    return field.default


def _normalize_sequence(value: Any, field: FieldDefinition) -> list[str]:
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            parsed = [part.strip() for part in value.split(",") if part.strip()]
        value = parsed
    if not isinstance(value, (list, tuple, set)):
        raise ValidationError(
            "INVALID_LIST", "expected a list or comma-separated string", field.name
        )
    result = [str(item).strip() for item in value if str(item).strip()]
    if field.field_type == "multi_choice":
        invalid = sorted(set(result) - set(field.options))
        if invalid:
            raise ValidationError(
                "INVALID_CHOICE", f"unsupported values: {', '.join(invalid)}", field.name
            )
    return result


def normalize_value(field: FieldDefinition, value: Any) -> Any:
    """Normalize one input value to a SQLite-compatible representation."""

    if value is None or value == "":
        if field.required:
            raise ValidationError("REQUIRED_FIELD", "a value is required", field.name)
        return None

    kind = field.field_type
    try:
        if kind in {"text", "long_text", "phone"}:
            return str(value)
        if kind in {"file", "image"}:
            if isinstance(value, bool):
                raise ValueError
            attachment_id = int(value)
            if attachment_id < 1:
                raise ValueError
            return attachment_id
        if kind == "email":
            result = str(value).strip()
            if not _EMAIL.fullmatch(result):
                raise ValidationError("INVALID_EMAIL", "expected a valid email address", field.name)
            return result
        if kind == "url":
            result = str(value).strip()
            parsed = urlparse(result)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValidationError("INVALID_URL", "expected an http or https URL", field.name)
            return result
        if kind == "integer":
            if isinstance(value, bool):
                raise ValueError
            return int(value)
        if kind in {"decimal", "currency"}:
            decimal_value = Decimal(str(value))
            if not decimal_value.is_finite():
                raise ValueError
            return str(decimal_value)
        if kind == "boolean":
            if isinstance(value, bool):
                return 1 if value else 0
            if isinstance(value, int) and value in {0, 1}:
                return value
            if isinstance(value, str):
                lowered = value.strip().lower()
                if lowered in {"true", "yes", "1", "on"}:
                    return 1
                if lowered in {"false", "no", "0", "off"}:
                    return 0
            raise ValueError
        if kind == "date":
            if isinstance(value, date) and not isinstance(value, datetime):
                return value.isoformat()
            return date.fromisoformat(str(value)).isoformat()
        if kind == "datetime":
            if isinstance(value, datetime):
                parsed_dt = value
            else:
                parsed_dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            if parsed_dt.tzinfo is None:
                parsed_dt = parsed_dt.replace(tzinfo=UTC)
            return parsed_dt.isoformat()
        if kind == "choice":
            result = str(value)
            if result not in field.options:
                raise ValidationError(
                    "INVALID_CHOICE",
                    f"expected one of: {', '.join(field.options)}",
                    field.name,
                )
            return result
        if kind in {"multi_choice", "tags"}:
            return json.dumps(_normalize_sequence(value, field), ensure_ascii=False)
        if kind == "relationship":
            relationship = field.relationship
            if relationship is None:
                raise ValidationError(
                    "INVALID_RELATIONSHIP_CONFIGURATION",
                    "relationship metadata is missing",
                    field.name,
                )
            target_type = relationship.target_field_type
            target_field = FieldDefinition(
                name=field.name, field_type=target_type, required=field.required
            )
            normalized = normalize_value(target_field, value)
            if relationship.target_field == "_id" and (
                not isinstance(normalized, int) or normalized < 1
            ):
                raise ValueError
            return normalized
        if kind == "computed_field":
            raise ValidationError(
                "READ_ONLY_FIELD", "computed fields cannot be written", field.name
            )
    except (ValueError, TypeError, InvalidOperation) as exc:
        if isinstance(exc, ValidationError):
            raise
        raise ValidationError("INVALID_VALUE", f"invalid {kind} value", field.name) from exc
    raise ValidationError("UNSUPPORTED_FIELD_TYPE", f"unsupported type {kind}", field.name)


def normalize_record(
    entity: EntityDefinition,
    values: Mapping[str, Any],
    *,
    partial: bool = False,
    defer_attachment_fields: bool = False,
) -> dict[str, Any]:
    """Validate a complete create payload or a partial update payload."""

    known = {field.name for field in entity.fields}
    unknown = sorted(set(values) - known)
    if unknown:
        raise ValidationError("UNKNOWN_FIELDS", f"unknown fields: {', '.join(unknown)}")

    normalized: dict[str, Any] = {}
    for field in entity.fields:
        if field.field_type == "computed_field":
            if field.name in values:
                raise ValidationError(
                    "READ_ONLY_FIELD", "computed fields cannot be written", field.name
                )
            continue
        if field.name in values:
            normalized[field.name] = normalize_value(field, values[field.name])
            continue
        if partial:
            continue
        default = _default_value(field)
        if default is not None:
            normalized[field.name] = normalize_value(field, default)
        elif field.required and not (
            defer_attachment_fields and field.field_type in {"file", "image"}
        ):
            raise ValidationError("REQUIRED_FIELD", "a value is required", field.name)
        else:
            normalized[field.name] = None
    return normalized


def deserialize_value(field: FieldDefinition, value: Any) -> Any:
    if value is None:
        return None
    if field.field_type == "boolean":
        return bool(value)
    if field.field_type in {"multi_choice", "tags"}:
        try:
            parsed = json.loads(value)
        except (TypeError, json.JSONDecodeError):
            return []
        return parsed if isinstance(parsed, list) else []
    return value
