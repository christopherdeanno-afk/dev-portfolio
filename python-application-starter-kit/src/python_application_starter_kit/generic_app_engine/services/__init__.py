"""Application runtime joining configuration, SQLite, repositories, and attachments."""

from __future__ import annotations

from pathlib import Path
from typing import Any, BinaryIO, Mapping, Sequence

from python_application_starter_kit.generic_app_engine.attachments import AttachmentManager
from python_application_starter_kit.generic_app_engine.configuration import (
    ApplicationDefinition,
    load_application_definition,
)
from python_application_starter_kit.generic_app_engine.database import SQLiteDatabase
from python_application_starter_kit.generic_app_engine.repositories import GenericRepository


class UnknownEntityError(KeyError):
    pass


Upload = tuple[BinaryIO, str, str | None]


class GenericApplication:
    def __init__(
        self,
        definition: ApplicationDefinition,
        database_path: str | Path,
        *,
        config_path: str | Path | None = None,
        attachments_directory: str | Path | None = None,
    ) -> None:
        self.definition = definition
        self.database = SQLiteDatabase(database_path)
        self.config_path = Path(config_path).resolve() if config_path else None
        if attachments_directory is not None:
            attachment_root = Path(attachments_directory).expanduser().resolve()
        elif self.config_path is not None:
            attachment_root = self.config_path.parent / "var" / "attachments"
        else:
            attachment_root = self.database.path.parent.parent / "attachments"
        self.attachments_directory = attachment_root.resolve()
        self.attachments = AttachmentManager(
            self.definition, self.database, self.attachments_directory
        )

    @classmethod
    def from_config(
        cls,
        config_path: str | Path,
        database_path: str | Path | None = None,
        *,
        attachments_directory: str | Path | None = None,
    ) -> "GenericApplication":
        path = Path(config_path).expanduser().resolve()
        definition = load_application_definition(path)
        resolved_db = (
            Path(database_path).expanduser().resolve()
            if database_path
            else path.parent / "var" / "data" / f"{definition.package}.sqlite3"
        )
        resolved_attachments = attachments_directory
        if resolved_attachments is None and database_path is not None:
            resolved_attachments = (
                resolved_db.parent.parent / "attachments"
                if resolved_db.parent.name == "data"
                else resolved_db.parent / "attachments"
            )
        return cls(
            definition,
            resolved_db,
            config_path=path,
            attachments_directory=resolved_attachments,
        )

    def initialize(self) -> list[str]:
        # A process crash during restore leaves a durable marker. Recover the
        # original state before opening or migrating the live database.
        from python_application_starter_kit.generic_app_engine.backup_restore import (
            recover_interrupted_restore,
        )

        recovered = recover_interrupted_restore(self)
        actions = self.database.initialize(self.definition)
        if recovered:
            actions.insert(0, "recovered an interrupted restore to the original live state")
        cleanup = self.attachments.process_cleanup_queue()
        if cleanup["deleted"]:
            actions.append(f"cleaned {len(cleanup['deleted'])} queued attachment file(s)")
        if cleanup["failed"]:
            actions.append(
                f"WARNING: {len(cleanup['failed'])} queued attachment file(s) could not be removed"
            )
        return actions

    def repository(self, entity_name: str) -> GenericRepository:
        try:
            entity = self.definition.entity(entity_name)
        except KeyError as exc:
            names = ", ".join(entity.name for entity in self.definition.entities)
            raise UnknownEntityError(f"unknown entity {entity_name!r}; available: {names}") from exc
        return GenericRepository(
            self.database,
            entity,
            self.definition,
            cleanup_callback=self.attachments.process_cleanup_queue,
        )

    def create_with_attachments(
        self,
        entity_name: str,
        values: Mapping[str, Any],
        *,
        field_uploads: Mapping[str, Upload] | None = None,
        general_uploads: Sequence[Upload] = (),
    ) -> dict[str, Any]:
        """Create a record and all requested attachments as one application operation.

        Every upload is validated and staged before SQLite is changed. Metadata,
        field links, and the record are committed in one database transaction.
        Promoted files are removed if any later promotion or database commit fails.
        """

        from python_application_starter_kit.generic_app_engine.attachments import (
            AttachmentPolicyError,
            PreparedAttachment,
        )

        entity = self.definition.entity(entity_name)
        supplied = dict(field_uploads or {})
        required_fields = {
            field.name
            for field in entity.fields
            if field.field_type in {"file", "image"} and field.required
        }
        missing = sorted(required_fields - set(supplied))
        if missing:
            raise AttachmentPolicyError(
                "ATTACHMENT_REQUIRED_UPLOAD_MISSING: " + ", ".join(missing)
            )

        prepared_fields: list[tuple[str, PreparedAttachment]] = []
        prepared_general: list[PreparedAttachment] = []
        try:
            for field_name, (stream, filename, mime_type) in supplied.items():
                prepared_fields.append(
                    (
                        field_name,
                        self.attachments.prepare_stream(
                            entity_name,
                            stream,
                            original_name=filename,
                            mime_type=mime_type,
                            field_name=field_name,
                        ),
                    )
                )
            for stream, filename, mime_type in general_uploads:
                prepared_general.append(
                    self.attachments.prepare_stream(
                        entity_name,
                        stream,
                        original_name=filename,
                        mime_type=mime_type,
                    )
                )

            repository = self.repository(entity_name)
            record_id: int | None = None
            with self.database.transaction() as connection:
                record_id = repository.create_in_transaction(
                    connection,
                    values,
                    defer_attachment_fields=True,
                )
                for field_name, prepared in prepared_fields:
                    self.attachments.add_prepared_in_transaction(
                        connection,
                        entity_name,
                        record_id,
                        prepared,
                        field_name=field_name,
                    )
                for prepared in prepared_general:
                    self.attachments.add_prepared_in_transaction(
                        connection,
                        entity_name,
                        record_id,
                        prepared,
                    )
                for prepared in [
                    *(item for _, item in prepared_fields),
                    *prepared_general,
                ]:
                    self.attachments.promote_prepared(prepared)
            assert record_id is not None
            return repository.get(record_id)
        except Exception:
            for prepared in [
                *(item for _, item in prepared_fields),
                *prepared_general,
            ]:
                self.attachments.discard_prepared(prepared)
            raise

    def update_with_attachments(
        self,
        entity_name: str,
        record_id: int,
        values: Mapping[str, Any],
        *,
        field_uploads: Mapping[str, Upload] | None = None,
        general_uploads: Sequence[Upload] = (),
    ) -> dict[str, Any]:
        """Update scalar fields and multiple attachments without partial commits.

        All binaries are policy-validated into staging first. SQLite changes use
        one transaction, and old binaries are only queued for cleanup after their
        replacements have been promoted successfully.
        """

        from python_application_starter_kit.generic_app_engine.attachments import (
            PreparedAttachment,
        )

        repository = self.repository(entity_name)
        current = repository.get(record_id)
        supplied = dict(field_uploads or {})
        prepared_fields: list[tuple[str, int | None, PreparedAttachment]] = []
        prepared_general: list[PreparedAttachment] = []
        try:
            for field_name, (stream, filename, mime_type) in supplied.items():
                prepared_fields.append(
                    (
                        field_name,
                        int(current[field_name]) if current.get(field_name) else None,
                        self.attachments.prepare_stream(
                            entity_name,
                            stream,
                            original_name=filename,
                            mime_type=mime_type,
                            field_name=field_name,
                        ),
                    )
                )
            for stream, filename, mime_type in general_uploads:
                prepared_general.append(
                    self.attachments.prepare_stream(
                        entity_name,
                        stream,
                        original_name=filename,
                        mime_type=mime_type,
                    )
                )

            with self.database.transaction() as connection:
                repository.update_in_transaction(
                    connection,
                    record_id,
                    values,
                    allow_empty=bool(prepared_fields or prepared_general),
                )
                for field_name, attachment_id, prepared in prepared_fields:
                    if attachment_id is None:
                        self.attachments.add_prepared_in_transaction(
                            connection,
                            entity_name,
                            record_id,
                            prepared,
                            field_name=field_name,
                        )
                    else:
                        self.attachments.replace_prepared_in_transaction(
                            connection,
                            attachment_id,
                            prepared,
                        )
                for prepared in prepared_general:
                    self.attachments.add_prepared_in_transaction(
                        connection,
                        entity_name,
                        record_id,
                        prepared,
                    )
                for prepared in [
                    *(item for _, _, item in prepared_fields),
                    *prepared_general,
                ]:
                    self.attachments.promote_prepared(prepared)
        except Exception:
            for prepared in [
                *(item for _, _, item in prepared_fields),
                *prepared_general,
            ]:
                self.attachments.discard_prepared(prepared)
            raise

        self.attachments.process_cleanup_queue()
        return repository.get(record_id)
