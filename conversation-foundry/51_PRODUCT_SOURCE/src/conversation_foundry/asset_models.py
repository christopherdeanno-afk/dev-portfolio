"""Typed models for Conversation Foundry's universal asset/vault boundary."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

AssetCategory = Literal[
    "text", "markdown", "document", "pdf", "epub", "spreadsheet", "source_code",
    "image", "audio", "video", "archive", "data", "unknown",
]
ExtractionState = Literal["extracted", "not_extractable", "extractor_unavailable", "deferred_size_limit", "failed"]
AvailabilityState = Literal[
    "available_local", "available_remote", "available_cached", "offline_but_known",
    "missing", "moved", "auth_required", "permission_denied", "corrupt", "unknown",
]
StoragePolicy = Literal["managed_copy", "external_reference", "cache_on_demand", "mirror", "remote_reference"]


@dataclass(frozen=True)
class AssetTypeInfo:
    media_type: str
    category: AssetCategory
    detection_basis: str


@dataclass(frozen=True)
class AssetRecord:
    asset_id: str
    sha256: str
    original_filename: str
    media_type: str
    category: str
    size_bytes: int
    extraction_state: str
    extracted_text_chars: int


@dataclass(frozen=True)
class AssetLocationRecord:
    location_id: str
    asset_id: str
    provider_id: str
    policy: str
    locator: str
    availability: str
    is_authoritative: bool


@dataclass(frozen=True)
class AssetIngestResult:
    asset: AssetRecord
    location: AssetLocationRecord
    deduplicated: bool
    vault_relative_path: str | None


@dataclass(frozen=True)
class AssetSearchResult:
    asset_id: str
    original_filename: str
    media_type: str
    category: str
    extraction_state: str
    snippet: str
    rank: float
