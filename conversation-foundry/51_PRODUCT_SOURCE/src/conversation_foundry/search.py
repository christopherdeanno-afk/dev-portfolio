"""Local SQLite FTS5 indexing and bounded literal-token search."""

from __future__ import annotations

import re
import sqlite3
from pathlib import Path

from .errors import SearchIndexError, SearchIndexStaleError, SearchQueryError
from .organization import LibraryOrganizer
from .models import (
    ConversationSearchResult,
    MessageSearchResult,
    SearchIndexStatus,
)
from .storage import LibraryStorage

SEARCH_INDEX_VERSION = "1"

_INDEX_SCHEMA = """
CREATE TABLE IF NOT EXISTS search_index_metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS conversation_fts USING fts5(
    canonical_conversation_id UNINDEXED,
    title,
    tokenize = 'unicode61 remove_diacritics 2'
);

CREATE VIRTUAL TABLE IF NOT EXISTS message_fts USING fts5(
    canonical_message_id UNINDEXED,
    canonical_conversation_id UNINDEXED,
    role UNINDEXED,
    content_text,
    tokenize = 'unicode61 remove_diacritics 2'
);

CREATE TRIGGER IF NOT EXISTS cf_search_conversations_insert
AFTER INSERT ON conversations
BEGIN
    INSERT INTO conversation_fts(canonical_conversation_id, title)
    VALUES (new.canonical_conversation_id, new.title);
END;

CREATE TRIGGER IF NOT EXISTS cf_search_conversations_update
AFTER UPDATE OF title ON conversations
BEGIN
    DELETE FROM conversation_fts
    WHERE canonical_conversation_id = old.canonical_conversation_id;
    INSERT INTO conversation_fts(canonical_conversation_id, title)
    VALUES (new.canonical_conversation_id, new.title);
END;

CREATE TRIGGER IF NOT EXISTS cf_search_conversations_delete
AFTER DELETE ON conversations
BEGIN
    DELETE FROM conversation_fts
    WHERE canonical_conversation_id = old.canonical_conversation_id;
END;

CREATE TRIGGER IF NOT EXISTS cf_search_messages_insert
AFTER INSERT ON messages
BEGIN
    INSERT INTO message_fts(
        canonical_message_id, canonical_conversation_id, role, content_text
    )
    VALUES (
        new.canonical_message_id, new.canonical_conversation_id,
        new.role, new.content_text
    );
END;

CREATE TRIGGER IF NOT EXISTS cf_search_messages_update
AFTER UPDATE OF role, content_text, canonical_conversation_id ON messages
BEGIN
    DELETE FROM message_fts
    WHERE canonical_message_id = old.canonical_message_id;
    INSERT INTO message_fts(
        canonical_message_id, canonical_conversation_id, role, content_text
    )
    VALUES (
        new.canonical_message_id, new.canonical_conversation_id,
        new.role, new.content_text
    );
END;

CREATE TRIGGER IF NOT EXISTS cf_search_messages_delete
AFTER DELETE ON messages
BEGIN
    DELETE FROM message_fts
    WHERE canonical_message_id = old.canonical_message_id;
END;
"""

_EXPECTED_TRIGGERS = {
    "cf_search_conversations_insert",
    "cf_search_conversations_update",
    "cf_search_conversations_delete",
    "cf_search_messages_insert",
    "cf_search_messages_update",
    "cf_search_messages_delete",
}

_WORD_RE = re.compile(r"\w+", flags=re.UNICODE)


def _bounded_match_expression(query: str) -> str:
    """Convert user text into an AND of literal Unicode word tokens.

    FTS operators supplied by the caller are never passed through. Advanced
    query syntax is intentionally outside this first verified search slice.
    """

    if not isinstance(query, str):
        raise SearchQueryError("query must be text")
    tokens = _WORD_RE.findall(query)
    if not tokens:
        raise SearchQueryError("query must contain at least one searchable word token")
    if len(tokens) > 64:
        raise SearchQueryError("query exceeds the current 64-token search limit")
    return " AND ".join(f'"{token}"' for token in tokens)


def _validate_window(limit: int, offset: int) -> None:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 200:
        raise SearchQueryError("limit must be an integer from 1 through 200")
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        raise SearchQueryError("offset must be a non-negative integer")


