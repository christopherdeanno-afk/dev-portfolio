"""Preserve a verified read-only source copy before parsing it."""

from __future__ import annotations

import json
import os
import shutil
import stat
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .errors import SourceCustodyError
from .hashing import sha256_file
from .models import SourceReceipt


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _atomic_json_write(path: Path, payload: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


class SourceCustody:
    """Create a hash-verified preservation copy under a local library root."""

    def preserve(
        self,
        source_path: Path,
        library_root: Path,
        *,
        provider_hint: str,
        format_profile_hint: str,
    ) -> SourceReceipt:
        source_path = Path(source_path)
        library_root = Path(library_root)

        if source_path.is_symlink():
            raise SourceCustodyError("symlink sources are not accepted in this slice")
        if not source_path.is_file():
            raise SourceCustodyError(f"source is not a regular file: {source_path}")

        source_hash_before = sha256_file(source_path)
        source_size = source_path.stat().st_size
        import_id = f"imp_{uuid.uuid4().hex}"
        imported_at = _utc_now()

        import_root = library_root / "source_exports" / import_id
        payload_root = import_root / "original_payload"
        payload_root.mkdir(parents=True, exist_ok=False)
        try:
            os.chmod(import_root, stat.S_IRWXU)
            os.chmod(payload_root, stat.S_IRWXU)
        except OSError:
            # Permission hardening is best-effort here; integrity is still hash checked.
            pass

        preserved_path = payload_root / source_path.name
        shutil.copyfile(source_path, preserved_path)

        source_hash_after = sha256_file(source_path)
        preserved_hash = sha256_file(preserved_path)
        preserved_size = preserved_path.stat().st_size

        if source_hash_before != source_hash_after:
            raise SourceCustodyError("source changed while it was being preserved")
        if source_hash_before != preserved_hash or source_size != preserved_size:
            raise SourceCustodyError("preserved source copy failed hash/size verification")

        try:
            os.chmod(
                preserved_path,
                stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH,
            )
        except OSError:
            pass

        relative_payload = preserved_path.relative_to(library_root).as_posix()
        manifest_path = import_root / "source_manifest.json"
        relative_manifest = manifest_path.relative_to(library_root).as_posix()
        manifest = {
            "ingest_route_format_profile_hint": format_profile_hint,
            "import_id": import_id,
            "imported_at_utc": imported_at,
            "preserved_relative_path": relative_payload,
            "ingest_route_provider_hint": provider_hint,
            "source_filename": source_path.name,
            "source_sha256": source_hash_before,
            "source_size_bytes": source_size,
        }
        _atomic_json_write(manifest_path, manifest)

        return SourceReceipt(
            import_id=import_id,
            ingest_route_provider_hint=provider_hint,
            ingest_route_format_profile_hint=format_profile_hint,
            source_filename=source_path.name,
            source_size_bytes=source_size,
            source_sha256=source_hash_before,
            preserved_relative_path=relative_payload,
            manifest_relative_path=relative_manifest,
            imported_at_utc=imported_at,
        )
