"""PASS 06 fail-closed intake for trusted Python project directories and ZIP archives."""

from __future__ import annotations

import json
import shutil
import stat
import tempfile
import zipfile
from hashlib import sha256
from pathlib import Path, PurePosixPath

from .errors import IntakeRejected
from .models import ProjectIntakeReceipt
from .util import safe_slug, utc_now, write_json

MAX_PROJECT_BYTES = 20 * 1024 * 1024
MAX_PROJECT_FILES = 1000
_IGNORED_NAMES = {".git", ".hg", ".svn", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox", ".nox", "venv", ".venv", "dist", "build"}


def _candidate_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in _IGNORED_NAMES for part in relative.parts):
            continue
        if path.is_symlink():
            raise IntakeRejected("Project symlinks are unsupported in PASS 06.", details={"path": str(relative)})
        if path.is_file():
            files.append(path)
    return files


def tree_digest(root: Path) -> tuple[str, int, int]:
    digest = sha256()
    total = 0
    files = _candidate_files(root)
    if not files:
        raise IntakeRejected("Project contains no regular files.")
    if len(files) > MAX_PROJECT_FILES:
        raise IntakeRejected("Project exceeds the PASS 06 file-count limit.", details={"count": len(files), "limit": MAX_PROJECT_FILES})
    for path in files:
        relative = path.relative_to(root).as_posix()
        data = path.read_bytes()
        total += len(data)
        if total > MAX_PROJECT_BYTES:
            raise IntakeRejected("Project exceeds the PASS 06 byte limit.", details={"size_bytes": total, "limit_bytes": MAX_PROJECT_BYTES})
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(len(data)).encode("ascii"))
        digest.update(b"\0")
        digest.update(data)
        digest.update(b"\0")
    return digest.hexdigest(), total, len(files)


def _copy_tree(source: Path, destination: Path, *, read_only: bool) -> None:
    if destination.exists():
        shutil.rmtree(destination)
    destination.mkdir(parents=True)
    for path in _candidate_files(source):
        relative = path.relative_to(source)
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        target.chmod(0o444 if read_only else 0o644)


def _safe_extract(archive: Path, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    total = 0
    count = 0
    with zipfile.ZipFile(archive) as handle:
        for info in handle.infolist():
            name = info.filename
            pure = PurePosixPath(name)
            if pure.is_absolute() or ".." in pure.parts or not pure.parts:
                raise IntakeRejected("ZIP contains an unsafe path.", details={"path": name})
            mode = (info.external_attr >> 16) & 0o170000
            if mode == stat.S_IFLNK:
                raise IntakeRejected("ZIP symlink entries are unsupported.", details={"path": name})
            if info.is_dir():
                continue
            count += 1
            total += info.file_size
            if count > MAX_PROJECT_FILES or total > MAX_PROJECT_BYTES:
                raise IntakeRejected("ZIP exceeds the PASS 06 extraction limits.", details={"files": count, "bytes": total})
            target = destination.joinpath(*pure.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with handle.open(info) as source_handle, target.open("wb") as target_handle:
                shutil.copyfileobj(source_handle, target_handle)
    children = [path for path in destination.iterdir() if path.name not in _IGNORED_NAMES]
    if len(children) == 1 and children[0].is_dir():
        return children[0]
    return destination


class ProjectIntakeManager:
    """Preserve a deterministic project tree without executing or importing it."""

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root.resolve()
        self.receipts = self.project_root / "01_INTAKE" / "project_intake_receipts"
        self.originals = self.project_root / "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS" / "project_immutable_originals"
        self.safe_copies = self.project_root / "02_QUARANTINE_AND_IMMUTABLE_ORIGINALS" / "project_safe_copies"

    def accept(self, supplied: Path) -> ProjectIntakeReceipt:
        for directory in (self.receipts, self.originals, self.safe_copies):
            directory.mkdir(parents=True, exist_ok=True)
        source = supplied.expanduser().resolve(strict=True)
        if source.is_symlink():
            raise IntakeRejected("Symlink project inputs are unsupported.")
        input_kind = "directory"
        extraction_temp: tempfile.TemporaryDirectory[str] | None = None
        try:
            if source.is_dir():
                project = source
            elif source.is_file() and source.suffix.lower() == ".zip":
                input_kind = "zip"
                extraction_temp = tempfile.TemporaryDirectory(prefix="ais-project-intake-")
                project = _safe_extract(source, Path(extraction_temp.name))
            else:
                raise IntakeRejected("PASS 06 accepts a project directory or ZIP archive.")
            digest, total, count = tree_digest(project)
            python_files = [path for path in _candidate_files(project) if path.suffix == ".py"]
            if not python_files:
                raise IntakeRejected("Project contains no Python source files.")
            project_name = project.name if input_kind == "directory" else source.stem
            job_id = f"{safe_slug(project_name)}-{digest[:12]}"
            immutable_root = self.originals / job_id
            safe_root = self.safe_copies / job_id
            immutable_payload = immutable_root / "original_payload"
            safe_payload = safe_root / "project"
            if immutable_root.exists():
                manifest_path = immutable_root / "original_manifest.json"
                if not manifest_path.is_file():
                    raise IntakeRejected("Existing immutable project record is incomplete.", details={"job_id": job_id})
                prior = json.loads(manifest_path.read_text(encoding="utf-8"))
                if prior.get("source_tree_sha256") != digest:
                    raise IntakeRejected("Immutable project identifier collision detected.")
            else:
                _copy_tree(project, immutable_payload, read_only=True)
                write_json(immutable_root / "original_manifest.json", {
                    "schema_version": 1,
                    "job_id": job_id,
                    "source_name": project_name,
                    "source_tree_sha256": digest,
                    "source_size_bytes": total,
                    "source_file_count": count,
                    "input_kind": input_kind,
                    "preserved_at_utc": utc_now(),
                    "mutation_policy": "immutable_original_tree_never_modified",
                })
            _copy_tree(project, safe_payload, read_only=False)
            receipt = ProjectIntakeReceipt(
                job_id=job_id,
                accepted_at_utc=utc_now(),
                source_name=project_name,
                source_path=str(source),
                source_tree_sha256=digest,
                source_size_bytes=total,
                source_file_count=count,
                input_kind=input_kind,
                immutable_copy=str(immutable_payload),
                safe_copy=str(safe_payload),
            )
            write_json(self.receipts / f"{job_id}.json", receipt.to_dict())
            return receipt
        finally:
            if extraction_temp is not None:
                extraction_temp.cleanup()
