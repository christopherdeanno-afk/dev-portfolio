from __future__ import annotations

import io
import json
import os
import uuid
from pathlib import Path

from app.core import LOGS, ROOT, append_memory, now
from app.schemas.enums import ToolResultStatus
from app.schemas.results import ToolResult

MANIFEST = ROOT / "indexes" / "openai_vector_store_manifest.json"
SYNCABLE_SUFFIXES = {".md", ".txt", ".py", ".json", ".yaml", ".yml", ".toml", ".html", ".css", ".js", ".ts", ".kt", ".java", ".sh"}


def _load_openai_env_from_local_auth() -> None:
    path = ROOT / "config" / "local_auth.env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key.startswith("OPENAI_") and key not in os.environ:
            os.environ[key] = value


def _env_flag(name: str, default: str = "0") -> bool:
    raw = os.environ.get(name, default).strip().lower()
    return raw not in {"0", "false", "no", "off"}


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        return max(1, int(raw))
    except Exception:
        return default


def _configured() -> bool:
    _load_openai_env_from_local_auth()
    return bool(os.environ.get("OPENAI_API_KEY"))


def _load_manifest() -> dict:
    if MANIFEST.exists():
        try:
            return json.loads(MANIFEST.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _write_manifest(data: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    data["last_updated"] = now()
    MANIFEST.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _candidate_paths() -> list[Path]:
    tokens = [x.strip() for x in os.environ.get("OPS_VECTOR_SYNC_PATHS", "memory,playbooks,docs,app,scripts,config,@root_markdown").split(",") if x.strip()]
    scan_limit = _env_int("OPS_VECTOR_SYNC_SCAN_LIMIT", 50000)
    out: list[Path] = []

    for token in tokens:
        if len(out) >= scan_limit:
            break
        if token == "@root_markdown":
            for p in sorted(ROOT.glob("*.md")):
                out.append(p)
                if len(out) >= scan_limit:
                    break
            continue

        target = (ROOT / token).resolve()
        if not str(target).startswith(str(ROOT)) or not target.exists():
            continue
        if target.is_file():
            out.append(target)
            continue
        if target.is_dir():
            for p in target.rglob("*"):
                out.append(p)
                if len(out) >= scan_limit:
                    break

    return out


def _safe_files(paths: list[Path], max_files: int = 1200) -> list[Path]:
    selected: list[Path] = []
    seen: set[str] = set()
    blocked_parts = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "node_modules", "dist", "build", "logs", "backups", "sqlite", "indexes"}

    for p in paths:
        if len(selected) >= max_files:
            break
        try:
            if not p.exists() or not p.is_file():
                continue
            parts = set(p.parts)
            if blocked_parts.intersection(parts):
                continue
            if p.suffix.lower() not in SYNCABLE_SUFFIXES:
                continue
            size = p.stat().st_size
            if size == 0 or size > 2_000_000:
                continue
            low = str(p).lower()
            if "human_secrets_dropbox" in low:
                continue
            if low.endswith(".env") or "/.env." in low or "local_auth.env" in low:
                continue
            if low.endswith((".pem", ".key", ".token")):
                continue
            key = str(p.resolve())
            if key in seen:
                continue
            seen.add(key)
            selected.append(p)
        except Exception:
            continue
    return selected


def sync_memory_to_openai_vector_store(store_name: str = "OPS_MANAGER_AGENT_MEMORY", force_recreate: bool = False) -> ToolResult:
    """Upload safe source/docs/state files to an OpenAI vector store."""
    if not _configured():
        return ToolResult(
            status=ToolResultStatus.NOT_CONFIGURED,
            operation="sync_memory_to_openai_vector_store",
            component="vector_store",
            message="OPENAI_API_KEY is not configured. OpenAI vector store sync was not attempted.",
            not_attempted=["OpenAI vector store create/upload"],
            next_safe_step="Configure OPENAI_API_KEY, then run self-check and retry vector sync.",
        )

    try:
        from openai import OpenAI

        _load_openai_env_from_local_auth()
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        manifest = _load_manifest()
        vs_api = getattr(client, "vector_stores", None) or client.beta.vector_stores

        force = force_recreate or _env_flag("OPS_VECTOR_STORE_RECREATE_ON_SYNC", "0")
        vector_store_id = manifest.get("vector_store_id")

        if force and vector_store_id:
            try:
                vs_api.delete(vector_store_id)
            except Exception:
                pass
            vector_store_id = ""

        if not vector_store_id:
            vs = vs_api.create(name=store_name)
            vector_store_id = vs.id

        candidates = _candidate_paths()
        files = _safe_files(candidates, max_files=_env_int("OPS_VECTOR_SYNC_MAX_FILES", 400))
        if not files:
            return ToolResult(
                status=ToolResultStatus.WARNING,
                operation="sync_memory_to_openai_vector_store",
                component="vector_store",
                message="No safe files found to upload.",
                next_safe_step="Check OPS_VECTOR_SYNC_PATHS and file types.",
            )

        upload_files = []
        uploaded_manifest = []
        for p in files:
            content = p.read_bytes()
            bio = io.BytesIO(content)
            bio.name = str(p.relative_to(ROOT))
            upload_files.append(bio)
            uploaded_manifest.append({"path": str(p.relative_to(ROOT)), "size": p.stat().st_size, "mtime": p.stat().st_mtime})

        batch = vs_api.file_batches.upload_and_poll(vector_store_id=vector_store_id, files=upload_files)
        status = getattr(batch, "status", "unknown")

        manifest["vector_store_id"] = vector_store_id
        manifest["store_name"] = store_name
        manifest["files"] = uploaded_manifest
        manifest["file_count"] = len(uploaded_manifest)
        manifest["last_batch_status"] = status
        manifest["scope"] = "source+docs+memory"
        _write_manifest(manifest)

        LOGS.joinpath("vector_store").mkdir(parents=True, exist_ok=True)
        evidence = LOGS / "vector_store" / f"{now().replace(':','-')}_{uuid.uuid4().hex[:8]}.json"
        evidence.write_text(
            json.dumps(
                {
                    "timestamp": now(),
                    "vector_store_id": vector_store_id,
                    "batch_status": status,
                    "file_count": len(uploaded_manifest),
                    "files": uploaded_manifest,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        append_memory(
            "LAST_ACTION_LOG.md",
            f"\n## {now()} SUCCESS\n\nSynced {len(uploaded_manifest)} safe files to OpenAI vector store `{vector_store_id}`. Batch status: {status}. Evidence: {evidence}\n",
        )

        return ToolResult(
            status=ToolResultStatus.SUCCESS if status in {"completed", "unknown"} else ToolResultStatus.WARNING,
            operation="sync_memory_to_openai_vector_store",
            component="vector_store",
            message=f"OpenAI vector store sync attempted. Batch status: {status}.",
            succeeded=[x["path"] for x in uploaded_manifest[:300]],
            evidence_paths=[str(MANIFEST), str(evidence)],
            next_safe_step="Local markdown and SQLite remain source of truth for operations; vector search is assistive.",
            data={"vector_store_id": vector_store_id, "batch_status": status, "file_count": len(uploaded_manifest)},
        )
    except Exception as e:
        from app.core import log_error

        evidence = log_error("vector_store", "sync_memory_to_openai_vector_store", str(e))
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="sync_memory_to_openai_vector_store",
            component="vector_store",
            message=f"OpenAI vector store sync failed: {e}",
            failed=["OpenAI vector store sync"],
            evidence_paths=[str(evidence)],
            next_safe_step="Check OpenAI SDK version, OPENAI_API_KEY, network, and logs/errors.",
        )


def vector_store_status() -> ToolResult:
    manifest = _load_manifest()
    if not _configured():
        return ToolResult(
            status=ToolResultStatus.NOT_CONFIGURED,
            operation="vector_store_status",
            component="vector_store",
            message="OPENAI_API_KEY is not configured; OpenAI vector store is unavailable.",
            data={"manifest_exists": MANIFEST.exists(), "manifest": manifest},
        )
    if not manifest.get("vector_store_id"):
        return ToolResult(
            status=ToolResultStatus.NOT_CONFIGURED,
            operation="vector_store_status",
            component="vector_store",
            message="OpenAI key exists, but no vector store has been synced yet.",
            data={"manifest_exists": MANIFEST.exists(), "manifest": manifest},
            next_safe_step="Run vector store sync after confirming cost is acceptable.",
        )
    return ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation="vector_store_status",
        component="vector_store",
        message="OpenAI vector store manifest exists.",
        evidence_paths=[str(MANIFEST)],
        data=manifest,
    )
