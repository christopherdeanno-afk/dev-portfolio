"""Local organization primitives attached to stable canonical conversations."""

from __future__ import annotations

import sqlite3
import unicodedata
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .errors import (
    OrganizationConflictError,
    OrganizationNotFoundError,
    OrganizationValidationError,
)
from .models import FavoriteConversationRecord, FolderRecord, TagRecord
from .storage import LibraryStorage

_ORGANIZATION_SCHEMA = """
CREATE TABLE IF NOT EXISTS tags (
    tag_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL UNIQUE,
    created_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS conversation_tags (
    canonical_conversation_id TEXT NOT NULL
        REFERENCES conversations(canonical_conversation_id) ON DELETE CASCADE,
    tag_id TEXT NOT NULL REFERENCES tags(tag_id) ON DELETE CASCADE,
    assigned_at_utc TEXT NOT NULL,
    PRIMARY KEY(canonical_conversation_id, tag_id)
);

CREATE TABLE IF NOT EXISTS folders (
    folder_id TEXT PRIMARY KEY,
    parent_folder_id TEXT REFERENCES folders(folder_id) ON DELETE RESTRICT,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    created_at_utc TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_folders_unique_sibling_name
    ON folders(COALESCE(parent_folder_id, ''), normalized_name);

CREATE TABLE IF NOT EXISTS conversation_folder_assignments (
    canonical_conversation_id TEXT PRIMARY KEY
        REFERENCES conversations(canonical_conversation_id) ON DELETE CASCADE,
    folder_id TEXT NOT NULL REFERENCES folders(folder_id) ON DELETE RESTRICT,
    assigned_at_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS favorite_conversations (
    canonical_conversation_id TEXT PRIMARY KEY
        REFERENCES conversations(canonical_conversation_id) ON DELETE CASCADE,
    favorited_at_utc TEXT NOT NULL
);
"""