class SearchIndexManager:
    def __init__(self, library_root: Path):
        self.storage = LibraryStorage(Path(library_root))

    def _create_schema(self, connection: sqlite3.Connection) -> None:
        try:
            connection.executescript(_INDEX_SCHEMA)
        except sqlite3.Error as exc:
            raise SearchIndexError(
                f"SQLite FTS5 search index is unavailable: {exc}"
            ) from exc

    def rebuild(self) -> SearchIndexStatus:
        """Rebuild title/message indexes from canonical SQLite rows."""

        self.storage.initialize()
        try:
            with self.storage.connection() as connection:
                with connection:
                    self._create_schema(connection)
                    connection.execute("DELETE FROM conversation_fts")
                    connection.execute("DELETE FROM message_fts")
                    connection.execute(
                        """
                        INSERT INTO conversation_fts (
                            canonical_conversation_id, title
                        )
                        SELECT canonical_conversation_id, title
                        FROM conversations
                        ORDER BY canonical_conversation_id
                        """
                    )
                    connection.execute(
                        """
                        INSERT INTO message_fts (
                            canonical_message_id, canonical_conversation_id,
                            role, content_text
                        )
                        SELECT canonical_message_id, canonical_conversation_id,
                               role, content_text
                        FROM messages
                        ORDER BY canonical_conversation_id, sequence_index
                        """
                    )
                    connection.execute(
                        """
                        INSERT INTO search_index_metadata(key, value)
                        VALUES('index_version', ?)
                        ON CONFLICT(key) DO UPDATE SET value = excluded.value
                        """,
                        (SEARCH_INDEX_VERSION,),
                    )
            return self.status()
        except SearchIndexError:
            raise
        except sqlite3.Error as exc:
            raise SearchIndexError(f"failed to rebuild search index: {exc}") from exc

    def status(self) -> SearchIndexStatus:
        self.storage.initialize()
        try:
            with self.storage.connection() as connection:
                canonical_conversations = int(
                    connection.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]
                )
                canonical_messages = int(
                    connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
                )
                tables = {
                    row[0]
                    for row in connection.execute(
                        "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')"
                    ).fetchall()
                }
                if not {"conversation_fts", "message_fts", "search_index_metadata"}.issubset(
                    tables
                ):
                    return SearchIndexStatus(
                        index_version=None,
                        maintenance_triggers_present=False,
                        canonical_conversation_count=canonical_conversations,
                        indexed_conversation_count=0,
                        canonical_message_count=canonical_messages,
                        indexed_message_count=0,
                        is_current=False,
                    )
                indexed_conversations = int(
                    connection.execute("SELECT COUNT(*) FROM conversation_fts").fetchone()[0]
                )
                indexed_messages = int(
                    connection.execute("SELECT COUNT(*) FROM message_fts").fetchone()[0]
                )
                row = connection.execute(
                    "SELECT value FROM search_index_metadata WHERE key = 'index_version'"
                ).fetchone()
                index_version = str(row[0]) if row is not None else None
                trigger_names = {
                    row[0]
                    for row in connection.execute(
                        "SELECT name FROM sqlite_master WHERE type = 'trigger'"
                    ).fetchall()
                }
                maintenance_triggers_present = _EXPECTED_TRIGGERS.issubset(trigger_names)
                current = (
                    index_version == SEARCH_INDEX_VERSION
                    and maintenance_triggers_present
                    and canonical_conversations == indexed_conversations
                    and canonical_messages == indexed_messages
                )
                return SearchIndexStatus(
                    index_version=index_version,
                    maintenance_triggers_present=maintenance_triggers_present,
                    canonical_conversation_count=canonical_conversations,
                    indexed_conversation_count=indexed_conversations,
                    canonical_message_count=canonical_messages,
                    indexed_message_count=indexed_messages,
                    is_current=current,
                )
        except sqlite3.Error as exc:
            raise SearchIndexError(f"failed to inspect search index: {exc}") from exc

    def require_current(self) -> SearchIndexStatus:
        status = self.status()
        if not status.is_current:
            raise SearchIndexStaleError(
                "search index is absent or stale; rebuild it before querying"
            )
        return status


