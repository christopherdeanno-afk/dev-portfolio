"""Portable JSON and CSV export/import for generic applications."""

from __future__ import annotations

import csv
import json
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from python_application_starter_kit.generic_app_engine.configuration.models import (
    ApplicationDefinition,
)
from python_application_starter_kit.generic_app_engine.services import GenericApplication
from python_application_starter_kit.generic_app_engine.validation import normalize_value


class ImportExportError(RuntimeError):
    pass


def _iter_records(
    application: GenericApplication,
    entity_name: str,
    *,
    page_size: int = 1000,
) -> Iterator[dict[str, Any]]:
    repository = application.repository(entity_name)
    offset = 0
    while True:
        page = repository.list(limit=page_size, offset=offset)
        if not page:
            return
        yield from page
        offset += len(page)


def _portable_record(application: GenericApplication, entity_name: str, record: Mapping[str, Any]) -> dict[str, Any]:
    """Remove binary attachment IDs from portable record exports.

    Attachment metadata is exported separately for human/reference purposes, but
    JSON/CSV exports do not contain binary files and therefore cannot recreate
    attachment links. Full-fidelity transfer uses backup/restore.
    """

    entity = application.definition.entity(entity_name)
    result = dict(record)
    for field in entity.fields:
        if field.field_type in {"file", "image"}:
            result[field.name] = None
    return result


def _attachment_metadata(application: GenericApplication) -> list[dict[str, Any]]:
    with application.database.connection() as connection:
        rows = connection.execute(
            "SELECT * FROM _starter_kit_attachments ORDER BY entity, record_id, _id"
        ).fetchall()
    return [
        {**dict(row), "binary_included": False}
        for row in rows
    ]


