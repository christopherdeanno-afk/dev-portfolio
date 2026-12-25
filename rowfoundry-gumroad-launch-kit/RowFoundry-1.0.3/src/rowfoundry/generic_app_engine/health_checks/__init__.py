"""Runtime health checks for configuration, database, relationships, and storage."""

from __future__ import annotations

import os
from typing import Any

from rowfoundry.generic_app_engine.services import GenericApplication


def run_health_checks(application: GenericApplication) -> dict[str, Any]:
    database_exists = application.database.path.is_file()
    database_integrity = application.database.integrity_check() if database_exists else "missing"
    relationship_violations = application.database.foreign_key_check() if database_exists else []
    parent = application.database.path.parent
    parent.mkdir(parents=True, exist_ok=True)
    attachment_check = (
        application.attachments.verify()
        if database_exists
        else {
            "ok": True,
            "metadata_count": 0,
            "missing_attachment_ids": [],
            "tampered_attachment_ids": [],
            "broken_link_attachment_ids": [],
            "field_mismatch_attachment_ids": [],
            "orphan_stored_names": [],
            "cleanup_queue": [],
        }
    )
    attachment_parent = application.attachments_directory
    attachment_parent.mkdir(parents=True, exist_ok=True)
    checks = {
        "configuration_loaded": True,
        "entity_count": len(application.definition.entities),
        "relationship_field_count": sum(
            1
            for entity in application.definition.entities
            for field in entity.fields
            if field.relationship is not None
        ),
        "attachment_field_count": sum(
            1
            for entity in application.definition.entities
            for field in entity.fields
            if field.field_type in {"file", "image"}
        ),
        "attachments_enabled": application.definition.attachments.enabled,
        "database_exists": database_exists,
        "database_integrity": database_integrity,
        "relationship_violations": relationship_violations,
        "attachment_integrity": attachment_check,
        "database_parent_writable": os.access(parent, os.W_OK),
        "attachment_directory_writable": os.access(attachment_parent, os.W_OK),
        "database_path": str(application.database.path),
        "attachments_path": str(application.attachments_directory),
        "config_path": str(application.config_path) if application.config_path else None,
    }
    checks["ok"] = bool(
        checks["configuration_loaded"]
        and checks["entity_count"]
        and checks["database_parent_writable"]
        and checks["attachment_directory_writable"]
        and attachment_check["ok"]
        and not relationship_violations
        and (not database_exists or database_integrity == "ok")
    )
    return checks
