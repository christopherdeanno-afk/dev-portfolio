"""SQLite persistence, identity registry, deduplication, and library inventory."""

from __future__ import annotations

import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Iterable, Iterator

from .errors import IdentityConflictError, StorageError
from .identity import conversation_identity_id, source_record_sha256
from .models import (
    CanonicalConversation,
    CanonicalMessage,
    ConversationCatalogEntry,
    ImportCatalogEntry,
    LibrarySummary,
    SourceReceipt,
    StorageWriteSummary,
    StoredConversation,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS imports (
    import_id TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    format_profile TEXT NOT NULL,
    source_filename TEXT NOT NULL,
    source_size_bytes INTEGER NOT NULL CHECK(source_size_bytes >= 0),
    source_sha256 TEXT NOT NULL,
    preserved_relative_path TEXT NOT NULL,
    manifest_relative_path TEXT NOT NULL,
    imported_at_utc TEXT NOT NULL,
    repeated_source_import_id TEXT
);

CREATE TABLE IF NOT EXISTS conversations (
    canonical_conversation_id TEXT PRIMARY KEY,
    import_id TEXT NOT NULL REFERENCES imports(import_id) ON DELETE RESTRICT,
    provider TEXT NOT NULL,
    source_conversation_id TEXT NOT NULL,
    title TEXT NOT NULL,
    created_at_utc TEXT,
    updated_at_utc TEXT,
    current_node_id TEXT,
    source_record_json TEXT NOT NULL,
    UNIQUE(import_id, source_conversation_id)
);

CREATE TABLE IF NOT EXISTS messages (
    canonical_message_id TEXT PRIMARY KEY,
    canonical_conversation_id TEXT NOT NULL
        REFERENCES conversations(canonical_conversation_id) ON DELETE CASCADE,
    source_message_id TEXT NOT NULL,
    source_node_id TEXT NOT NULL,
    parent_source_node_id TEXT,
    sequence_index INTEGER NOT NULL CHECK(sequence_index >= 0),
    role TEXT NOT NULL,
    created_at_utc TEXT,
    content_text TEXT NOT NULL,
    source_record_json TEXT NOT NULL,
    UNIQUE(canonical_conversation_id, source_node_id),
    UNIQUE(canonical_conversation_id, sequence_index)
);

CREATE TABLE IF NOT EXISTS conversation_identities (
    identity_id TEXT PRIMARY KEY,
    provider TEXT NOT NULL,
    source_conversation_id TEXT NOT NULL,
    canonical_conversation_id TEXT NOT NULL UNIQUE
        REFERENCES conversations(canonical_conversation_id) ON DELETE RESTRICT,
    source_record_sha256 TEXT NOT NULL,
    UNIQUE(provider, source_conversation_id)
);

CREATE TABLE IF NOT EXISTS import_conversation_observations (
    import_id TEXT NOT NULL REFERENCES imports(import_id) ON DELETE CASCADE,
    identity_id TEXT NOT NULL
        REFERENCES conversation_identities(identity_id) ON DELETE RESTRICT,
    observed_source_record_sha256 TEXT NOT NULL,
    classification TEXT NOT NULL CHECK(
        classification IN ('new', 'exact_reuse', 'legacy_primary', 'legacy_exact_reuse')
    ),
    PRIMARY KEY(import_id, identity_id)
);

CREATE INDEX IF NOT EXISTS idx_conversations_import
    ON conversations(import_id);
CREATE INDEX IF NOT EXISTS idx_messages_conversation_sequence
    ON messages(canonical_conversation_id, sequence_index);
CREATE INDEX IF NOT EXISTS idx_identity_provider_source
    ON conversation_identities(provider, source_conversation_id);
CREATE INDEX IF NOT EXISTS idx_observations_identity
    ON import_conversation_observations(identity_id);
"""


class LibraryStorage:
    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.database_path = self.library_root / "library.sqlite3"

    def _connect(self) -> sqlite3.Connection:
        self.library_root.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute("PRAGMA synchronous = FULL")
        return connection

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Yield a configured connection and always close it on exit."""

        with closing(self._connect()) as connection:
            yield connection

    def _ensure_schema(self, connection: sqlite3.Connection) -> None:
        connection.executescript(_SCHEMA)
        import_columns = {
            str(row[1]) for row in connection.execute("PRAGMA table_info(imports)").fetchall()
        }
        if "repeated_source_import_id" not in import_columns:
            connection.execute(
                "ALTER TABLE imports ADD COLUMN repeated_source_import_id TEXT"
            )
        connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_imports_source_identity "
            "ON imports(provider, format_profile, source_sha256)"
        )

    def _backfill_repeated_source_links(self, connection: sqlite3.Connection) -> None:
        groups = connection.execute(
            """
            SELECT provider, format_profile, source_sha256
            FROM imports
            GROUP BY provider, format_profile, source_sha256
            HAVING COUNT(*) > 1
            """
        ).fetchall()
        for group in groups:
            rows = connection.execute(
                """
                SELECT import_id
                FROM imports
                WHERE provider = ? AND format_profile = ? AND source_sha256 = ?
                ORDER BY imported_at_utc ASC, import_id ASC
                """,
                (group["provider"], group["format_profile"], group["source_sha256"]),
            ).fetchall()
            primary = str(rows[0]["import_id"])
            for row in rows[1:]:
                connection.execute(
                    "UPDATE imports SET repeated_source_import_id = ? WHERE import_id = ?",
                    (primary, row["import_id"]),
                )

    def _backfill_identity_registry(self, connection: sqlite3.Connection) -> None:
        """Migrate Pass 01/02 rows into the Pass 03 identity registry.

        Mature libraries take a metadata-only fast path.  Expensive hashing of
        stored raw conversation JSON is reserved for genuine legacy/partial
        migration states so normal reads do not scale with the full source corpus.

        Legacy duplicate rows are consolidated only when their canonicalized raw
        conversation records are byte-identical.  Divergent records sharing a
        provider/source ID fail closed instead of being guessed together.
        """

        missing_identity = connection.execute(
            """
            SELECT 1
            FROM conversations AS c
            LEFT JOIN conversation_identities AS ci
              ON ci.provider = c.provider
             AND ci.source_conversation_id = c.source_conversation_id
            WHERE ci.identity_id IS NULL
            LIMIT 1
            """
        ).fetchone()
        duplicate_identity_group = connection.execute(
            """
            SELECT 1
            FROM conversations
            GROUP BY provider, source_conversation_id
            HAVING COUNT(*) > 1
            LIMIT 1
            """
        ).fetchone()
        missing_observation = connection.execute(
            """
            SELECT 1
            FROM conversations AS c
            JOIN conversation_identities AS ci
              ON ci.provider = c.provider
             AND ci.source_conversation_id = c.source_conversation_id
            LEFT JOIN import_conversation_observations AS o
              ON o.import_id = c.import_id
             AND o.identity_id = ci.identity_id
            WHERE o.import_id IS NULL
            LIMIT 1
            """
        ).fetchone()
        if (
            missing_identity is None
            and duplicate_identity_group is None
            and missing_observation is None
        ):
            return

        groups = connection.execute(
            """
            SELECT provider, source_conversation_id
            FROM conversations
            GROUP BY provider, source_conversation_id
            """
        ).fetchall()
        for group in groups:
            existing_identity = connection.execute(
                """
                SELECT identity_id, canonical_conversation_id, source_record_sha256
                FROM conversation_identities
                WHERE provider = ? AND source_conversation_id = ?
                """,
                (group["provider"], group["source_conversation_id"]),
            ).fetchone()
            rows = connection.execute(
                """
                SELECT c.*, i.imported_at_utc
                FROM conversations AS c
                JOIN imports AS i ON i.import_id = c.import_id
                WHERE c.provider = ? AND c.source_conversation_id = ?
                ORDER BY i.imported_at_utc ASC, c.import_id ASC,
                         c.canonical_conversation_id ASC
                """,
                (group["provider"], group["source_conversation_id"]),
            ).fetchall()
            if not rows:
                continue
            if existing_identity is not None and len(rows) == 1:
                fingerprint = str(existing_identity["source_record_sha256"])
            else:
                fingerprints = {
                    source_record_sha256(str(row["source_record_json"])) for row in rows
                }
                if len(fingerprints) != 1:
                    raise IdentityConflictError(
                        "legacy library contains changed records for stable identity "
                        f"{group['provider']}:{group['source_conversation_id']}; "
                        "automatic consolidation is blocked"
                    )
                fingerprint = next(iter(fingerprints))
            primary = rows[0]
            identity_id = conversation_identity_id(
                str(group["provider"]), str(group["source_conversation_id"])
            )
            if existing_identity is None:
                connection.execute(
                    """
                    INSERT INTO conversation_identities (
                        identity_id, provider, source_conversation_id,
                        canonical_conversation_id, source_record_sha256
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        identity_id,
                        group["provider"],
                        group["source_conversation_id"],
                        primary["canonical_conversation_id"],
                        fingerprint,
                    ),
                )
            else:
                identity_id = str(existing_identity["identity_id"])

            for index, row in enumerate(rows):
                observed = connection.execute(
                    """
                    SELECT 1 FROM import_conversation_observations
                    WHERE import_id = ? AND identity_id = ?
                    """,
                    (row["import_id"], identity_id),
                ).fetchone()
                if observed is not None:
                    continue
                connection.execute(
                    """
                    INSERT INTO import_conversation_observations (
                        import_id, identity_id, observed_source_record_sha256,
                        classification
                    ) VALUES (?, ?, ?, ?)
                    """,
                    (
                        row["import_id"],
                        identity_id,
                        fingerprint,
                        "legacy_primary" if index == 0 else "legacy_exact_reuse",
                    ),
                )

            for duplicate in rows[1:]:
                connection.execute(
                    "DELETE FROM conversations WHERE canonical_conversation_id = ?",
                    (duplicate["canonical_conversation_id"],),
                )

    def _prepare_schema(self, connection: sqlite3.Connection) -> None:
        self._ensure_schema(connection)
        self._backfill_identity_registry(connection)
        self._backfill_repeated_source_links(connection)

    def initialize(self) -> None:
        try:
            with self.connection() as connection:
                with connection:
                    self._prepare_schema(connection)
        except IdentityConflictError:
            raise
        except sqlite3.Error as exc:
            raise StorageError(f"failed to initialize library storage: {exc}") from exc

    def _insert_conversation(
        self,
        connection: sqlite3.Connection,
        receipt: SourceReceipt,
        conversation: CanonicalConversation,
    ) -> None:
        connection.execute(
            """
            INSERT INTO conversations (
                canonical_conversation_id, import_id, provider,
                source_conversation_id, title, created_at_utc,
                updated_at_utc, current_node_id, source_record_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                conversation.canonical_conversation_id,
                receipt.import_id,
                conversation.provider,
                conversation.source_conversation_id,
                conversation.title,
                conversation.created_at_utc,
                conversation.updated_at_utc,
                conversation.current_node_id,
                conversation.source_record_json,
            ),
        )
        connection.executemany(
            """
            INSERT INTO messages (
                canonical_message_id, canonical_conversation_id,
                source_message_id, source_node_id, parent_source_node_id,
                sequence_index, role, created_at_utc, content_text,
                source_record_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    message.canonical_message_id,
                    conversation.canonical_conversation_id,
                    message.source_message_id,
                    message.source_node_id,
                    message.parent_source_node_id,
                    message.sequence_index,
                    message.role,
                    message.created_at_utc,
                    message.content_text,
                    message.source_record_json,
                )
                for message in conversation.messages
            ],
        )

    def store_import(
        self,
        receipt: SourceReceipt,
        conversations: Iterable[CanonicalConversation],
        *,
        verified_provider: str,
        verified_format_profile: str,
    ) -> StorageWriteSummary:
        conversation_ids: list[str] = []
        conversation_count = 0
        message_count = 0
        new_conversation_count = 0
        reused_conversation_count = 0
        repeated_source_import_id: str | None = None
        try:
            with self.connection() as connection:
                with connection:
                    self._prepare_schema(connection)
                    repeated_row = connection.execute(
                        """
                        SELECT import_id
                        FROM imports
                        WHERE provider = ? AND format_profile = ? AND source_sha256 = ?
                        ORDER BY imported_at_utc ASC, import_id ASC
                        LIMIT 1
                        """,
                        (
                            verified_provider,
                            verified_format_profile,
                            receipt.source_sha256,
                        ),
                    ).fetchone()
                    if repeated_row is not None:
                        repeated_source_import_id = str(repeated_row["import_id"])

                    connection.execute(
                        """
                        INSERT INTO imports (
                            import_id, provider, format_profile, source_filename,
                            source_size_bytes, source_sha256, preserved_relative_path,
                            manifest_relative_path, imported_at_utc,
                            repeated_source_import_id
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            receipt.import_id,
                            verified_provider,
                            verified_format_profile,
                            receipt.source_filename,
                            receipt.source_size_bytes,
                            receipt.source_sha256,
                            receipt.preserved_relative_path,
                            receipt.manifest_relative_path,
                            receipt.imported_at_utc,
                            repeated_source_import_id,
                        ),
                    )

                    for conversation in conversations:
                        if conversation.provider != verified_provider:
                            raise IdentityConflictError(
                                "canonical conversation provider differs from verified import provider"
                            )
                        identity_id = conversation_identity_id(
                            conversation.provider, conversation.source_conversation_id
                        )
                        fingerprint = source_record_sha256(conversation.source_record_json)
                        identity = connection.execute(
                            """
                            SELECT identity_id, canonical_conversation_id,
                                   source_record_sha256
                            FROM conversation_identities
                            WHERE provider = ? AND source_conversation_id = ?
                            """,
                            (conversation.provider, conversation.source_conversation_id),
                        ).fetchone()

                        if identity is None:
                            self._insert_conversation(connection, receipt, conversation)
                            connection.execute(
                                """
                                INSERT INTO conversation_identities (
                                    identity_id, provider, source_conversation_id,
                                    canonical_conversation_id, source_record_sha256
                                ) VALUES (?, ?, ?, ?, ?)
                                """,
                                (
                                    identity_id,
                                    conversation.provider,
                                    conversation.source_conversation_id,
                                    conversation.canonical_conversation_id,
                                    fingerprint,
                                ),
                            )
                            canonical_id = conversation.canonical_conversation_id
                            classification = "new"
                            new_conversation_count += 1
                        else:
                            identity_id = str(identity["identity_id"])
                            duplicate_in_same_import = connection.execute(
                                """
                                SELECT 1 FROM import_conversation_observations
                                WHERE import_id = ? AND identity_id = ?
                                """,
                                (receipt.import_id, identity_id),
                            ).fetchone()
                            if duplicate_in_same_import is not None:
                                raise IdentityConflictError(
                                    "same provider/source conversation identity appears more than "
                                    f"once in one import: {conversation.provider}:"
                                    f"{conversation.source_conversation_id}"
                                )
                            if str(identity["source_record_sha256"]) != fingerprint:
                                raise IdentityConflictError(
                                    "changed record observed for stable provider/source identity "
                                    f"{conversation.provider}:{conversation.source_conversation_id}; "
                                    "version/merge semantics are not implemented yet"
                                )
                            canonical_id = str(identity["canonical_conversation_id"])
                            classification = "exact_reuse"
                            reused_conversation_count += 1

                        connection.execute(
                            """
                            INSERT INTO import_conversation_observations (
                                import_id, identity_id, observed_source_record_sha256,
                                classification
                            ) VALUES (?, ?, ?, ?)
                            """,
                            (
                                receipt.import_id,
                                identity_id,
                                fingerprint,
                                classification,
                            ),
                        )
                        conversation_ids.append(canonical_id)
                        conversation_count += 1
                        message_count += len(conversation.messages)

            return StorageWriteSummary(
                canonical_conversation_ids=tuple(conversation_ids),
                conversation_count=conversation_count,
                message_count=message_count,
                new_conversation_count=new_conversation_count,
                reused_conversation_count=reused_conversation_count,
                repeated_source_import_id=repeated_source_import_id,
            )
        except IdentityConflictError:
            raise
        except sqlite3.Error as exc:
            raise StorageError(f"failed to persist import: {exc}") from exc

    def retrieve_conversation(self, canonical_conversation_id: str) -> StoredConversation:
        try:
            with self.connection() as connection:
                with connection:
                    self._prepare_schema(connection)
                row = connection.execute(
                    "SELECT * FROM conversations WHERE canonical_conversation_id = ?",
                    (canonical_conversation_id,),
                ).fetchone()
                if row is None:
                    raise StorageError(
                        f"conversation not found: {canonical_conversation_id}"
                    )
                message_rows = connection.execute(
                    """
                    SELECT * FROM messages
                    WHERE canonical_conversation_id = ?
                    ORDER BY sequence_index ASC
                    """,
                    (canonical_conversation_id,),
                ).fetchall()
                messages = tuple(
                    CanonicalMessage(
                        canonical_message_id=message["canonical_message_id"],
                        source_message_id=message["source_message_id"],
                        source_node_id=message["source_node_id"],
                        parent_source_node_id=message["parent_source_node_id"],
                        sequence_index=message["sequence_index"],
                        role=message["role"],
                        created_at_utc=message["created_at_utc"],
                        content_text=message["content_text"],
                        source_record_json=message["source_record_json"],
                    )
                    for message in message_rows
                )
                conversation = CanonicalConversation(
                    canonical_conversation_id=row["canonical_conversation_id"],
                    provider=row["provider"],
                    source_conversation_id=row["source_conversation_id"],
                    title=row["title"],
                    created_at_utc=row["created_at_utc"],
                    updated_at_utc=row["updated_at_utc"],
                    current_node_id=row["current_node_id"],
                    source_record_json=row["source_record_json"],
                    messages=messages,
                )
                return StoredConversation(
                    conversation=conversation,
                    import_id=row["import_id"],
                )
        except IdentityConflictError:
            raise
        except sqlite3.Error as exc:
            raise StorageError(f"failed to retrieve conversation: {exc}") from exc

    def library_summary(self) -> LibrarySummary:
        self.initialize()
        try:
            with self.connection() as connection:
                import_count = int(connection.execute("SELECT COUNT(*) FROM imports").fetchone()[0])
                conversation_count = int(
                    connection.execute("SELECT COUNT(*) FROM conversations").fetchone()[0]
                )
                message_count = int(connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0])
                observation_count = int(
                    connection.execute(
                        "SELECT COUNT(*) FROM import_conversation_observations"
                    ).fetchone()[0]
                )
                repeated_count = int(
                    connection.execute(
                        "SELECT COUNT(*) FROM imports WHERE repeated_source_import_id IS NOT NULL"
                    ).fetchone()[0]
                )
                preserved_bytes = int(
                    connection.execute(
                        "SELECT COALESCE(SUM(source_size_bytes), 0) FROM imports"
                    ).fetchone()[0]
                )
                # Library provider inventory describes canonical conversation origins,
                # not the transport/provenance event that most recently populated them.
                providers = tuple(
                    str(row[0])
                    for row in connection.execute(
                        "SELECT DISTINCT provider FROM conversations ORDER BY provider"
                    ).fetchall()
                )
                return LibrarySummary(
                    import_count=import_count,
                    unique_conversation_count=conversation_count,
                    message_count=message_count,
                    conversation_observation_count=observation_count,
                    repeated_source_import_count=repeated_count,
                    total_preserved_source_bytes=preserved_bytes,
                    providers=providers,
                )
        except sqlite3.Error as exc:
            raise StorageError(f"failed to summarize library: {exc}") from exc

    def list_imports(self) -> tuple[ImportCatalogEntry, ...]:
        self.initialize()
        try:
            with self.connection() as connection:
                rows = connection.execute(
                    """
                    SELECT
                        i.*,
                        COUNT(o.identity_id) AS observed_conversation_count,
                        SUM(CASE WHEN o.classification IN ('new', 'legacy_primary')
                                 THEN 1 ELSE 0 END) AS new_conversation_count,
                        SUM(CASE WHEN o.classification IN ('exact_reuse', 'legacy_exact_reuse')
                                 THEN 1 ELSE 0 END) AS reused_conversation_count
                    FROM imports AS i
                    LEFT JOIN import_conversation_observations AS o
                      ON o.import_id = i.import_id
                    GROUP BY i.import_id
                    ORDER BY i.imported_at_utc ASC, i.import_id ASC
                    """
                ).fetchall()
                return tuple(
                    ImportCatalogEntry(
                        import_id=row["import_id"],
                        provider=row["provider"],
                        format_profile=row["format_profile"],
                        source_filename=row["source_filename"],
                        source_size_bytes=row["source_size_bytes"],
                        source_sha256=row["source_sha256"],
                        imported_at_utc=row["imported_at_utc"],
                        repeated_source_import_id=row["repeated_source_import_id"],
                        observed_conversation_count=int(row["observed_conversation_count"] or 0),
                        new_conversation_count=int(row["new_conversation_count"] or 0),
                        reused_conversation_count=int(row["reused_conversation_count"] or 0),
                    )
                    for row in rows
                )
        except sqlite3.Error as exc:
            raise StorageError(f"failed to list imports: {exc}") from exc

    def list_conversations(self) -> tuple[ConversationCatalogEntry, ...]:
        self.initialize()
        try:
            with self.connection() as connection:
                rows = connection.execute(
                    """
                    SELECT
                        ci.identity_id,
                        c.canonical_conversation_id,
                        c.provider,
                        c.source_conversation_id,
                        c.title,
                        COUNT(DISTINCT m.canonical_message_id) AS message_count,
                        COUNT(DISTINCT o.import_id) AS observation_count,
                        MIN(i.imported_at_utc) AS first_imported_at_utc,
                        MAX(i.imported_at_utc) AS last_imported_at_utc
                    FROM conversation_identities AS ci
                    JOIN conversations AS c
                      ON c.canonical_conversation_id = ci.canonical_conversation_id
                    LEFT JOIN messages AS m
                      ON m.canonical_conversation_id = c.canonical_conversation_id
                    JOIN import_conversation_observations AS o
                      ON o.identity_id = ci.identity_id
                    JOIN imports AS i ON i.import_id = o.import_id
                    GROUP BY ci.identity_id, c.canonical_conversation_id
                    ORDER BY c.provider ASC, c.source_conversation_id ASC
                    """
                ).fetchall()
                return tuple(
                    ConversationCatalogEntry(
                        identity_id=row["identity_id"],
                        canonical_conversation_id=row["canonical_conversation_id"],
                        provider=row["provider"],
                        source_conversation_id=row["source_conversation_id"],
                        title=row["title"],
                        message_count=int(row["message_count"]),
                        observation_count=int(row["observation_count"]),
                        first_imported_at_utc=row["first_imported_at_utc"],
                        last_imported_at_utc=row["last_imported_at_utc"],
                    )
                    for row in rows
                )
        except sqlite3.Error as exc:
            raise StorageError(f"failed to list conversations: {exc}") from exc

    def integrity_check(self) -> str:
        self.initialize()
        try:
            with self.connection() as connection:
                result = connection.execute("PRAGMA integrity_check").fetchone()
                return str(result[0]) if result else "no-result"
        except sqlite3.Error as exc:
            raise StorageError(f"integrity check failed: {exc}") from exc