def export_json(application: GenericApplication, output: str | Path) -> Path:
    path = Path(output).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload: dict[str, Any] = {
        "format": "python-application-starter-kit-export-v1",
        "application": {
            "name": application.definition.name,
            "package": application.definition.package,
            "schema_version": application.definition.schema_version,
        },
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
        "attachment_transfer": "metadata_only; binary files require backup/restore",
        "attachment_metadata": _attachment_metadata(application),
        "entities": {
            entity.name: [
                _portable_record(application, entity.name, record)
                for record in _iter_records(application, entity.name)
            ]
            for entity in application.definition.entities
        },
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def export_csv(application: GenericApplication, output_directory: str | Path) -> Path:
    directory = Path(output_directory).expanduser().resolve()
    directory.mkdir(parents=True, exist_ok=True)
    manifest = {
        "format": "python-application-starter-kit-csv-export-v1",
        "application": application.definition.name,
        "package": application.definition.package,
        "schema_version": application.definition.schema_version,
        "exported_at_utc": datetime.now(timezone.utc).isoformat(),
        "files": [],
        "attachment_transfer": "metadata_only; binary files require backup/restore",
        "attachment_metadata": _attachment_metadata(application),
    }
    for entity in application.definition.entities:
        columns = ["_id", "_created_at", "_updated_at", *(field.name for field in entity.fields)]
        target = directory / f"{entity.name}.csv"
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            for record in _iter_records(application, entity.name):
                record = _portable_record(application, entity.name, record)
                row = {
                    key: json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (list, dict))
                    else value
                    for key, value in record.items()
                }
                writer.writerow(row)
        manifest["files"].append(target.name)
    (directory / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    return directory


def load_json_export(path: str | Path) -> Mapping[str, Any]:
    source = Path(path).expanduser().resolve()
    try:
        raw = json.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ImportExportError(f"import file does not exist: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ImportExportError(
            f"invalid JSON import at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
    if not isinstance(raw, dict) or raw.get("format") != "python-application-starter-kit-export-v1":
        raise ImportExportError("unsupported or missing export format marker")
    return raw


def _source_id(value: Any, location: str) -> int | None:
    if value in {None, ""}:
        return None
    if isinstance(value, bool):
        raise ImportExportError(f"{location} _id must be a positive integer")
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise ImportExportError(f"{location} _id must be a positive integer") from exc
    if result < 1:
        raise ImportExportError(f"{location} _id must be a positive integer")
    return result


def _json_records(
    application: GenericApplication,
    source: str | Path,
) -> dict[str, list[Mapping[str, Any]]]:
    raw = load_json_export(source)
    entities_raw = raw.get("entities")
    if not isinstance(entities_raw, dict):
        raise ImportExportError("export has no entities object")
    result: dict[str, list[Mapping[str, Any]]] = {}
    for entity in application.definition.entities:
        records = entities_raw.get(entity.name, [])
        if not isinstance(records, list):
            raise ImportExportError(f"entity {entity.name!r} must contain an array")
        clean_records: list[Mapping[str, Any]] = []
        allowed = {field.name for field in entity.fields if field.field_type != "computed_field"}
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                raise ImportExportError(f"{entity.name}[{index}] must be an object")
            clean: dict[str, Any] = {key: value for key, value in record.items() if key in allowed}
            for field in entity.fields:
                if field.field_type not in {"file", "image"}:
                    continue
                supplied = clean.pop(field.name, None)
                if supplied not in {None, ""}:
                    raise ImportExportError(
                        "ATTACHMENT_BINARY_NOT_IMPORTABLE: JSON/CSV imports cannot recreate "
                        f"{entity.name}.{field.name}; use backup/restore for binary attachments"
                    )
                if field.required:
                    raise ImportExportError(
                        "ATTACHMENT_REQUIRED_BINARY_MISSING: importing this entity requires "
                        f"a binary upload for {entity.name}.{field.name}; use backup/restore"
                    )
            source_id = _source_id(record.get("_id"), f"{entity.name}[{index}]")
            if source_id is not None:
                clean["_id"] = source_id
            clean_records.append(clean)
        result[entity.name] = clean_records
    return result


def _load_csv_manifest(directory: Path) -> Mapping[str, Any]:
    manifest_path = directory / "manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ImportExportError(f"CSV import directory has no manifest: {manifest_path}") from exc
    except json.JSONDecodeError as exc:
        raise ImportExportError(f"CSV manifest is invalid JSON: {exc.msg}") from exc
    if (
        not isinstance(manifest, dict)
        or manifest.get("format") != "python-application-starter-kit-csv-export-v1"
    ):
        raise ImportExportError("unsupported or missing CSV export format marker")
    return manifest


def _csv_records(
    application: GenericApplication,
    source: str | Path,
) -> dict[str, list[Mapping[str, Any]]]:
    directory = Path(source).expanduser().resolve()
    if not directory.is_dir():
        raise ImportExportError(f"CSV import source is not a directory: {directory}")
    manifest = _load_csv_manifest(directory)
    listed_files = manifest.get("files")
    if not isinstance(listed_files, list) or not all(isinstance(item, str) for item in listed_files):
        raise ImportExportError("CSV manifest files must be a string array")

    result: dict[str, list[Mapping[str, Any]]] = {}
    for entity in application.definition.entities:
        filename = f"{entity.name}.csv"
        if filename not in listed_files:
            result[entity.name] = []
            continue
        path = directory / filename
        if not path.is_file():
            raise ImportExportError(f"CSV manifest lists a missing file: {path}")
        allowed = {field.name: field for field in entity.fields if field.field_type != "computed_field"}
        records: list[Mapping[str, Any]] = []
        with path.open("r", newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ImportExportError(f"CSV file has no header: {path}")
            unknown = sorted(
                set(reader.fieldnames) - set(allowed) - {"_id", "_created_at", "_updated_at"}
            )
            if unknown:
                raise ImportExportError(
                    f"CSV file {filename} has unknown columns: {', '.join(unknown)}"
                )
            for row_number, row in enumerate(reader, start=2):
                payload: dict[str, Any] = {}
                source_id = _source_id(row.get("_id"), f"{filename} row {row_number}")
                if source_id is not None:
                    payload["_id"] = source_id
                for name, field in allowed.items():
                    raw_value = row.get(name)
                    if field.field_type in {"file", "image"}:
                        if raw_value not in {None, ""}:
                            raise ImportExportError(
                                "ATTACHMENT_BINARY_NOT_IMPORTABLE: JSON/CSV imports cannot recreate "
                                f"{entity.name}.{name}; use backup/restore for binary attachments"
                            )
                        if field.required:
                            raise ImportExportError(
                                "ATTACHMENT_REQUIRED_BINARY_MISSING: importing this entity requires "
                                f"a binary upload for {entity.name}.{name}; use backup/restore"
                            )
                        payload[name] = None
                    elif raw_value in {None, ""}:
                        payload[name] = None
                    elif field.field_type in {"tags", "multi_choice"}:
                        try:
                            payload[name] = json.loads(raw_value)
                        except json.JSONDecodeError as exc:
                            raise ImportExportError(
                                f"{filename} row {row_number} field {name} is not a JSON array"
                            ) from exc
                    else:
                        payload[name] = raw_value
                records.append(payload)
        result[entity.name] = records
    return result


def _dependency_order(definition: ApplicationDefinition) -> list[str]:
    """Return parent-first entity order or reject relationship cycles loudly."""

    names = [entity.name for entity in definition.entities]
    dependencies: dict[str, set[str]] = {name: set() for name in names}
    for entity in definition.entities:
        for field in entity.fields:
            if field.relationship is not None:
                dependencies[entity.name].add(field.relationship.target_entity)

    order: list[str] = []
    remaining = {name: set(values) for name, values in dependencies.items()}
    while remaining:
        ready = [name for name in names if name in remaining and not remaining[name]]
        if not ready:
            cycle = ", ".join(sorted(remaining))
            raise ImportExportError(
                "RELATIONSHIP_IMPORT_CYCLE_UNSUPPORTED: relationship-aware import cannot "
                f"currently remap cyclic or self-referencing entity dependencies: {cycle}. "
                "No records were imported. Break the cycle, import manually with reviewed IDs, "
                "or implement a two-phase cyclic importer."
            )
        for name in ready:
            order.append(name)
            remaining.pop(name)
            for values in remaining.values():
                values.discard(name)
    return order


def _remap_relationships(
    application: GenericApplication,
    entity_name: str,
    payload: dict[str, Any],
    id_maps: Mapping[str, Mapping[int, int]],
    *,
    replace: bool,
    allow_existing_relationship_ids: bool,
) -> None:
    entity = application.definition.entity(entity_name)
    for field in entity.fields:
        relationship = field.relationship
        if relationship is None or field.name not in payload or payload[field.name] is None:
            continue
        value = normalize_value(field, payload[field.name])
        if relationship.target_field != "_id":
            payload[field.name] = value
            continue
        source_target_id = int(value)
        mapped = id_maps.get(relationship.target_entity, {}).get(source_target_id)
        if mapped is not None:
            payload[field.name] = mapped
            continue
        target_repository = application.repository(relationship.target_entity)
        if (
            not replace
            and allow_existing_relationship_ids
            and target_repository.exists_by_field("_id", source_target_id)
        ):
            payload[field.name] = source_target_id
            continue
        permission = (
            "Existing numeric target IDs are disabled by default. Pass "
            "--allow-existing-relationship-ids only after confirming the import was created "
            "for this exact destination database."
            if not allow_existing_relationship_ids
            else "The explicitly permitted existing target was not found."
        )
        raise ImportExportError(
            "UNRESOLVED_RELATIONSHIP_IMPORT: "
            f"{entity_name}.{field.name} references source "
            f"{relationship.target_entity} ID {source_target_id}, but that source ID was not "
            f"imported. {permission} The entire import was rolled back."
        )


def _import_records(
    application: GenericApplication,
    records_by_entity: Mapping[str, list[Mapping[str, Any]]],
    *,
    replace: bool,
    allow_existing_relationship_ids: bool,
) -> dict[str, int]:
    application.initialize()
    order = _dependency_order(application.definition)
    counts: dict[str, int] = {}
    id_maps: dict[str, dict[int, int]] = {name: {} for name in order}
    with application.database.transaction() as connection:
        connection.execute("PRAGMA defer_foreign_keys = ON")
        if replace:
            for entity_name in reversed(order):
                application.repository(entity_name).clear_in_transaction(connection)

        for entity_name in order:
            repository = application.repository(entity_name)
            records = records_by_entity.get(entity_name, [])
            for index, raw_record in enumerate(records):
                payload = dict(raw_record)
                source_id = _source_id(payload.pop("_id", None), f"{entity_name}[{index}]")
                if source_id is not None and source_id in id_maps[entity_name]:
                    raise ImportExportError(
                        f"DUPLICATE_SOURCE_ID: {entity_name} contains source ID {source_id} more than once"
                    )
                _remap_relationships(
                    application,
                    entity_name,
                    payload,
                    id_maps,
                    replace=replace,
                    allow_existing_relationship_ids=allow_existing_relationship_ids,
                )
                new_id = repository.create_in_transaction(connection, payload)
                if source_id is not None:
                    id_maps[entity_name][source_id] = new_id
            counts[entity_name] = len(records)
    return counts



def import_mapping(
    application: GenericApplication,
    records_by_entity: Mapping[str, list[Mapping[str, Any]]],
    *,
    replace: bool = False,
    allow_existing_relationship_ids: bool = False,
) -> dict[str, int]:
    """Import an in-memory entity mapping with safe relationship ID remapping.

    Numeric source IDs must be included in the import so they can be remapped. Append
    imports may deliberately reuse IDs already present in the destination database only
    when ``allow_existing_relationship_ids`` is explicitly enabled.
    """

    known = {entity.name for entity in application.definition.entities}
    unknown = sorted(set(records_by_entity) - known)
    if unknown:
        raise ImportExportError(f"unknown entities in import mapping: {', '.join(unknown)}")
    cleaned: dict[str, list[Mapping[str, Any]]] = {}
    for entity in application.definition.entities:
        raw_records = records_by_entity.get(entity.name, [])
        if not isinstance(raw_records, list):
            raise ImportExportError(f"entity {entity.name!r} must contain an array")
        records: list[Mapping[str, Any]] = []
        for index, record in enumerate(raw_records):
            if not isinstance(record, Mapping):
                raise ImportExportError(f"{entity.name}[{index}] must be an object")
            records.append(dict(record))
        cleaned[entity.name] = records
    return _import_records(
        application,
        cleaned,
        replace=replace,
        allow_existing_relationship_ids=allow_existing_relationship_ids,
    )

def import_json(
    application: GenericApplication,
    source: str | Path,
    *,
    replace: bool = False,
    allow_existing_relationship_ids: bool = False,
) -> dict[str, int]:
    return _import_records(
        application,
        _json_records(application, source),
        replace=replace,
        allow_existing_relationship_ids=allow_existing_relationship_ids,
    )


def import_csv(
    application: GenericApplication,
    source: str | Path,
    *,
    replace: bool = False,
    allow_existing_relationship_ids: bool = False,
) -> dict[str, int]:
    return _import_records(
        application,
        _csv_records(application, source),
        replace=replace,
        allow_existing_relationship_ids=allow_existing_relationship_ids,
    )