def _utc_now() -> str:
    return datetime.now(tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _bounded_name(value: str, *, kind: str) -> tuple[str, str]:
    if not isinstance(value, str):
        raise OrganizationValidationError(f"{kind} name must be a string")
    display = value.strip()
    if not display:
        raise OrganizationValidationError(f"{kind} name must not be blank")
    if len(display) > 128:
        raise OrganizationValidationError(f"{kind} name must be at most 128 characters")
    if any(unicodedata.category(char).startswith("C") for char in display):
        raise OrganizationValidationError(f"{kind} name must not contain control characters")
    normalized = unicodedata.normalize("NFKC", display).casefold()
    return display, normalized


class LibraryOrganizer:
    def __init__(self, library_root: Path):
        self.storage = LibraryStorage(Path(library_root))

    def initialize(self) -> None:
        self.storage.initialize()
        try:
            with self.storage.connection() as connection:
                with connection:
                    connection.executescript(_ORGANIZATION_SCHEMA)
        except sqlite3.Error as exc:
            raise OrganizationConflictError(
                f"failed to initialize organization storage: {exc}"
            ) from exc

    def _require_conversation(self, connection: sqlite3.Connection, canonical_id: str) -> None:
        row = connection.execute(
            "SELECT 1 FROM conversations WHERE canonical_conversation_id = ?",
            (canonical_id,),
        ).fetchone()
        if row is None:
            raise OrganizationNotFoundError(f"conversation not found: {canonical_id}")

    def _require_tag(self, connection: sqlite3.Connection, tag_id: str) -> None:
        row = connection.execute("SELECT 1 FROM tags WHERE tag_id = ?", (tag_id,)).fetchone()
        if row is None:
            raise OrganizationNotFoundError(f"tag not found: {tag_id}")

    def _require_folder(self, connection: sqlite3.Connection, folder_id: str) -> None:
        row = connection.execute(
            "SELECT 1 FROM folders WHERE folder_id = ?", (folder_id,)
        ).fetchone()
        if row is None:
            raise OrganizationNotFoundError(f"folder not found: {folder_id}")

    def create_tag(self, name: str) -> TagRecord:
        display, normalized = _bounded_name(name, kind="tag")
        self.initialize()
        tag_id = f"tag_{uuid.uuid4().hex}"
        created = _utc_now()
        try:
            with self.storage.connection() as connection:
                with connection:
                    connection.execute(
                        "INSERT INTO tags(tag_id, name, normalized_name, created_at_utc) VALUES (?, ?, ?, ?)",
                        (tag_id, display, normalized, created),
                    )
            return TagRecord(tag_id=tag_id, name=display, conversation_count=0, created_at_utc=created)
        except sqlite3.IntegrityError as exc:
            raise OrganizationConflictError(f"tag name already exists: {display}") from exc

    def rename_tag(self, tag_id: str, new_name: str) -> TagRecord:
        display, normalized = _bounded_name(new_name, kind="tag")
        self.initialize()
        try:
            with self.storage.connection() as connection:
                with connection:
                    self._require_tag(connection, tag_id)
                    connection.execute(
                        "UPDATE tags SET name = ?, normalized_name = ? WHERE tag_id = ?",
                        (display, normalized, tag_id),
                    )
        except sqlite3.IntegrityError as exc:
            raise OrganizationConflictError(f"tag name already exists: {display}") from exc
        return next(tag for tag in self.list_tags() if tag.tag_id == tag_id)

    def delete_tag(self, tag_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_tag(connection, tag_id)
                connection.execute("DELETE FROM tags WHERE tag_id = ?", (tag_id,))

    def assign_tag(self, canonical_conversation_id: str, tag_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_conversation(connection, canonical_conversation_id)
                self._require_tag(connection, tag_id)
                connection.execute(
                    """
                    INSERT OR IGNORE INTO conversation_tags(
                        canonical_conversation_id, tag_id, assigned_at_utc
                    ) VALUES (?, ?, ?)
                    """,
                    (canonical_conversation_id, tag_id, _utc_now()),
                )

    def remove_tag(self, canonical_conversation_id: str, tag_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_conversation(connection, canonical_conversation_id)
                self._require_tag(connection, tag_id)
                connection.execute(
                    "DELETE FROM conversation_tags WHERE canonical_conversation_id = ? AND tag_id = ?",
                    (canonical_conversation_id, tag_id),
                )

    def list_tags(self) -> tuple[TagRecord, ...]:
        self.initialize()
        with self.storage.connection() as connection:
            rows = connection.execute(
                """
                SELECT t.tag_id, t.name, t.created_at_utc,
                       COUNT(ct.canonical_conversation_id) AS conversation_count
                FROM tags AS t
                LEFT JOIN conversation_tags AS ct ON ct.tag_id = t.tag_id
                GROUP BY t.tag_id
                ORDER BY t.normalized_name ASC, t.tag_id ASC
                """
            ).fetchall()
        return tuple(
            TagRecord(
                tag_id=row["tag_id"],
                name=row["name"],
                conversation_count=int(row["conversation_count"]),
                created_at_utc=row["created_at_utc"],
            )
            for row in rows
        )

    def list_conversation_tags(self, canonical_conversation_id: str) -> tuple[TagRecord, ...]:
        self.initialize()
        with self.storage.connection() as connection:
            self._require_conversation(connection, canonical_conversation_id)
            rows = connection.execute(
                """
                SELECT t.tag_id, t.name, t.created_at_utc,
                       (SELECT COUNT(*) FROM conversation_tags x WHERE x.tag_id = t.tag_id)
                           AS conversation_count
                FROM tags AS t
                JOIN conversation_tags AS ct ON ct.tag_id = t.tag_id
                WHERE ct.canonical_conversation_id = ?
                ORDER BY t.normalized_name ASC, t.tag_id ASC
                """,
                (canonical_conversation_id,),
            ).fetchall()
        return tuple(
            TagRecord(
                tag_id=row["tag_id"],
                name=row["name"],
                conversation_count=int(row["conversation_count"]),
                created_at_utc=row["created_at_utc"],
            )
            for row in rows
        )

    def create_folder(self, name: str, *, parent_folder_id: str | None = None) -> FolderRecord:
        display, normalized = _bounded_name(name, kind="folder")
        self.initialize()
        folder_id = f"folder_{uuid.uuid4().hex}"
        created = _utc_now()
        try:
            with self.storage.connection() as connection:
                with connection:
                    if parent_folder_id is not None:
                        self._require_folder(connection, parent_folder_id)
                    connection.execute(
                        """
                        INSERT INTO folders(
                            folder_id, parent_folder_id, name, normalized_name, created_at_utc
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                        (folder_id, parent_folder_id, display, normalized, created),
                    )
        except sqlite3.IntegrityError as exc:
            raise OrganizationConflictError(
                f"folder name already exists under that parent: {display}"
            ) from exc
        return FolderRecord(
            folder_id=folder_id,
            parent_folder_id=parent_folder_id,
            name=display,
            child_count=0,
            conversation_count=0,
            created_at_utc=created,
        )

    def _assert_folder_move_is_acyclic(
        self,
        connection: sqlite3.Connection,
        folder_id: str,
        new_parent_folder_id: str | None,
    ) -> None:
        if new_parent_folder_id is None:
            return
        if folder_id == new_parent_folder_id:
            raise OrganizationConflictError("folder cannot be its own parent")
        current: str | None = new_parent_folder_id
        seen: set[str] = set()
        while current is not None:
            if current == folder_id:
                raise OrganizationConflictError("folder move would create a hierarchy cycle")
            if current in seen:
                raise OrganizationConflictError("existing folder hierarchy contains a cycle")
            seen.add(current)
            row = connection.execute(
                "SELECT parent_folder_id FROM folders WHERE folder_id = ?", (current,)
            ).fetchone()
            if row is None:
                raise OrganizationNotFoundError(f"folder not found: {current}")
            current = row["parent_folder_id"]

    def move_folder(self, folder_id: str, new_parent_folder_id: str | None) -> None:
        self.initialize()
        try:
            with self.storage.connection() as connection:
                with connection:
                    self._require_folder(connection, folder_id)
                    if new_parent_folder_id is not None:
                        self._require_folder(connection, new_parent_folder_id)
                    self._assert_folder_move_is_acyclic(
                        connection, folder_id, new_parent_folder_id
                    )
                    connection.execute(
                        "UPDATE folders SET parent_folder_id = ? WHERE folder_id = ?",
                        (new_parent_folder_id, folder_id),
                    )
        except sqlite3.IntegrityError as exc:
            raise OrganizationConflictError(
                "folder move conflicts with an existing sibling name"
            ) from exc

    def rename_folder(self, folder_id: str, new_name: str) -> None:
        display, normalized = _bounded_name(new_name, kind="folder")
        self.initialize()
        try:
            with self.storage.connection() as connection:
                with connection:
                    self._require_folder(connection, folder_id)
                    connection.execute(
                        "UPDATE folders SET name = ?, normalized_name = ? WHERE folder_id = ?",
                        (display, normalized, folder_id),
                    )
        except sqlite3.IntegrityError as exc:
            raise OrganizationConflictError(
                f"folder name already exists under that parent: {display}"
            ) from exc

    def delete_folder(self, folder_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_folder(connection, folder_id)
                child_count = int(
                    connection.execute(
                        "SELECT COUNT(*) FROM folders WHERE parent_folder_id = ?", (folder_id,)
                    ).fetchone()[0]
                )
                assignment_count = int(
                    connection.execute(
                        "SELECT COUNT(*) FROM conversation_folder_assignments WHERE folder_id = ?",
                        (folder_id,),
                    ).fetchone()[0]
                )
                if child_count or assignment_count:
                    raise OrganizationConflictError(
                        "folder must be empty and have no child folders before deletion"
                    )
                connection.execute("DELETE FROM folders WHERE folder_id = ?", (folder_id,))

    def assign_folder(self, canonical_conversation_id: str, folder_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_conversation(connection, canonical_conversation_id)
                self._require_folder(connection, folder_id)
                connection.execute(
                    """
                    INSERT INTO conversation_folder_assignments(
                        canonical_conversation_id, folder_id, assigned_at_utc
                    ) VALUES (?, ?, ?)
                    ON CONFLICT(canonical_conversation_id)
                    DO UPDATE SET folder_id = excluded.folder_id,
                                  assigned_at_utc = excluded.assigned_at_utc
                    """,
                    (canonical_conversation_id, folder_id, _utc_now()),
                )

    def unassign_folder(self, canonical_conversation_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_conversation(connection, canonical_conversation_id)
                connection.execute(
                    "DELETE FROM conversation_folder_assignments WHERE canonical_conversation_id = ?",
                    (canonical_conversation_id,),
                )

    def list_folders(self) -> tuple[FolderRecord, ...]:
        self.initialize()
        with self.storage.connection() as connection:
            rows = connection.execute(
                """
                SELECT f.folder_id, f.parent_folder_id, f.name, f.created_at_utc,
                       (SELECT COUNT(*) FROM folders child
                        WHERE child.parent_folder_id = f.folder_id) AS child_count,
                       (SELECT COUNT(*) FROM conversation_folder_assignments a
                        WHERE a.folder_id = f.folder_id) AS conversation_count
                FROM folders AS f
                ORDER BY COALESCE(f.parent_folder_id, ''), f.normalized_name, f.folder_id
                """
            ).fetchall()
        return tuple(
            FolderRecord(
                folder_id=row["folder_id"],
                parent_folder_id=row["parent_folder_id"],
                name=row["name"],
                child_count=int(row["child_count"]),
                conversation_count=int(row["conversation_count"]),
                created_at_utc=row["created_at_utc"],
            )
            for row in rows
        )

    def favorite(self, canonical_conversation_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_conversation(connection, canonical_conversation_id)
                connection.execute(
                    """
                    INSERT OR IGNORE INTO favorite_conversations(
                        canonical_conversation_id, favorited_at_utc
                    ) VALUES (?, ?)
                    """,
                    (canonical_conversation_id, _utc_now()),
                )

    def unfavorite(self, canonical_conversation_id: str) -> None:
        self.initialize()
        with self.storage.connection() as connection:
            with connection:
                self._require_conversation(connection, canonical_conversation_id)
                connection.execute(
                    "DELETE FROM favorite_conversations WHERE canonical_conversation_id = ?",
                    (canonical_conversation_id,),
                )

    def list_favorites(self) -> tuple[FavoriteConversationRecord, ...]:
        self.initialize()
        with self.storage.connection() as connection:
            rows = connection.execute(
                """
                SELECT c.canonical_conversation_id, c.provider, c.source_conversation_id,
                       c.title, f.favorited_at_utc
                FROM favorite_conversations AS f
                JOIN conversations AS c
                  ON c.canonical_conversation_id = f.canonical_conversation_id
                ORDER BY f.favorited_at_utc ASC, c.canonical_conversation_id ASC
                """
            ).fetchall()
        return tuple(
            FavoriteConversationRecord(
                canonical_conversation_id=row["canonical_conversation_id"],
                provider=row["provider"],
                source_conversation_id=row["source_conversation_id"],
                title=row["title"],
                favorited_at_utc=row["favorited_at_utc"],
            )
            for row in rows
        )