class SearchService:
    def __init__(self, library_root: Path):
        self.storage = LibraryStorage(Path(library_root))
        self.index = SearchIndexManager(Path(library_root))
        self.organizer = LibraryOrganizer(Path(library_root))

    def _organization_filters(
        self,
        *,
        tag_id: str | None,
        folder_id: str | None,
        favorites_only: bool,
        conversation_alias: str,
    ) -> tuple[str, list[object]]:
        if tag_id is not None and (not isinstance(tag_id, str) or not tag_id):
            raise SearchQueryError("tag_id must be a non-empty string when supplied")
        if folder_id is not None and (not isinstance(folder_id, str) or not folder_id):
            raise SearchQueryError("folder_id must be a non-empty string when supplied")
        if not isinstance(favorites_only, bool):
            raise SearchQueryError("favorites_only must be boolean")
        if not any((tag_id, folder_id, favorites_only)):
            return "", []

        self.organizer.initialize()
        clauses: list[str] = []
        parameters: list[object] = []
        if tag_id is not None:
            clauses.append(
                "EXISTS (SELECT 1 FROM conversation_tags ct "
                f"WHERE ct.canonical_conversation_id = {conversation_alias}.canonical_conversation_id "
                "AND ct.tag_id = ?)"
            )
            parameters.append(tag_id)
        if folder_id is not None:
            clauses.append(
                "EXISTS (SELECT 1 FROM conversation_folder_assignments cfa "
                f"WHERE cfa.canonical_conversation_id = {conversation_alias}.canonical_conversation_id "
                "AND cfa.folder_id = ?)"
            )
            parameters.append(folder_id)
        if favorites_only:
            clauses.append(
                "EXISTS (SELECT 1 FROM favorite_conversations fc "
                f"WHERE fc.canonical_conversation_id = {conversation_alias}.canonical_conversation_id)"
            )
        return "".join(f" AND {clause}" for clause in clauses), parameters

    def search_messages(
        self,
        query: str,
        *,
        role: str | None = None,
        tag_id: str | None = None,
        folder_id: str | None = None,
        favorites_only: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[MessageSearchResult, ...]:
        match = _bounded_match_expression(query)
        _validate_window(limit, offset)
        if role is not None and (not isinstance(role, str) or not role):
            raise SearchQueryError("role must be a non-empty string when supplied")
        self.index.require_current()
        filter_sql, filter_parameters = self._organization_filters(
            tag_id=tag_id,
            folder_id=folder_id,
            favorites_only=favorites_only,
            conversation_alias="c",
        )

        sql = """
            SELECT
                mf.canonical_message_id,
                mf.canonical_conversation_id,
                c.provider,
                c.source_conversation_id,
                c.title AS conversation_title,
                m.role,
                m.sequence_index,
                m.content_text,
                snippet(message_fts, 3, '[', ']', '…', 18) AS snippet,
                bm25(message_fts) AS rank
            FROM message_fts AS mf
            JOIN messages AS m
              ON m.canonical_message_id = mf.canonical_message_id
            JOIN conversations AS c
              ON c.canonical_conversation_id = mf.canonical_conversation_id
            WHERE message_fts MATCH ?
        """
        parameters: list[object] = [match]
        if role is not None:
            sql += " AND m.role = ?"
            parameters.append(role)
        sql += filter_sql
        parameters.extend(filter_parameters)
        sql += " ORDER BY rank ASC, c.canonical_conversation_id ASC, m.sequence_index ASC LIMIT ? OFFSET ?"
        parameters.extend([limit, offset])

        try:
            with self.storage.connection() as connection:
                rows = connection.execute(sql, parameters).fetchall()
        except sqlite3.Error as exc:
            raise SearchIndexError(f"message search failed: {exc}") from exc

        return tuple(
            MessageSearchResult(
                canonical_message_id=row["canonical_message_id"],
                canonical_conversation_id=row["canonical_conversation_id"],
                provider=row["provider"],
                source_conversation_id=row["source_conversation_id"],
                conversation_title=row["conversation_title"],
                role=row["role"],
                sequence_index=row["sequence_index"],
                content_text=row["content_text"],
                snippet=row["snippet"],
                rank=float(row["rank"]),
            )
            for row in rows
        )

    def search_conversation_titles(
        self,
        query: str,
        *,
        tag_id: str | None = None,
        folder_id: str | None = None,
        favorites_only: bool = False,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[ConversationSearchResult, ...]:
        match = _bounded_match_expression(query)
        _validate_window(limit, offset)
        self.index.require_current()
        filter_sql, filter_parameters = self._organization_filters(
            tag_id=tag_id,
            folder_id=folder_id,
            favorites_only=favorites_only,
            conversation_alias="c",
        )
        sql = """
            SELECT
                cf.canonical_conversation_id,
                c.provider,
                c.source_conversation_id,
                c.title,
                snippet(conversation_fts, 1, '[', ']', '…', 12) AS snippet,
                bm25(conversation_fts) AS rank
            FROM conversation_fts AS cf
            JOIN conversations AS c
              ON c.canonical_conversation_id = cf.canonical_conversation_id
            WHERE conversation_fts MATCH ?
        """
        parameters: list[object] = [match]
        sql += filter_sql
        parameters.extend(filter_parameters)
        sql += " ORDER BY rank ASC, c.canonical_conversation_id ASC LIMIT ? OFFSET ?"
        parameters.extend([limit, offset])
        try:
            with self.storage.connection() as connection:
                rows = connection.execute(sql, parameters).fetchall()
        except sqlite3.Error as exc:
            raise SearchIndexError(f"conversation-title search failed: {exc}") from exc

        return tuple(
            ConversationSearchResult(
                canonical_conversation_id=row["canonical_conversation_id"],
                provider=row["provider"],
                source_conversation_id=row["source_conversation_id"],
                title=row["title"],
                snippet=row["snippet"],
                rank=float(row["rank"]),
            )
            for row in rows
        )
