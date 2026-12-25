"""Universal local asset registry, preservation, extraction, linking, and search."""

from __future__ import annotations

from contextlib import closing
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import uuid

from .asset_models import AssetIngestResult, AssetLocationRecord, AssetRecord, AssetSearchResult
from .errors import ConversationFoundryError
from .extractors import extract_text
from .file_types import detect_file_type
from .hashing import sha256_file
from .storage import LibraryStorage
from .vault import FoundryVault


class AssetError(ConversationFoundryError):
    """Universal asset operation failed."""


_ASSET_SCHEMA = """
CREATE TABLE IF NOT EXISTS assets (
  asset_id TEXT PRIMARY KEY,
  sha256 TEXT NOT NULL UNIQUE,
  original_filename TEXT NOT NULL,
  media_type TEXT NOT NULL,
  category TEXT NOT NULL,
  size_bytes INTEGER NOT NULL CHECK(size_bytes >= 0),
  extraction_state TEXT NOT NULL,
  extractor TEXT NOT NULL,
  extraction_detail TEXT,
  extracted_text TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS asset_locations (
  location_id TEXT PRIMARY KEY,
  asset_id TEXT NOT NULL REFERENCES assets(asset_id) ON DELETE CASCADE,
  provider_id TEXT NOT NULL,
  policy TEXT NOT NULL,
  locator TEXT NOT NULL,
  availability TEXT NOT NULL,
  is_authoritative INTEGER NOT NULL CHECK(is_authoritative IN (0,1)),
  UNIQUE(asset_id, provider_id, locator)
);
CREATE TABLE IF NOT EXISTS asset_conversation_links (
  asset_id TEXT NOT NULL REFERENCES assets(asset_id) ON DELETE CASCADE,
  canonical_conversation_id TEXT NOT NULL REFERENCES conversations(canonical_conversation_id) ON DELETE CASCADE,
  PRIMARY KEY(asset_id, canonical_conversation_id)
);
CREATE TABLE IF NOT EXISTS asset_message_links (
  asset_id TEXT NOT NULL REFERENCES assets(asset_id) ON DELETE CASCADE,
  canonical_message_id TEXT NOT NULL REFERENCES messages(canonical_message_id) ON DELETE CASCADE,
  PRIMARY KEY(asset_id, canonical_message_id)
);
CREATE VIRTUAL TABLE IF NOT EXISTS asset_search_fts USING fts5(
  asset_id UNINDEXED, filename, extracted_text, tokenize='unicode61'
);
"""


def _asset_id(sha256: str) -> str:
    return "asset_" + sha256


def _safe_filename(name: str) -> str:
    name = name.replace("/", "_").replace("\\", "_").strip()
    name = re.sub(r"[\x00-\x1f\x7f]", "_", name)
    return name[:240] or "unnamed"


