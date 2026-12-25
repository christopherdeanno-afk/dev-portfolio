"""Typed failures for bounded Conversation Foundry runtime behavior."""


class ConversationFoundryError(Exception):
    """Base error for product runtime failures."""


class SourceCustodyError(ConversationFoundryError):
    """The source could not be preserved and verified safely."""


class UnsupportedSourceError(ConversationFoundryError):
    """The supplied source is outside the currently accepted format boundary."""


class MalformedSourceError(ConversationFoundryError):
    """The source declares an accepted shape but is structurally malformed."""


class StorageError(ConversationFoundryError):
    """Local persistence or retrieval failed."""


class SearchError(ConversationFoundryError):
    """Base error for local search/index behavior."""


class SearchIndexError(SearchError):
    """The local full-text index is unavailable or cannot be maintained."""


class SearchIndexStaleError(SearchIndexError):
    """The search index does not match the current canonical library rows."""


class SearchQueryError(SearchError):
    """A bounded search query is empty or outside the accepted query contract."""


class IdentityError(ConversationFoundryError):
    """Base error for conversation identity/deduplication behavior."""


class IdentityConflictError(IdentityError):
    """A stable provider/source identity was observed with changed content."""


class OrganizationError(ConversationFoundryError):
    """Base error for local library organization behavior."""


class OrganizationValidationError(OrganizationError):
    """A requested organization value is outside the bounded contract."""


class OrganizationNotFoundError(OrganizationError):
    """A requested conversation, tag, or folder does not exist."""


class OrganizationConflictError(OrganizationError):
    """An organization mutation would violate uniqueness or hierarchy rules."""


class ExportError(ConversationFoundryError):
    """Canonical ownership export could not be created."""


class ExportValidationError(ExportError):
    """A canonical export failed its bounded integrity/format contract."""


class CanonicalImportError(ConversationFoundryError):
    """A canonical ownership archive could not reconstruct a fresh library safely."""


class BackupError(ConversationFoundryError):
    """A local recovery backup could not be created."""


class BackupValidationError(BackupError):
    """A recovery backup failed integrity or archive-boundary validation."""


class RestoreError(ConversationFoundryError):
    """A recovery backup could not be restored safely into a fresh library."""

