"""SQLite schema creation, additive migrations, and connection management."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from python_application_starter_kit.generic_app_engine.configuration.models import (
    ApplicationDefinition,
    FieldDefinition,
)

SYSTEM_COLUMNS = ("_id", "_created_at", "_updated_at")


class DatabaseError(RuntimeError):
    pass


class DatabaseMigrationRequiredError(DatabaseError):
    """Raised when a safe additive migration cannot create the promised schema."""


def sqlite_type(field: FieldDefinition) -> str:
    field_type = field.field_type
    if field_type == "relationship" and field.relationship is not None:
        field_type = field.relationship.target_field_type
    if field_type in {"integer", "boolean", "file", "image"}:
        return "INTEGER"
    if field_type in {"decimal", "currency"}:
        return "TEXT"
    return "TEXT"


def quote_identifier(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


def definition_hash(definition: ApplicationDefinition) -> str:
    payload = {
        "schema_version": definition.schema_version,
        "name": definition.name,
        "package": definition.package,
        "attachments": {
            "enabled": definition.attachments.enabled,
            "general_record_attachments": definition.attachments.general_record_attachments,
            "max_size_bytes": definition.attachments.max_size_bytes,
            "allowed_extensions": list(definition.attachments.allowed_extensions),
            "allowed_mime_types": list(definition.attachments.allowed_mime_types),
            "image_preview": definition.attachments.image_preview,
        },
        "entities": [
            {
                "name": entity.name,
                "fields": [
                    {
                        "name": field.name,
                        "type": field.field_type,
                        "required": field.required,
                        "unique": field.unique,
                        "options": list(field.options),
                        "default": field.default,
                        "attachment": (
                            {
                                "max_size_bytes": field.attachment.max_size_bytes,
                                "allowed_extensions": list(field.attachment.allowed_extensions),
                                "allowed_mime_types": list(field.attachment.allowed_mime_types),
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
                                "target_field_type": field.relationship.target_field_type,
                            }
                            if field.relationship
                            else None
                        ),
                    }
                    for field in entity.fields
                ],
            }
            for entity in definition.entities
        ],
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _relationship_clause(field: FieldDefinition) -> str:
    relationship = field.relationship
    if relationship is None:
        raise DatabaseError(f"relationship metadata is missing for field {field.name}")
    on_delete = {
        "restrict": "RESTRICT",
        "cascade": "CASCADE",
        "set_null": "SET NULL",
    }[relationship.on_delete]
    return (
        f" REFERENCES {quote_identifier(relationship.target_entity)}"
        f"({quote_identifier(relationship.target_field)})"
        f" ON DELETE {on_delete} DEFERRABLE INITIALLY DEFERRED"
    )


def _expected_foreign_key(field: FieldDefinition) -> tuple[str, str, str]:
    relationship = field.relationship
    if relationship is None:
        raise DatabaseError(f"relationship metadata is missing for field {field.name}")
    return (
        relationship.target_entity,
        relationship.target_field,
        {"restrict": "RESTRICT", "cascade": "CASCADE", "set_null": "SET NULL"}[
            relationship.on_delete
        ],
    )


class SQLiteDatabase:
    """Small explicit SQLite wrapper; opens a fresh connection per operation."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path).expanduser().resolve()

    def connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = NORMAL")
        return connection

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            yield connection
        finally:
            connection.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            connection.execute("BEGIN")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _verify_existing_relationships(
        self,
        connection: sqlite3.Connection,
        definition: ApplicationDefinition,
    ) -> None:
        """Refuse to claim constraints exist when an old table lacks them."""

        for entity in definition.entities:
            table = quote_identifier(entity.name)
            exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (entity.name,)
            ).fetchone()
            if not exists:
                continue
            existing_columns = {
                str(row["name"]) for row in connection.execute(f"PRAGMA table_info({table})")
            }
            foreign_keys = {
                str(row["from"]): (
                    str(row["table"]),
                    str(row["to"]),
                    str(row["on_delete"]).upper(),
                )
                for row in connection.execute(f"PRAGMA foreign_key_list({table})")
            }
            for field in entity.fields:
                if field.field_type != "relationship":
                    continue
                expected = _expected_foreign_key(field)
                actual = foreign_keys.get(field.name)
                if field.name not in existing_columns or actual != expected:
                    actual_text = "missing" if actual is None else repr(actual)
                    raise DatabaseMigrationRequiredError(
                        "RELATIONSHIP_MIGRATION_REQUIRED: "
                        f"existing table {entity.name!r} does not contain the required foreign key "
                        f"for {entity.name}.{field.name}. Expected {expected!r}; found {actual_text}. "
                        "SQLite table reconstruction is required. This starter kit does not perform "
                        "destructive reconstruction automatically. Back up the database, create a fresh "
                        "database from the new configuration, or implement and review a manual migration."
                    )

    def initialize(self, definition: ApplicationDefinition) -> list[str]:
        """Create tables and apply safe additive migrations. Never drops columns or tables."""

        actions: list[str] = []
        with self.transaction() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS _starter_kit_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            self._verify_existing_relationships(connection, definition)
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS _starter_kit_attachments (
                    _id INTEGER PRIMARY KEY AUTOINCREMENT,
                    entity TEXT NOT NULL,
                    record_id INTEGER NOT NULL,
                    field_name TEXT,
                    original_name TEXT NOT NULL,
                    stored_name TEXT NOT NULL UNIQUE,
                    mime_type TEXT NOT NULL,
                    size INTEGER NOT NULL CHECK(size >= 0),
                    sha256 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS ix_starter_attachments_record "
                "ON _starter_kit_attachments(entity, record_id)"
            )
            connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_starter_attachment_field "
                "ON _starter_kit_attachments(entity, record_id, field_name) "
                "WHERE field_name IS NOT NULL"
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS _starter_kit_attachment_cleanup_queue (
                    stored_name TEXT PRIMARY KEY,
                    queued_at TEXT NOT NULL
                )
                """
            )

            for entity in definition.entities:
                table = quote_identifier(entity.name)
                exists = connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (entity.name,)
                ).fetchone()
                if not exists:
                    columns = [
                        '"_id" INTEGER PRIMARY KEY AUTOINCREMENT',
                        '"_created_at" TEXT NOT NULL',
                        '"_updated_at" TEXT NOT NULL',
                    ]
                    for field in entity.fields:
                        if field.field_type == "computed_field":
                            continue
                        definition_sql = f"{quote_identifier(field.name)} {sqlite_type(field)}"
                        if field.required and field.field_type not in {"file", "image"}:
                            definition_sql += " NOT NULL"
                        if field.unique:
                            definition_sql += " UNIQUE"
                        if field.field_type == "relationship":
                            definition_sql += _relationship_clause(field)
                        columns.append(definition_sql)
                    connection.execute(f"CREATE TABLE {table} ({', '.join(columns)})")
                    actions.append(f"created table {entity.name}")
                else:
                    existing = {
                        str(row["name"])
                        for row in connection.execute(f"PRAGMA table_info({table})")
                    }
                    for field in entity.fields:
                        if field.field_type == "computed_field" or field.name in existing:
                            continue
                        if field.field_type == "relationship":
                            # _verify_existing_relationships should already have raised. Keep this
                            # guard so future refactors cannot silently add an unconstrained column.
                            raise DatabaseMigrationRequiredError(
                                "RELATIONSHIP_MIGRATION_REQUIRED: cannot add relationship column "
                                f"{entity.name}.{field.name} to an existing table without reconstruction"
                            )
                        if field.required and field.default is None:
                            raise DatabaseMigrationRequiredError(
                                "REQUIRED_COLUMN_MIGRATION_REQUIRED: cannot safely add required column "
                                f"{entity.name}.{field.name} without a stored default or table reconstruction"
                            )
                        connection.execute(
                            f"ALTER TABLE {table} ADD COLUMN {quote_identifier(field.name)} {sqlite_type(field)}"
                        )
                        actions.append(f"added column {entity.name}.{field.name}")
                    for field in entity.fields:
                        if field.field_type == "computed_field" or not field.unique:
                            continue
                        index_name = f"ux_{entity.name}_{field.name}"
                        connection.execute(
                            f"CREATE UNIQUE INDEX IF NOT EXISTS {quote_identifier(index_name)} "
                            f"ON {table} ({quote_identifier(field.name)})"
                        )
                for field in entity.fields:
                    if field.field_type == "computed_field":
                        continue
                    if field.searchable or field.field_type == "relationship":
                        index_name = f"ix_{entity.name}_{field.name}"
                        connection.execute(
                            f"CREATE INDEX IF NOT EXISTS {quote_identifier(index_name)} "
                            f"ON {table} ({quote_identifier(field.name)})"
                        )
                trigger_name = quote_identifier(f"trg_starter_attachment_delete_{entity.name}")
                entity_literal = entity.name.replace("'", "''")
                connection.execute(
                    f"""
                    CREATE TRIGGER IF NOT EXISTS {trigger_name}
                    AFTER DELETE ON {table}
                    BEGIN
                        INSERT OR IGNORE INTO _starter_kit_attachment_cleanup_queue(stored_name, queued_at)
                        SELECT stored_name, CURRENT_TIMESTAMP
                        FROM _starter_kit_attachments
                        WHERE entity = '{entity_literal}' AND record_id = OLD._id;
                        DELETE FROM _starter_kit_attachments
                        WHERE entity = '{entity_literal}' AND record_id = OLD._id;
                    END
                    """
                )

            violations = connection.execute("PRAGMA foreign_key_check").fetchall()
            if violations:
                first = violations[0]
                raise DatabaseError(
                    "FOREIGN_KEY_CHECK_FAILED: existing data violates a relationship constraint: "
                    f"table={first[0]!r}, rowid={first[1]!r}, parent={first[2]!r}, fkid={first[3]!r}"
                )

            metadata = {
                "schema_version": str(definition.schema_version),
                "application_name": definition.name,
                "package": definition.package,
                "definition_hash": definition_hash(definition),
                "last_initialized_utc": datetime.now(timezone.utc).isoformat(),
            }
            connection.executemany(
                "INSERT INTO _starter_kit_meta(key, value) VALUES(?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                metadata.items(),
            )
        if not actions:
            actions.append("schema already current")
        return actions

    def integrity_check(self) -> str:
        if not self.path.is_file():
            raise DatabaseError(f"database does not exist: {self.path}")
        with self.connection() as connection:
            row = connection.execute("PRAGMA integrity_check").fetchone()
        return str(row[0]) if row else "unknown"

    def foreign_key_check(self) -> list[dict[str, object]]:
        if not self.path.is_file():
            raise DatabaseError(f"database does not exist: {self.path}")
        with self.connection() as connection:
            rows = connection.execute("PRAGMA foreign_key_check").fetchall()
        return [
            {"table": row[0], "rowid": row[1], "parent": row[2], "foreign_key_id": row[3]}
            for row in rows
        ]

    def metadata(self) -> dict[str, str]:
        if not self.path.is_file():
            return {}
        with self.connection() as connection:
            exists = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='_starter_kit_meta'"
            ).fetchone()
            if not exists:
                return {}
            rows = connection.execute("SELECT key, value FROM _starter_kit_meta").fetchall()
        return {str(row["key"]): str(row["value"]) for row in rows}