class AssetManager:
    def __init__(self, library_root: Path):
        self.library_root = Path(library_root)
        self.storage = LibraryStorage(self.library_root)
        self.vault = FoundryVault(self.library_root)

    def _prepare(self, connection: sqlite3.Connection) -> None:
        self.storage._ensure_schema(connection)
        connection.executescript(_ASSET_SCHEMA)

    def initialize_vault(self) -> Path:
        root = self.vault.ensure()
        with self.storage.connection() as connection:
            with connection:
                self._prepare(connection)
        return root

    def _managed_destination(self, source: Path, category: str, sha256: str) -> Path:
        directory = self.vault.category_directory(category)
        safe = _safe_filename(source.name)
        candidate = directory / safe
        if candidate.exists() and sha256_file(candidate) != sha256:
            candidate = directory / f"{Path(safe).stem}__{sha256[:12]}{Path(safe).suffix}"
        return candidate

    def ingest_file(
        self,
        source: Path,
        *,
        managed_copy: bool = True,
        conversation_id: str | None = None,
        message_id: str | None = None,
    ) -> AssetIngestResult:
        source = Path(source)
        if source.is_symlink() or not source.is_file():
            raise AssetError("asset source must be a regular non-symlink file")
        size = source.stat().st_size
        digest = sha256_file(source)
        asset_id = _asset_id(digest)
        info = detect_file_type(source)
        extraction = extract_text(source, info)
        self.vault.ensure()

        # Validate optional relational links before copying bytes into managed storage.
        if conversation_id is not None or message_id is not None:
            with self.storage.connection() as connection:
                self.storage._ensure_schema(connection)
                if conversation_id is not None and connection.execute(
                    "SELECT 1 FROM conversations WHERE canonical_conversation_id=?", (conversation_id,)
                ).fetchone() is None:
                    raise AssetError(f"unknown conversation link target: {conversation_id}")
                if message_id is not None and connection.execute(
                    "SELECT 1 FROM messages WHERE canonical_message_id=?", (message_id,)
                ).fetchone() is None:
                    raise AssetError(f"unknown message link target: {message_id}")

        destination: Path | None = None
        created_destination = False
        if managed_copy:
            destination = self._managed_destination(source, info.category, digest)
            if not destination.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                temporary = destination.with_name(destination.name + f".tmp-{uuid.uuid4().hex}")
                shutil.copy2(source, temporary)
                if sha256_file(temporary) != digest:
                    temporary.unlink(missing_ok=True)
                    raise AssetError("managed copy hash verification failed")
                temporary.replace(destination)
                created_destination = True
            elif sha256_file(destination) != digest:
                raise AssetError("existing managed destination hash conflict")

        try:
            with self.storage.connection() as connection:
                with connection:
                    self._prepare(connection)
                    existing = connection.execute("SELECT * FROM assets WHERE sha256 = ?", (digest,)).fetchone()
                    deduplicated = existing is not None
                    if existing is None:
                        connection.execute(
                            "INSERT INTO assets(asset_id,sha256,original_filename,media_type,category,size_bytes,extraction_state,extractor,extraction_detail,extracted_text) VALUES(?,?,?,?,?,?,?,?,?,?)",
                            (asset_id, digest, source.name, info.media_type, info.category, size, extraction.state, extraction.extractor, extraction.detail, extraction.text),
                        )
                        connection.execute(
                            "INSERT INTO asset_search_fts(asset_id,filename,extracted_text) VALUES(?,?,?)",
                            (asset_id, source.name, extraction.text),
                        )
                    if destination is not None:
                        locator = destination.relative_to(self.library_root).as_posix()
                        provider_id, policy, authoritative = "local_managed", "managed_copy", 1
                    else:
                        locator = str(source.resolve())
                        provider_id, policy, authoritative = "local_external", "external_reference", 1
                    location_id = "loc_" + hashlib.sha256(f"{asset_id}\0{provider_id}\0{locator}".encode()).hexdigest()
                    connection.execute(
                        "INSERT OR IGNORE INTO asset_locations(location_id,asset_id,provider_id,policy,locator,availability,is_authoritative) VALUES(?,?,?,?,?,?,?)",
                        (location_id, asset_id, provider_id, policy, locator, "available_local", authoritative),
                    )
                    if conversation_id is not None:
                        connection.execute(
                            "INSERT OR IGNORE INTO asset_conversation_links(asset_id,canonical_conversation_id) VALUES(?,?)",
                            (asset_id, conversation_id),
                        )
                    if message_id is not None:
                        connection.execute(
                            "INSERT OR IGNORE INTO asset_message_links(asset_id,canonical_message_id) VALUES(?,?)",
                            (asset_id, message_id),
                        )
        except sqlite3.Error as exc:
            if created_destination and destination is not None:
                destination.unlink(missing_ok=True)
            raise AssetError(f"asset registry write failed: {exc}") from exc
        location = next(item for item in self.list_locations(asset_id) if item.location_id == location_id)
        return AssetIngestResult(
            asset=self.get_asset(asset_id),
            location=location,
            deduplicated=deduplicated,
            vault_relative_path=(destination.relative_to(self.vault.root).as_posix() if destination else None),
        )

    def get_asset(self, asset_id: str) -> AssetRecord:
        with self.storage.connection() as connection:
            self._prepare(connection)
            row = connection.execute("SELECT * FROM assets WHERE asset_id = ?", (asset_id,)).fetchone()
            if row is None:
                raise AssetError(f"unknown asset: {asset_id}")
            return AssetRecord(
                asset_id=row["asset_id"], sha256=row["sha256"], original_filename=row["original_filename"],
                media_type=row["media_type"], category=row["category"], size_bytes=row["size_bytes"],
                extraction_state=row["extraction_state"], extracted_text_chars=len(row["extracted_text"]),
            )

    def list_assets(self) -> tuple[AssetRecord, ...]:
        with self.storage.connection() as connection:
            self._prepare(connection)
            rows = connection.execute("SELECT asset_id FROM assets ORDER BY original_filename COLLATE NOCASE, asset_id").fetchall()
        return tuple(self.get_asset(row["asset_id"]) for row in rows)

    def list_locations(self, asset_id: str) -> tuple[AssetLocationRecord, ...]:
        with self.storage.connection() as connection:
            self._prepare(connection)
            rows = connection.execute("SELECT * FROM asset_locations WHERE asset_id = ? ORDER BY location_id", (asset_id,)).fetchall()
            return tuple(AssetLocationRecord(
                location_id=row["location_id"], asset_id=row["asset_id"], provider_id=row["provider_id"],
                policy=row["policy"], locator=row["locator"], availability=row["availability"],
                is_authoritative=bool(row["is_authoritative"]),
            ) for row in rows)

    def search(self, query: str, *, limit: int = 50) -> tuple[AssetSearchResult, ...]:
        tokens = re.findall(r"[\w]+", query, flags=re.UNICODE)
        if not tokens:
            raise AssetError("asset search query must contain searchable characters")
        match = " AND ".join('"' + token.replace('"', '""') + '"' for token in tokens)
        with self.storage.connection() as connection:
            self._prepare(connection)
            rows = connection.execute(
                "SELECT f.asset_id, a.original_filename, a.media_type, a.category, a.extraction_state, snippet(asset_search_fts,2,'[',']',' … ',18) AS snippet, bm25(asset_search_fts) AS rank FROM asset_search_fts AS f JOIN assets AS a ON a.asset_id=f.asset_id WHERE asset_search_fts MATCH ? ORDER BY rank, a.original_filename LIMIT ?",
                (match, max(1, min(int(limit), 500))),
            ).fetchall()
        return tuple(AssetSearchResult(
            asset_id=row["asset_id"], original_filename=row["original_filename"], media_type=row["media_type"],
            category=row["category"], extraction_state=row["extraction_state"], snippet=row["snippet"], rank=float(row["rank"]),
        ) for row in rows)

    def verify_managed_locations(self) -> int:
        """Verify every managed-copy location remains inside the library and hash-matches."""
        with self.storage.connection() as connection:
            self._prepare(connection)
            rows = connection.execute(
                "SELECT l.locator, a.sha256 FROM asset_locations AS l JOIN assets AS a ON a.asset_id=l.asset_id WHERE l.provider_id='local_managed'"
            ).fetchall()
        root = self.library_root.resolve()
        count = 0
        for row in rows:
            path = self.library_root / str(row["locator"])
            if path.is_symlink():
                raise AssetError(f"managed asset path became a symlink: {path}")
            try:
                resolved = path.resolve(strict=True)
            except OSError as exc:
                raise AssetError(f"managed asset is unavailable: {path}: {exc}") from exc
            if resolved != root and root not in resolved.parents:
                raise AssetError(f"managed asset escapes library root: {path}")
            if resolved.is_symlink() or not resolved.is_file():
                raise AssetError(f"managed asset is not a regular file: {path}")
            if sha256_file(resolved) != str(row["sha256"]):
                raise AssetError(f"managed asset hash mismatch: {path}")
            count += 1
        return count

    def write_human_manifest(self) -> Path:
        self.vault.ensure()
        manifest = self.vault.root / "System" / "Manifests" / "assets.jsonl"
        lines = []
        for asset in self.list_assets():
            locations = [asdict(item) for item in self.list_locations(asset.asset_id)]
            lines.append(json.dumps({"asset": asdict(asset), "locations": locations}, sort_keys=True))
        manifest.write_text(("\n".join(lines) + "\n") if lines else "", encoding="utf-8")
        return manifest
