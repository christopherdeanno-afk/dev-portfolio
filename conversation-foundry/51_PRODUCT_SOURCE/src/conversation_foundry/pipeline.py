"""Bounded end-to-end import pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .custody import SourceCustody
from .models import SourceReceipt
from .normalization import iter_normalize_chatgpt
from .providers import chatgpt
from .storage import LibraryStorage
from .vault import FoundryVault
from .vault_projection import VaultProjector


@dataclass(frozen=True, slots=True)
class ImportResult:
    receipt: SourceReceipt
    canonical_conversation_ids: tuple[str, ...]
    conversation_count: int
    message_count: int
    new_conversation_count: int
    reused_conversation_count: int
    repeated_source_import_id: str | None
    database_path: Path
    verified_provider: str
    verified_format_profile: str


class ImportPipeline:
    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.custody = SourceCustody()
        self.storage = LibraryStorage(self.library_root)
        FoundryVault(self.library_root).ensure()

    def _import_chatgpt(self, source_path: Path, *, format_profile: str) -> ImportResult:
        receipt = self.custody.preserve(
            Path(source_path),
            self.library_root,
            provider_hint=chatgpt.PROVIDER,
            format_profile_hint=format_profile,
        )
        preserved = self.library_root / receipt.preserved_relative_path
        parsed = chatgpt.iter_parse(preserved)
        canonical = iter_normalize_chatgpt(parsed, import_id=receipt.import_id)
        summary = self.storage.store_import(
            receipt,
            canonical,
            verified_provider=chatgpt.PROVIDER,
            verified_format_profile=format_profile,
        )
        VaultProjector(self.library_root).project(summary.canonical_conversation_ids)
        return ImportResult(
            receipt=receipt,
            canonical_conversation_ids=summary.canonical_conversation_ids,
            conversation_count=summary.conversation_count,
            message_count=summary.message_count,
            new_conversation_count=summary.new_conversation_count,
            reused_conversation_count=summary.reused_conversation_count,
            repeated_source_import_id=summary.repeated_source_import_id,
            database_path=self.storage.database_path,
            verified_provider=chatgpt.PROVIDER,
            verified_format_profile=format_profile,
        )


    def import_chatgpt_synthetic_v1(self, source_path: Path) -> ImportResult:
        """Compatibility route for the original controlled synthetic profile."""
        return self._import_chatgpt(
            source_path, format_profile=chatgpt.SYNTHETIC_FORMAT_PROFILE
        )

    def import_chatgpt_export(self, source_path: Path) -> ImportResult:
        """Import the explicitly observed real-export structural profile."""
        return self._import_chatgpt(
            source_path, format_profile=chatgpt.OBSERVED_EXPORT_FORMAT_PROFILE
        )
