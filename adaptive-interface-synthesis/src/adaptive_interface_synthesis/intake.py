"""Fail-closed intake and immutable-original preservation."""

from __future__ import annotations

import ast
import json
import os
import shutil
from pathlib import Path

from .errors import IntakeRejected
from .models import IntakeReceipt
from .util import chmod_read_only, safe_slug, sha256_file, utc_now, write_json


MAX_SOURCE_BYTES = 2 * 1024 * 1024


class IntakeManager:
    """Accept one trusted Python source file and preserve immutable evidence."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()
        self.intake_root = self.project_root / "01_INTAKE"
        self.originals_root = self.project_root / "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS" / "immutable_originals"
        self.safe_copies_root = self.project_root / "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS" / "safe_copies"

    def accept(self, source: Path) -> IntakeReceipt:
        for directory in (
            self.intake_root / "intake_receipts",
            self.intake_root / "intake_manifests",
            self.intake_root / "intake_hashes",
            self.project_root / "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS" / "chain_of_custody",
            self.originals_root,
            self.safe_copies_root,
        ):
            directory.mkdir(parents=True, exist_ok=True)
        supplied = source.expanduser()
        if supplied.is_symlink():
            raise IntakeRejected("Symlink inputs are not supported in the first bounded slice.")
        try:
            resolved = supplied.resolve(strict=True)
        except FileNotFoundError as exc:
            raise IntakeRejected(f"Input does not exist: {supplied}") from exc
        if not resolved.is_file():
            raise IntakeRejected("The first bounded slice accepts exactly one regular Python file.")
        if resolved.suffix.lower() != ".py":
            raise IntakeRejected("Only a single .py source file is supported.")
        size = resolved.stat().st_size
        if size <= 0:
            raise IntakeRejected("Empty source files are rejected.")
        if size > MAX_SOURCE_BYTES:
            raise IntakeRejected(
                f"Source file exceeds the {MAX_SOURCE_BYTES}-byte bounded limit.",
                details={"size_bytes": size, "limit_bytes": MAX_SOURCE_BYTES},
            )
        try:
            source_text = resolved.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise IntakeRejected("Source must be valid UTF-8.") from exc
        try:
            ast.parse(source_text, filename=resolved.name)
        except SyntaxError as exc:
            raise IntakeRejected(
                f"Python syntax is invalid at line {exc.lineno}: {exc.msg}",
                details={"line": exc.lineno, "offset": exc.offset, "message": exc.msg},
            ) from exc

        digest = sha256_file(resolved)
        job_id = f"{safe_slug(resolved.stem)}-{digest[:12]}"
        immutable_dir = self.originals_root / job_id
        payload_dir = immutable_dir / "original_payload"
        safe_dir = self.safe_copies_root / job_id
        immutable_copy = payload_dir / resolved.name
        safe_copy = safe_dir / resolved.name

        if immutable_dir.exists():
            prior_manifest = immutable_dir / "original_manifest.json"
            if not prior_manifest.is_file():
                raise IntakeRejected(f"Existing immutable record is incomplete: {immutable_dir}")
            try:
                prior = json.loads(prior_manifest.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise IntakeRejected(f"Existing immutable record is unreadable: {immutable_dir}") from exc
            if prior.get("source_sha256") != digest:
                raise IntakeRejected("Immutable-original job identifier collision detected.")
        else:
            payload_dir.mkdir(parents=True, exist_ok=False)
            shutil.copy2(resolved, immutable_copy)
            chmod_read_only(immutable_copy)
            write_json(
                immutable_dir / "original_manifest.json",
                {
                    "schema_version": 1,
                    "job_id": job_id,
                    "source_name": resolved.name,
                    "source_sha256": digest,
                    "source_size_bytes": size,
                    "preserved_at_utc": utc_now(),
                    "mutation_policy": "immutable_original_never_modified",
                },
            )
            (immutable_dir / "original_hashes.sha256").write_text(f"{digest}  original_payload/{resolved.name}\n", encoding="utf-8")
            write_json(
                immutable_dir / "original_metadata.json",
                {
                    "schema_version": 1,
                    "original_absolute_path_retained_in_internal_evidence_only": str(resolved),
                    "mode": oct(resolved.stat().st_mode & 0o777),
                    "uid": getattr(resolved.stat(), "st_uid", None),
                    "gid": getattr(resolved.stat(), "st_gid", None),
                },
            )
            write_json(
                immutable_dir / "original_permissions.json",
                {
                    "schema_version": 1,
                    "source_mode": oct(resolved.stat().st_mode & 0o777),
                    "immutable_copy_mode": oct(immutable_copy.stat().st_mode & 0o777),
                    "write_bits_removed": True,
                },
            )
            (immutable_dir / "original_tree.txt").write_text(f"{resolved.name}\n", encoding="utf-8")

        safe_dir.mkdir(parents=True, exist_ok=True)
        if safe_copy.exists():
            if sha256_file(safe_copy) != digest:
                raise IntakeRejected(f"Safe-copy hash mismatch for existing job: {job_id}")
        else:
            shutil.copy2(resolved, safe_copy)
            safe_copy.chmod(safe_copy.stat().st_mode | 0o200)

        receipt = IntakeReceipt(
            job_id=job_id,
            accepted_at_utc=utc_now(),
            source_name=resolved.name,
            source_path=str(resolved),
            source_sha256=digest,
            source_size_bytes=size,
            immutable_copy=str(immutable_copy),
            safe_copy=str(safe_copy),
        )
        write_json(self.intake_root / "intake_receipts" / f"{job_id}.json", receipt.to_dict())
        write_json(
            self.intake_root / "intake_manifests" / f"{job_id}.json",
            {
                "schema_version": 1,
                "job_id": job_id,
                "accepted_source": resolved.name,
                "sha256": digest,
                "size_bytes": size,
                "boundary": receipt.boundary,
                "execution_authorization": "not_implied_by_intake",
            },
        )
        (self.intake_root / "intake_hashes" / f"{job_id}.sha256").write_text(f"{digest}  {resolved.name}\n", encoding="utf-8")
        with (self.project_root / "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS" / "chain_of_custody" / "receipt_log.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(receipt.to_dict(), sort_keys=True) + "\n")
        return receipt
