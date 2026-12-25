"""Generic SQLite CRUD repository generated from an entity definition."""

from __future__ import annotations

import builtins
import sqlite3
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from rowfoundry.generic_app_engine.configuration.models import (
    ApplicationDefinition,
    EntityDefinition,
    FieldDefinition,
)
from rowfoundry.generic_app_engine.database import (
    SQLiteDatabase,
    quote_identifier,
)
from rowfoundry.generic_app_engine.validation import (
    ValidationError,
    deserialize_value,
    normalize_record,
    normalize_value,
    utc_now,
)


class RecordNotFoundError(LookupError):
    pass


class RepositoryError(RuntimeError):
    pass


class RelationshipTargetNotFoundError(RepositoryError):
    pass


class RelationshipDeleteRestrictedError(RepositoryError):
    pass


class GenericRepository:
    def __init__(
        self,
        database: SQLiteDatabase,
        entity: EntityDefinition,
        definition: ApplicationDefinition | None = None,
        cleanup_callback: Callable[[], object] | None = None,
    ) -> None:
        self.database = database
        self.entity = entity
        self.definition = definition
        self.cleanup_callback = cleanup_callback
        self.table = quote_identifier(entity.name)
        self.field_map = {field.name: field for field in entity.fields}
        self.stored_fields = tuple(
            field for field in entity.fields if field.field_type != "computed_field"
        )
        if (
            any(field.field_type == "relationship" for field in entity.fields)
            and definition is None
        ):
            raise RepositoryError(
                "application definition is required for relationship-aware repositories"
            )

    def _deserialize(self, row: sqlite3.Row) -> dict[str, Any]:
        record: dict[str, Any] = {
            "_id": row["_id"],
            "_created_at": row["_created_at"],
            "_updated_at": row["_updated_at"],
        }
        for field in self.stored_fields:
            record[field.name] = deserialize_value(field, row[field.name])
        return record

    def _target_entity(self, field: FieldDefinition) -> EntityDefinition:
        if self.definition is None or field.relationship is None:
            raise RepositoryError(
                f"relationship metadata is unavailable for {self.entity.name}.{field.name}"
            )
        try:
            return self.definition.entity(field.relationship.target_entity)
        except KeyError as exc:
            raise RepositoryError(
                f"relationship target entity is missing: {field.relationship.target_entity}"
            ) from exc

    def _validate_relationship_values(
        self,
        connection: sqlite3.Connection,
        data: Mapping[str, Any],
    ) -> None:
        for field in self.stored_fields:
            if field.field_type != "relationship" or field.name not in data:
                continue
            value = data[field.name]
            if value is None:
                continue
            relationship = field.relationship
            if relationship is None:
                raise RepositoryError(
                    f"relationship metadata is missing for {self.entity.name}.{field.name}"
                )
            target_table = quote_identifier(relationship.target_entity)
            target_column = quote_identifier(relationship.target_field)
            row = connection.execute(
                f"SELECT 1 FROM {target_table} WHERE {target_column} = ? LIMIT 1", (value,)
            ).fetchone()
            if row is None:
                raise RelationshipTargetNotFoundError(
                    "RELATIONSHIP_TARGET_NOT_FOUND: "
                    f"{self.entity.name}.{field.name} references missing "
                    f"{relationship.target_entity}.{relationship.target_field} value {value!r}"
                )

    def create_in_transaction(
        self,
        connection: sqlite3.Connection,
        values: Mapping[str, Any],
        *,
        defer_attachment_fields: bool = False,
    ) -> int:
        """Insert one validated record using an existing transaction."""

        data = normalize_record(
            self.entity, values, defer_attachment_fields=defer_attachment_fields
        )
        for field in self.stored_fields:
            if field.field_type in {"file", "image"} and data.get(field.name) is not None:
                raise RepositoryError(
                    "ATTACHMENT_DIRECT_WRITE_REJECTED: use the attachment manager instead of "
                    f"writing {self.entity.name}.{field.name} directly"
                )
        self._validate_relationship_values(connection, data)
        now = utc_now()
        columns = ["_created_at", "_updated_at", *data.keys()]
        parameters = [now, now, *data.values()]
        placeholders = ", ".join("?" for _ in columns)
        sql = (
            f"INSERT INTO {self.table} "
            f"({', '.join(quote_identifier(column) for column in columns)}) "
            f"VALUES ({placeholders})"
        )
        try:
            cursor = connection.execute(sql, parameters)
        except sqlite3.IntegrityError as exc:
            raise RepositoryError(f"record violates a database constraint: {exc}") from exc
        if cursor.lastrowid is None:
            raise RepositoryError("SQLite did not return an ID for the created record")
        return int(cursor.lastrowid)

    def create(self, values: Mapping[str, Any]) -> dict[str, Any]:
        with self.database.transaction() as connection:
            record_id = self.create_in_transaction(connection, values)
        return self.get(record_id)

    def create_with_deferred_attachments(self, values: Mapping[str, Any]) -> dict[str, Any]:
        """Create a record while deferring required file/image fields for immediate upload."""

        with self.database.transaction() as connection:
            record_id = self.create_in_transaction(connection, values, defer_attachment_fields=True)
        return self.get(record_id)

    def get(self, record_id: int) -> dict[str, Any]:
        return self.get_by_field("_id", record_id)

    def get_by_field(self, field_name: str, value: Any) -> dict[str, Any]:
        if field_name != "_id":
            field = self.field_map.get(field_name)
            if field is None or field.field_type == "computed_field":
                raise ValidationError("UNKNOWN_FIELD", f"unknown stored field: {field_name}")
            value = normalize_value(field, value)
        with self.database.connection() as connection:
            row = connection.execute(
                f"SELECT * FROM {self.table} WHERE {quote_identifier(field_name)} = ? LIMIT 1",
                (value,),
            ).fetchone()
        if row is None:
            raise RecordNotFoundError(
                f"{self.entity.name} record with {field_name}={value!r} was not found"
            )
        return self._deserialize(row)

    def exists_by_field(self, field_name: str, value: Any) -> bool:
        with self.database.connection() as connection:
            row = connection.execute(
                f"SELECT 1 FROM {self.table} WHERE {quote_identifier(field_name)} = ? LIMIT 1",
                (value,),
            ).fetchone()
        return row is not None

    def update_in_transaction(
        self,
        connection: sqlite3.Connection,
        record_id: int,
        values: Mapping[str, Any],
        *,
        allow_empty: bool = False,
    ) -> None:
        """Update one record using an existing transaction.

        Attachment fields remain protected from direct writes. ``allow_empty`` is
        used by application-level operations that may only replace attachments.
        """

        data = normalize_record(self.entity, values, partial=True)
        if any(
            field.field_type in {"file", "image"} and field.name in data
            for field in self.stored_fields
        ):
            raise RepositoryError(
                "ATTACHMENT_DIRECT_WRITE_REJECTED: use attachment add, replace, or delete operations"
            )
        if not data:
            if allow_empty:
                row = connection.execute(
                    f"SELECT 1 FROM {self.table} WHERE _id = ?", (record_id,)
                ).fetchone()
                if row is None:
                    raise RecordNotFoundError(
                        f"{self.entity.name} record {record_id} was not found"
                    )
                return
            raise ValidationError("EMPTY_UPDATE", "at least one field must be supplied")
        assignments = [f"{quote_identifier(name)} = ?" for name in data]
        assignments.append('"_updated_at" = ?')
        parameters = [*data.values(), utc_now(), record_id]
        self._validate_relationship_values(connection, data)
        try:
            cursor = connection.execute(
                f"UPDATE {self.table} SET {', '.join(assignments)} WHERE _id = ?",
                parameters,
            )
        except sqlite3.IntegrityError as exc:
            raise RepositoryError(f"record violates a database constraint: {exc}") from exc
        if cursor.rowcount == 0:
            raise RecordNotFoundError(f"{self.entity.name} record {record_id} was not found")

    def update(self, record_id: int, values: Mapping[str, Any]) -> dict[str, Any]:
        with self.database.transaction() as connection:
            self.update_in_transaction(connection, record_id, values)
        return self.get(record_id)

    def _restricted_references(self, connection: sqlite3.Connection, record_id: int) -> list[str]:
        if self.definition is None:
            return []
        record = connection.execute(
            f"SELECT * FROM {self.table} WHERE _id = ?", (record_id,)
        ).fetchone()
        if record is None:
            return []
        references: list[str] = []
        for source_entity in self.definition.entities:
            for field in source_entity.fields:
                relationship = field.relationship
                if (
                    relationship is None
                    or relationship.target_entity != self.entity.name
                    or relationship.on_delete != "restrict"
                ):
                    continue
                target_value = record[relationship.target_field]
                source_table = quote_identifier(source_entity.name)
                source_column = quote_identifier(field.name)
                count_row = connection.execute(
                    f"SELECT COUNT(*) FROM {source_table} WHERE {source_column} = ?",
                    (target_value,),
                ).fetchone()
                count = int(count_row[0]) if count_row else 0
                if count:
                    references.append(f"{source_entity.name}.{field.name} ({count} record(s))")
        return references

    def delete(self, record_id: int) -> None:
        try:
            with self.database.transaction() as connection:
                references = self._restricted_references(connection, record_id)
                if references:
                    raise RelationshipDeleteRestrictedError(
                        "RELATIONSHIP_DELETE_RESTRICTED: cannot delete "
                        f"{self.entity.name} record {record_id}; referenced by "
                        + ", ".join(references)
                    )
                cursor = connection.execute(f"DELETE FROM {self.table} WHERE _id = ?", (record_id,))
                if cursor.rowcount == 0:
                    raise RecordNotFoundError(
                        f"{self.entity.name} record {record_id} was not found"
                    )
        except sqlite3.IntegrityError as exc:
            raise RelationshipDeleteRestrictedError(
                "RELATIONSHIP_DELETE_RESTRICTED: database rejected deletion because "
                f"related records still reference {self.entity.name} record {record_id}: {exc}"
            ) from exc
        if self.cleanup_callback is not None:
            self.cleanup_callback()

    def clear_in_transaction(self, connection: sqlite3.Connection) -> int:
        try:
            cursor = connection.execute(f"DELETE FROM {self.table}")
        except sqlite3.IntegrityError as exc:
            raise RelationshipDeleteRestrictedError(
                f"cannot clear {self.entity.name}; related records still reference it: {exc}"
            ) from exc
        return max(cursor.rowcount, 0)

    def clear(self) -> int:
        with self.database.transaction() as connection:
            deleted = self.clear_in_transaction(connection)
        if self.cleanup_callback is not None:
            self.cleanup_callback()
        return deleted

    def list(
        self,
        *,
        filters: Mapping[str, Any] | None = None,
        search: str | None = None,
        sort: str = "_id",
        descending: bool = False,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        if limit < 1 or limit > 1000:
            raise ValidationError("INVALID_LIMIT", "limit must be between 1 and 1000")
        if offset < 0:
            raise ValidationError("INVALID_OFFSET", "offset cannot be negative")
        allowed_sort = {"_id", "_created_at", "_updated_at", *self.field_map}
        if sort not in allowed_sort:
            raise ValidationError("INVALID_SORT", f"unknown sort field: {sort}")

        clauses: list[str] = []
        parameters: list[Any] = []
        for name, raw_value in (filters or {}).items():
            field = self.field_map.get(name)
            if field is None or field.field_type == "computed_field":
                raise ValidationError("INVALID_FILTER", f"unknown filter field: {name}")
            clauses.append(f"{quote_identifier(name)} = ?")
            parameters.append(normalize_value(field, raw_value))

        if search:
            searchable = [
                field
                for field in self.stored_fields
                if field.searchable
                and field.field_type
                in {
                    "text",
                    "long_text",
                    "email",
                    "phone",
                    "url",
                    "choice",
                    "multi_choice",
                    "tags",
                    "date",
                    "datetime",
                }
            ]
            if searchable:
                clauses.append(
                    "("
                    + " OR ".join(
                        f"CAST({quote_identifier(field.name)} AS TEXT) LIKE ? COLLATE NOCASE"
                        for field in searchable
                    )
                    + ")"
                )
                parameters.extend([f"%{search}%"] * len(searchable))

        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        direction = "DESC" if descending else "ASC"
        sql = (
            f"SELECT * FROM {self.table}{where} "
            f"ORDER BY {quote_identifier(sort)} {direction} LIMIT ? OFFSET ?"
        )
        parameters.extend([limit, offset])
        with self.database.connection() as connection:
            rows = connection.execute(sql, parameters).fetchall()
        return [self._deserialize(row) for row in rows]

    def count(self, *, filters: Mapping[str, Any] | None = None) -> int:
        clauses: list[str] = []
        parameters: list[Any] = []
        for name, raw_value in (filters or {}).items():
            field = self.field_map.get(name)
            if field is None or field.field_type == "computed_field":
                raise ValidationError("INVALID_FILTER", f"unknown filter field: {name}")
            clauses.append(f"{quote_identifier(name)} = ?")
            parameters.append(normalize_value(field, raw_value))
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        with self.database.connection() as connection:
            row = connection.execute(
                f"SELECT COUNT(*) AS total FROM {self.table}{where}", parameters
            ).fetchone()
        return int(row["total"])

    def relationship_options(
        self,
        field: FieldDefinition,
        *,
        limit: int = 1000,
    ) -> builtins.list[tuple[Any, str]]:
        """Return target values and readable labels for a relationship selector."""

        relationship = field.relationship
        if relationship is None:
            raise ValidationError("NOT_A_RELATIONSHIP", f"{field.name} is not a relationship")
        target_entity = self._target_entity(field)
        target_table = quote_identifier(target_entity.name)
        target_column = quote_identifier(relationship.target_field)
        display_column = quote_identifier(relationship.display_field)
        with self.database.connection() as connection:
            rows = connection.execute(
                f"SELECT {target_column} AS target_value, {display_column} AS display_value "
                f"FROM {target_table} ORDER BY {display_column} ASC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            (
                row["target_value"],
                str(
                    row["display_value"]
                    if row["display_value"] is not None
                    else row["target_value"]
                ),
            )
            for row in rows
        ]

    def relationship_label(self, field: FieldDefinition, value: Any) -> str:
        if value is None:
            return ""
        relationship = field.relationship
        if relationship is None:
            return str(value)
        target_entity = self._target_entity(field)
        target_table = quote_identifier(target_entity.name)
        with self.database.connection() as connection:
            row = connection.execute(
                f"SELECT {quote_identifier(relationship.display_field)} AS display_value "
                f"FROM {target_table} WHERE {quote_identifier(relationship.target_field)} = ? LIMIT 1",
                (value,),
            ).fetchone()
        if row is None:
            return f"[missing relationship target: {value}]"
        display = row["display_value"]
        return str(display if display is not None else value)

    def create_many(self, records: Sequence[Mapping[str, Any]]) -> builtins.list[dict[str, Any]]:
        record_ids: list[int] = []
        with self.database.transaction() as connection:
            for record in records:
                record_ids.append(self.create_in_transaction(connection, record))
        return [self.get(record_id) for record_id in record_ids]
