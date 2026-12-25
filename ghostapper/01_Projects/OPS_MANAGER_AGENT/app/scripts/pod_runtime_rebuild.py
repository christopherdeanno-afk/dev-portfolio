#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from app.ai.vector_store import sync_memory_to_openai_vector_store
from app.core import ROOT as APP_ROOT
from app.core import append_memory, db, log_error, now
from app.indexing.indexer import index_file, index_folder
from app.schemas.enums import ToolResultStatus


def _env_flag(name: str, default: str = "1") -> bool:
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


def _reset_document_index() -> None:
    conn = db()
    conn.execute("DELETE FROM chunks")
    conn.execute("DELETE FROM documents")
    conn.commit()
    conn.close()


def _index_targets() -> list[str]:
    raw = os.environ.get("OPS_RUNTIME_INDEX_PATHS", "app,docs,playbooks,memory,scripts,config,@root_markdown")
    return [x.strip() for x in raw.split(",") if x.strip()]


def run_index_rebuild() -> dict:
    report = {
        "status": "skipped",
        "targets": [],
        "indexed_success_count": 0,
        "indexed_fail_count": 0,
        "errors": [],
    }
    if not _env_flag("OPS_RUNTIME_INDEX_REBUILD_ON_BOOT", "1"):
        return report

    report["status"] = "running"
    if _env_flag("OPS_RUNTIME_INDEX_RESET_ON_BOOT", "1"):
        _reset_document_index()

    per_dir_max = _env_int("OPS_RUNTIME_INDEX_MAX_FILES_PER_DIR", 6000)

    for token in _index_targets():
        if token == "@root_markdown":
            for md in sorted(APP_ROOT.glob("*.md")):
                res = index_file(str(md))
                if res.status == ToolResultStatus.SUCCESS:
                    report["indexed_success_count"] += 1
                else:
                    report["indexed_fail_count"] += 1
                    report["errors"].append({"target": str(md), "message": res.message})
            report["targets"].append("@root_markdown")
            continue

        target = (APP_ROOT / token).resolve()
        if not str(target).startswith(str(APP_ROOT)):
            continue
        if not target.exists():
            continue
        report["targets"].append(str(target.relative_to(APP_ROOT)))

        if target.is_file():
            res = index_file(str(target))
            if res.status == ToolResultStatus.SUCCESS:
                report["indexed_success_count"] += 1
            else:
                report["indexed_fail_count"] += 1
                report["errors"].append({"target": str(target.relative_to(APP_ROOT)), "message": res.message})
            continue

        res = index_folder(str(target), max_files=per_dir_max)
        report["indexed_success_count"] += int((res.data or {}).get("success_count", 0))
        report["indexed_fail_count"] += int((res.data or {}).get("fail_count", 0))
        if res.status not in {ToolResultStatus.SUCCESS, ToolResultStatus.WARNING}:
            report["errors"].append({"target": str(target.relative_to(APP_ROOT)), "message": res.message})

    report["status"] = "ok" if not report["errors"] else "warning"
    return report


def run_vector_rebuild() -> dict:
    report = {"status": "skipped"}
    if not _env_flag("OPS_RUNTIME_VECTOR_SYNC_ON_BOOT", "1"):
        return report

    res = sync_memory_to_openai_vector_store(
        store_name=os.environ.get("OPS_VECTOR_STORE_NAME", "OPS_MANAGER_AGENT_MEMORY"),
        force_recreate=_env_flag("OPS_VECTOR_STORE_RECREATE_ON_SYNC", "1"),
    )
    report = {
        "status": res.status.value,
        "message": res.message,
        "next_safe_step": res.next_safe_step,
        "evidence_paths": res.evidence_paths,
        "data": res.data,
    }
    return report


def main() -> int:
    try:
        timestamp = now()
        out = {
            "timestamp": timestamp,
            "runtime_root": str(APP_ROOT),
            "index_rebuild": run_index_rebuild(),
            "vector_sync": run_vector_rebuild(),
        }
        log_dir = APP_ROOT / "logs" / "runtime_rebuild"
        log_dir.mkdir(parents=True, exist_ok=True)
        report_path = log_dir / f"{timestamp.replace(':','-')}.json"
        report_path.write_text(json.dumps(out, indent=2), encoding="utf-8")

        append_memory(
            "LAST_ACTION_LOG.md",
            (
                f"\n## {timestamp} SUCCESS\n\n"
                f"Pod runtime rebuild completed. Index status: {out['index_rebuild']['status']} "
                f"(ok={out['index_rebuild']['indexed_success_count']} fail={out['index_rebuild']['indexed_fail_count']}). "
                f"Vector sync status: {out['vector_sync'].get('status', 'skipped')}. Evidence: {report_path}\n"
            ),
        )
        print(json.dumps(out, indent=2))
        return 0
    except Exception as exc:
        evidence = log_error("runtime_rebuild", "pod_runtime_rebuild", str(exc))
        print(json.dumps({"status": "FAILED", "error": str(exc), "evidence": str(evidence)}, indent=2))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
