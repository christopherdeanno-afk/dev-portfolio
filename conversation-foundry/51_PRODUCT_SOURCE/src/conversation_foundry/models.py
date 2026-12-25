"""Canonical records for bounded Conversation Foundry capabilities."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SourceReceipt:
    import_id: str
    ingest_route_provider_hint: str
    ingest_route_format_profile_hint: str
    source_filename: str
    source_size_bytes: int
    source_sha256: str
    preserved_relative_path: str
    manifest_relative_path: str
    imported_at_utc: str


@dataclass(frozen=True, slots=True)
class CanonicalMessage:
    canonical_message_id: str
    source_message_id: str
    source_node_id: str
    parent_source_node_id: str | None
    sequence_index: int
    role: str
    created_at_utc: str | None
    content_text: str
    source_record_json: str


@dataclass(frozen=True, slots=True)
class CanonicalConversation:
    canonical_conversation_id: str
    provider: str
    source_conversation_id: str
    title: str
    created_at_utc: str | None
    updated_at_utc: str | None
    current_node_id: str | None
    source_record_json: str
    messages: tuple[CanonicalMessage, ...]


@dataclass(frozen=True, slots=True)
class StoredConversation:
    conversation: CanonicalConversation
    import_id: str


@dataclass(frozen=True, slots=True)
class StorageWriteSummary:
    canonical_conversation_ids: tuple[str, ...]
    conversation_count: int
    message_count: int
    new_conversation_count: int
    reused_conversation_count: int
    repeated_source_import_id: str | None


@dataclass(frozen=True, slots=True)
class ImportCatalogEntry:
    import_id: str
    provider: str
    format_profile: str
    source_filename: str
    source_size_bytes: int
    source_sha256: str
    imported_at_utc: str
    repeated_source_import_id: str | None
    observed_conversation_count: int
    new_conversation_count: int
    reused_conversation_count: int


@dataclass(frozen=True, slots=True)
class ConversationCatalogEntry:
    identity_id: str
    canonical_conversation_id: str
    provider: str
    source_conversation_id: str
    title: str
    message_count: int
    observation_count: int
    first_imported_at_utc: str
    last_imported_at_utc: str


@dataclass(frozen=True, slots=True)
class LibrarySummary:
    import_count: int
    unique_conversation_count: int
    message_count: int
    conversation_observation_count: int
    repeated_source_import_count: int
    total_preserved_source_bytes: int
    providers: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SearchIndexStatus:
    index_version: str | None
    maintenance_triggers_present: bool
    canonical_conversation_count: int
    indexed_conversation_count: int
    canonical_message_count: int
    indexed_message_count: int
    is_current: bool


@dataclass(frozen=True, slots=True)
class MessageSearchResult:
    canonical_message_id: str
    canonical_conversation_id: str
    provider: str
    source_conversation_id: str
    conversation_title: str
    role: str
    sequence_index: int
    content_text: str
    snippet: str
    rank: float


@dataclass(frozen=True, slots=True)
class ConversationSearchResult:
    canonical_conversation_id: str
    provider: str
    source_conversation_id: str
    title: str
    snippet: str
    rank: float


@dataclass(frozen=True, slots=True)
class TagRecord:
    tag_id: str
    name: str
    conversation_count: int
    created_at_utc: str


@dataclass(frozen=True, slots=True)
class FolderRecord:
    folder_id: str
    parent_folder_id: str | None
    name: str
    child_count: int
    conversation_count: int
    created_at_utc: str


@dataclass(frozen=True, slots=True)
class FavoriteConversationRecord:
    canonical_conversation_id: str
    provider: str
    source_conversation_id: str
    title: str
    favorited_at_utc: str

@dataclass(frozen=True, slots=True)
class CanonicalExportSummary:
    archive_path: str
    archive_sha256: str
    canonical_payload_sha256: str
    conversation_count: int
    message_count: int
    tag_count: int
    folder_count: int
    favorite_count: int


@dataclass(frozen=True, slots=True)
class CanonicalImportSummary:
    archive_path: str
    archive_sha256: str
    canonical_payload_sha256: str
    target_library_path: str
    import_id: str
    conversation_count: int
    message_count: int
    tag_count: int
    folder_count: int
    favorite_count: int
    search_index_current: bool


@dataclass(frozen=True, slots=True)
class BackupSummary:
    archive_path: str
    archive_sha256: str
    file_count: int
    conversation_count: int
    message_count: int
    import_count: int
    source_file_count: int


@dataclass(frozen=True, slots=True)
class RestoreSummary:
    archive_path: str
    target_library_path: str
    archive_sha256: str
    conversation_count: int
    message_count: int
    import_count: int
    source_file_count: int
    search_index_current: bool

