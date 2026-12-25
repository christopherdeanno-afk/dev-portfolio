"""Command-line interface for the working configuration-driven application engine."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from rowfoundry.generic_app_engine.attachments import AttachmentError
from rowfoundry.generic_app_engine.backup_restore import (
    BackupError,
    create_backup,
    inspect_backup,
    restore_backup,
)
from rowfoundry.generic_app_engine.configuration import (
    ConfigurationError,
    load_application_definition,
)
from rowfoundry.generic_app_engine.diagnostics import logic_path
from rowfoundry.generic_app_engine.health_checks import run_health_checks
from rowfoundry.generic_app_engine.import_export import (
    ImportExportError,
    export_csv,
    export_json,
    import_csv,
    import_json,
)
from rowfoundry.generic_app_engine.repositories import (
    RecordNotFoundError,
    RepositoryError,
)
from rowfoundry.generic_app_engine.services import (
    GenericApplication,
    UnknownEntityError,
)
from rowfoundry.generic_app_engine.validation import ValidationError
from rowfoundry.generic_app_engine.web_ui import WebUIError, run_web_ui
from rowfoundry.status import (
    COMPLETED_FEATURES,
    NOT_IMPLEMENTED,
    PARTIAL_FEATURES,
    PRODUCT_STATUS,
)
from rowfoundry.template_builder.generator import GenerationError


def _common_runtime_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--config", type=Path, required=True, help="Application JSON config.")
    parser.add_argument(
        "--database",
        type=Path,
        help="SQLite path. Default: CONFIG_DIR/var/data/PACKAGE.sqlite3",
    )
    return parser


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rowfoundry",
        description="Build and operate local SQLite applications from validated JSON definitions.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("status", help="Show exactly what works, is partial, and is missing.")
    subparsers.add_parser("doctor", help="Check the Python runtime and package import.")

    validate = subparsers.add_parser("validate-config", help="Validate an application config.")
    validate.add_argument("path", type=Path)
    validate.add_argument("--json", action="store_true", dest="json_output")

    runtime = _common_runtime_parser()
    subparsers.add_parser("init-db", parents=[runtime], help="Create/update the SQLite schema.")
    subparsers.add_parser("health", parents=[runtime], help="Run runtime health checks.")
    subparsers.add_parser("logic-path", parents=[runtime], help="Print the execution/data path.")
    subparsers.add_parser("schema", parents=[runtime], help="Print entities and field definitions.")

    serve = subparsers.add_parser(
        "serve", parents=[runtime], help="Run the local browser interface."
    )
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.add_argument("--open-browser", action="store_true")
    serve.add_argument(
        "--allow-remote",
        action="store_true",
        help=(
            "DANGER: permit binding beyond loopback. The built-in server has no "
            "authentication or user permissions."
        ),
    )

    create = subparsers.add_parser("create", parents=[runtime], help="Create one record.")
    create.add_argument("entity")
    _add_payload_arguments(create)

    show = subparsers.add_parser("show", parents=[runtime], help="Show one record as JSON.")
    show.add_argument("entity")
    show.add_argument("record_id", type=int)

    update = subparsers.add_parser("update", parents=[runtime], help="Update one record.")
    update.add_argument("entity")
    update.add_argument("record_id", type=int)
    _add_payload_arguments(update)

    delete = subparsers.add_parser("delete", parents=[runtime], help="Delete one record.")
    delete.add_argument("entity")
    delete.add_argument("record_id", type=int)
    delete.add_argument("--yes", action="store_true", help="Required destructive confirmation.")

    listing = subparsers.add_parser("list", parents=[runtime], help="List/search records.")
    listing.add_argument("entity")
    listing.add_argument("--search")
    listing.add_argument("--filter", action="append", default=[], metavar="FIELD=VALUE")
    listing.add_argument("--sort", default="_id")
    listing.add_argument("--desc", action="store_true")
    listing.add_argument("--limit", type=int, default=100)
    listing.add_argument("--offset", type=int, default=0)

    count = subparsers.add_parser("count", parents=[runtime], help="Count records.")
    count.add_argument("entity")
    count.add_argument("--filter", action="append", default=[], metavar="FIELD=VALUE")

    clear = subparsers.add_parser(
        "clear", parents=[runtime], help="Delete every record in an entity."
    )
    clear.add_argument("entity")
    clear.add_argument("--yes", action="store_true", help="Required destructive confirmation.")

    export = subparsers.add_parser("export", parents=[runtime], help="Export all entities.")
    export.add_argument("--format", choices=("json", "csv"), default="json")
    export.add_argument("--output", type=Path, required=True)

    import_command = subparsers.add_parser(
        "import",
        parents=[runtime],
        help="Import a JSON export file or CSV export directory.",
    )
    import_command.add_argument("--input", type=Path, required=True)
    import_command.add_argument("--format", choices=("auto", "json", "csv"), default="auto")
    import_command.add_argument("--replace", action="store_true")
    import_command.add_argument(
        "--allow-existing-relationship-ids",
        action="store_true",
        help=(
            "Permit append imports to bind numeric relationship IDs to records already "
            "present in this exact destination database. Disabled by default to prevent "
            "accidental cross-database ID collisions."
        ),
    )

    backup = subparsers.add_parser(
        "backup", parents=[runtime], help="Create a validated ZIP backup."
    )
    backup.add_argument("--output", type=Path, required=True)
    backup.add_argument("--attachments", type=Path)

    inspect = subparsers.add_parser("inspect-backup", help="Validate and show backup metadata.")
    inspect.add_argument("--input", type=Path, required=True)

    restore = subparsers.add_parser(
        "restore", parents=[runtime], help="Restore a validated backup."
    )
    restore.add_argument("--input", type=Path, required=True)
    restore.add_argument("--attachments", type=Path)
    restore.add_argument("--yes", action="store_true", help="Required destructive confirmation.")
    restore.add_argument(
        "--allow-definition-mismatch",
        action="store_true",
        help=(
            "DANGER: restore a backup whose validated application definition differs "
            "from the current config. Intended only for a reviewed migration."
        ),
    )

    attach = subparsers.add_parser(
        "attach", parents=[runtime], help="Copy a file into attachment storage."
    )
    attach.add_argument("entity")
    attach.add_argument("record_id", type=int)
    attach.add_argument("source", type=Path)
    attach.add_argument("--field", help="Optional configured file/image field name.")
    attach.add_argument("--attachments", type=Path)

    attachments = subparsers.add_parser(
        "list-attachments", parents=[runtime], help="List files attached to a record."
    )
    attachments.add_argument("entity")
    attachments.add_argument("record_id", type=int)
    attachments.add_argument("--attachments", type=Path)

    delete_attachment = subparsers.add_parser(
        "delete-attachment",
        parents=[runtime],
        help="Delete one stored attachment.",
    )
    delete_attachment.add_argument("attachment_id", type=int)
    delete_attachment.add_argument("--attachments", type=Path)
    delete_attachment.add_argument("--yes", action="store_true")

    replace_attachment = subparsers.add_parser(
        "replace-attachment",
        parents=[runtime],
        help="Replace one attachment while preserving its ID.",
    )
    replace_attachment.add_argument("attachment_id", type=int)
    replace_attachment.add_argument("source", type=Path)
    replace_attachment.add_argument("--attachments", type=Path)

    verify_attachments = subparsers.add_parser(
        "verify-attachments",
        parents=[runtime],
        help="Verify metadata, hashes, links, orphans, and cleanup queue.",
    )
    verify_attachments.add_argument("--attachments", type=Path)

    build = subparsers.add_parser("build", help="Generate a standalone application project.")
    build.add_argument("--config", type=Path, required=True)
    build.add_argument("--output", type=Path, required=True)
    build.add_argument("--force", action="store_true")
    return parser


def _add_payload_arguments(parser: argparse.ArgumentParser) -> None:
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--data", help="JSON object supplied directly on the command line.")
    group.add_argument("--data-file", type=Path, help="Path to a UTF-8 JSON object.")


def _status() -> int:
    print("=" * 78)
    print("ROWFOUNDRY — LOCAL RELATIONSHIP- AND ATTACHMENT-AWARE CRUD APPLICATION CORE")
    print("=" * 78)
    print(f"State: {PRODUCT_STATUS}")
    print("\nDONE AND WORKING:")
    for item in COMPLETED_FEATURES:
        print(f"  [DONE] {item}")
    print("\nPARTIAL / LIMITED:")
    for item in PARTIAL_FEATURES:
        print(f"  [PARTIAL] {item}")
    print("\nNOT IMPLEMENTED:")
    for item in NOT_IMPLEMENTED:
        print(f"  [NOT DONE] {item}")
    return 0


def _doctor() -> int:
    checks = {
        "python": platform.python_version(),
        "python_3_11_or_newer": sys.version_info >= (3, 11),
        "sqlite_available": True,
        "package_imported": True,
    }
    print(json.dumps(checks, indent=2))
    return 0 if checks["python_3_11_or_newer"] else 1


def _validate(path: Path, json_output: bool) -> int:
    try:
        definition = load_application_definition(path)
    except ConfigurationError as exc:
        if json_output:
            print(json.dumps({"valid": False, "error": exc.to_dict()}, indent=2))
        else:
            print(f"INVALID CONFIG: {exc}", file=sys.stderr)
        return 1
    entities = [entity.name for entity in definition.entities]
    payload = {
        "valid": True,
        "application": definition.name,
        "package": definition.package,
        "entities": entities,
    }
    if json_output:
        print(json.dumps(payload, indent=2))
    else:
        print("VALID APPLICATION CONFIGURATION")
        print(f"Application: {definition.name}")
        print(f"Package: {definition.package}")
        print(f"Entities: {', '.join(entities)}")
    return 0


def _application(args: argparse.Namespace) -> GenericApplication:
    application = GenericApplication.from_config(
        args.config,
        args.database,
        attachments_directory=getattr(args, "attachments", None),
    )
    return application


def _read_payload(args: argparse.Namespace) -> Mapping[str, Any]:
    try:
        text = args.data if args.data is not None else args.data_file.read_text(encoding="utf-8")
        raw = json.loads(text)
    except FileNotFoundError as exc:
        raise ValidationError("PAYLOAD_FILE_NOT_FOUND", str(exc)) from exc
    except json.JSONDecodeError as exc:
        raise ValidationError(
            "INVALID_PAYLOAD_JSON", f"line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
    if not isinstance(raw, dict):
        raise ValidationError("INVALID_PAYLOAD", "record payload must be a JSON object")
    return raw


def _parse_filters(values: Sequence[str]) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in values:
        if "=" not in item:
            raise ValidationError("INVALID_FILTER", f"expected FIELD=VALUE, got {item!r}")
        key, value = item.split("=", 1)
        if not key:
            raise ValidationError("INVALID_FILTER", "filter field cannot be empty")
        result[key] = value
    return result


def _default_attachments(application: GenericApplication) -> Path:
    if application.config_path:
        return application.config_path.parent / "var" / "attachments"
    return application.database.path.parent.parent / "attachments"


def _print_json(value: Any) -> None:
    print(json.dumps(value, indent=2, ensure_ascii=False, default=str))


def _run(args: argparse.Namespace) -> int:
    command = args.command
    if command == "status":
        return _status()
    if command == "doctor":
        return _doctor()
    if command == "validate-config":
        return _validate(args.path, args.json_output)
    if command == "inspect-backup":
        _print_json(inspect_backup(args.input))
        return 0
    if command == "build":
        from rowfoundry.template_builder.generator import generate_application

        result = generate_application(args.config, args.output, force=args.force)
        _print_json(result)
        return 0

    application = _application(args)
    if command == "init-db":
        actions = application.initialize()
        _print_json({"database": str(application.database.path), "actions": actions})
        return 0
    if command == "health":
        _print_json(run_health_checks(application))
        return 0
    if command == "logic-path":
        print(logic_path(application))
        return 0
    if command == "schema":
        _print_json(
            {
                "application": application.definition.name,
                "attachments": {
                    "enabled": application.definition.attachments.enabled,
                    "general_record_attachments": application.definition.attachments.general_record_attachments,
                    "max_size_bytes": application.definition.attachments.max_size_bytes,
                    "allowed_extensions": list(
                        application.definition.attachments.allowed_extensions
                    ),
                    "allowed_mime_types": list(
                        application.definition.attachments.allowed_mime_types
                    ),
                    "image_preview": application.definition.attachments.image_preview,
                },
                "entities": [
                    {
                        "name": entity.name,
                        "label": entity.label,
                        "fields": [
                            {
                                "name": field.name,
                                "type": field.field_type,
                                "required": field.required,
                                "unique": field.unique,
                                "default": field.default,
                                "options": list(field.options),
                                "attachment": (
                                    {
                                        "max_size_bytes": field.attachment.max_size_bytes,
                                        "allowed_extensions": list(
                                            field.attachment.allowed_extensions
                                        ),
                                        "allowed_mime_types": list(
                                            field.attachment.allowed_mime_types
                                        ),
                                        "preview": field.attachment.preview,
                                    }
                                    if field.attachment
                                    else None
                                ),
                                "relationship": (
                                    {
                                        "target_entity": field.relationship.target_entity,
                                        "target_field": field.relationship.target_field,
                                        "display_field": field.relationship.display_field,
                                        "on_delete": field.relationship.on_delete,
                                    }
                                    if field.relationship
                                    else None
                                ),
                            }
                            for field in entity.fields
                        ],
                    }
                    for entity in application.definition.entities
                ],
            }
        )
        return 0

    application.initialize()
    if command == "serve":
        run_web_ui(
            application,
            host=args.host,
            port=args.port,
            open_browser=args.open_browser,
            allow_remote=args.allow_remote,
        )
        return 0
    if command == "create":
        _print_json(application.repository(args.entity).create(_read_payload(args)))
    elif command == "show":
        _print_json(application.repository(args.entity).get(args.record_id))
    elif command == "update":
        _print_json(application.repository(args.entity).update(args.record_id, _read_payload(args)))
    elif command == "delete":
        if not args.yes:
            print("REFUSING TO DELETE: pass --yes to confirm.", file=sys.stderr)
            return 2
        application.repository(args.entity).delete(args.record_id)
        _print_json({"deleted": True, "entity": args.entity, "record_id": args.record_id})
    elif command == "list":
        repository = application.repository(args.entity)
        filters = _parse_filters(args.filter)
        records = repository.list(
            filters=filters,
            search=args.search,
            sort=args.sort,
            descending=args.desc,
            limit=args.limit,
            offset=args.offset,
        )
        _print_json({"returned": len(records), "records": records})
    elif command == "count":
        filters = _parse_filters(args.filter)
        total = application.repository(args.entity).count(filters=filters)
        _print_json({"entity": args.entity, "count": total})
    elif command == "clear":
        if not args.yes:
            print("REFUSING TO CLEAR: pass --yes to confirm.", file=sys.stderr)
            return 2
        deleted = application.repository(args.entity).clear()
        _print_json({"entity": args.entity, "deleted": deleted})
    elif command == "export":
        target = (
            export_json(application, args.output)
            if args.format == "json"
            else export_csv(application, args.output)
        )
        _print_json({"exported": str(target), "format": args.format})
    elif command == "import":
        import_format = args.format
        if import_format == "auto":
            import_format = "csv" if args.input.is_dir() else "json"
        counts = (
            import_json(
                application,
                args.input,
                replace=args.replace,
                allow_existing_relationship_ids=args.allow_existing_relationship_ids,
            )
            if import_format == "json"
            else import_csv(
                application,
                args.input,
                replace=args.replace,
                allow_existing_relationship_ids=args.allow_existing_relationship_ids,
            )
        )
        _print_json({"imported": counts, "format": import_format})
    elif command == "backup":
        target = create_backup(
            application,
            args.output,
            attachments_directory=application.attachments_directory,
        )
        _print_json({"backup": str(target), "manifest": inspect_backup(target)})
    elif command == "restore":
        if not args.yes:
            print(
                "REFUSING TO RESTORE: pass --yes to replace the current database.", file=sys.stderr
            )
            return 2
        _print_json(
            {
                "restored": restore_backup(
                    application,
                    args.input,
                    attachments_directory=application.attachments_directory,
                    allow_definition_mismatch=args.allow_definition_mismatch,
                )
            }
        )
    elif command == "attach":
        application.repository(args.entity).get(args.record_id)
        _print_json(
            application.attachments.add(
                args.entity, args.record_id, args.source, field_name=args.field
            )
        )
    elif command == "list-attachments":
        application.repository(args.entity).get(args.record_id)
        _print_json(application.attachments.list(args.entity, args.record_id))
    elif command == "delete-attachment":
        if not args.yes:
            print("REFUSING TO DELETE ATTACHMENT: pass --yes to confirm.", file=sys.stderr)
            return 2
        application.attachments.delete(args.attachment_id)
        _print_json({"deleted": args.attachment_id})
    elif command == "replace-attachment":
        _print_json(application.attachments.replace(args.attachment_id, args.source))
    elif command == "verify-attachments":
        result = application.attachments.verify()
        _print_json(result)
        return 0 if result["ok"] else 1
    else:
        raise RuntimeError(f"unhandled command: {command}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (
        AttachmentError,
        BackupError,
        ConfigurationError,
        ImportExportError,
        GenerationError,
        RecordNotFoundError,
        RepositoryError,
        UnknownEntityError,
        ValidationError,
        WebUIError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nStopped.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
