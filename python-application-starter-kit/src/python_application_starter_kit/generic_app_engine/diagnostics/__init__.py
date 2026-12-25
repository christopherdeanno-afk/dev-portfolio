"""Readable architecture and runtime diagnostics."""

from __future__ import annotations

from python_application_starter_kit.generic_app_engine.services import GenericApplication


def logic_path(application: GenericApplication) -> str:
    lines = [
        f"APPLICATION: {application.definition.name}",
        f"CONFIG: {application.config_path or '[in-memory]'}",
        f"DATABASE: {application.database.path}",
        f"ATTACHMENTS: {application.attachments_directory}",
        "CONTROL PATH:",
        "  CLI / generated launcher / browser",
        "    -> configuration.loader (relationships + attachment policy validation)",
        "    -> services.GenericApplication",
        "    -> database.SQLiteDatabase (foreign_keys=ON, attachment metadata + cleanup triggers)",
        "    -> repositories.GenericRepository (target checks, delete policies, direct attachment-write rejection)",
        "    -> attachments.AttachmentManager (streaming limits, metadata, hashes, cleanup queue)",
        "    -> validation.normalize_record",
        "    -> SQLite + controlled attachment object storage",
        "ENTITIES:",
    ]
    for entity in application.definition.entities:
        fields = ", ".join(f"{field.name}:{field.field_type}" for field in entity.fields)
        lines.append(f"  {entity.name} -> [{fields}]")
        for field in entity.fields:
            relationship = field.relationship
            if relationship is not None:
                lines.append(
                    "    RELATIONSHIP "
                    f"{entity.name}.{field.name} -> "
                    f"{relationship.target_entity}.{relationship.target_field} "
                    f"[display={relationship.display_field}, on_delete={relationship.on_delete}]"
                )
            if field.field_type in {"file", "image"}:
                lines.append(
                    "    ATTACHMENT FIELD "
                    f"{entity.name}.{field.name} [{field.field_type}, required={field.required}]"
                )
    lines.append(
        "  ATTACHMENT DELETE PATH -> entity delete trigger -> cleanup queue -> filesystem cleanup"
    )
    lines.append(
        "  FULL-FIDELITY TRANSFER -> validated backup v2 (database + exact attachment binaries)"
    )
    return "\n".join(lines)
