from __future__ import annotations
from pathlib import Path
import json
from app.core import ROOT, MEMORY, LOGS, SQLITE, now, write_memory, append_memory, db
from app.agent.tool_registry import TOOLS
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus


def generate_truth_report(label: str = "manual") -> ToolResult:
    """Create a visible truth report about the manager's current implementation state."""
    ts = now()
    LOGS.joinpath("truth_reports").mkdir(parents=True, exist_ok=True)

    statuses: dict[str, int] = {}
    for tool in TOOLS.values():
        statuses[tool.status] = statuses.get(tool.status, 0) + 1

    memory_files = sorted(p.name for p in MEMORY.glob("*.md"))
    missing_core = [x for x in [
        "CURRENT_STATE.md", "PROJECT_INDEX.md", "OPERATIONAL_ASSETS.md", "AGENT_TOOL_REGISTRY.md",
        "SELF_CHECK_REPORT.md", "CONFLICTS.md", "UNKNOWN_ITEMS.md", "COST_USAGE.md", "LAST_ACTION_LOG.md", "NEXT_ACTION.md"
    ] if x not in memory_files]

    sqlite_ok = SQLITE.exists()
    row_counts = {}
    try:
        conn = db()
        for table in ["documents", "update_packets", "tool_runs", "terminal_sessions", "approvals"]:
            try:
                row_counts[table] = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            except Exception as exc:
                row_counts[table] = f"ERROR: {exc}"
        conn.close()
    except Exception as exc:
        sqlite_ok = False
        row_counts["sqlite_error"] = str(exc)

    not_ready = [t.name for t in TOOLS.values() if t.status in {"NOT_IMPLEMENTED", "NOT_CONFIGURED", "FAILED_SELF_TEST"}]
    approval_required = [t.name for t in TOOLS.values() if t.status == "APPROVAL_REQUIRED"]

    report = f"""# STARTUP_TRUTH_REPORT_VERSION_9

Generated: {ts}
Trigger: {label}

## Verdict

This repository is a runnable scaffold/control-center base. It is not a fully configured live-ops system until real paths, credentials, and remote targets are added and self-checks pass in the target environment.

## Capability Status Counts

{json.dumps(statuses, indent=2)}

## What Is Real

- FastAPI app structure exists.
- Login/session UI exists.
- Visible memory files exist.
- Tool registry exists.
- Self-checks exist.
- Import scan exists with allowed-path enforcement.
- Terminal/operator mode exists with approval gate and mandatory transcripts.
- Before-action snapshots are automatically created for approved non-read-only terminal commands.
- Local retrieval and state-file answering exist.
- Backup/export function exists.
- OpenAI SDK inspection, Responses API wrapper, cost logging, and vector store paths exist but require configuration and optional approval for live tests.
- Secret dropbox env-writer exists and requires exact approval before writing env files.
- Git prepare-commit and prepare-push reports exist and do not run write commands.
- Backup restore report exists and does not restore files automatically.
- Remote target registry parsing exists. Remote SSH only attempts configured, parseable REMOTE_ACCESS_INDEX.md targets and blocked attempts save transcripts.

## What Is Not Ready / Needs Configuration

{chr(10).join(f"- {name}" for name in not_ready) if not_ready else "- None recorded."}

## Approval-Required Tools

{chr(10).join(f"- {name}" for name in approval_required) if approval_required else "- None recorded."}

## Core Memory Check

Missing core files: {missing_core or "none"}

## SQLite Check

SQLite path: {SQLITE}
SQLite exists: {sqlite_ok}

Table row counts:

```json
{json.dumps(row_counts, indent=2)}
```

## Next Safe Step

Run `python app/bootstrap.py`, then open the app and run an initial import scan on an allowed project path. Add real external service credentials only through config/dropbox workflows, not by hardcoding them.
"""
    mem_path = MEMORY / "STARTUP_TRUTH_REPORT_VERSION_9.md"
    log_path = LOGS / "truth_reports" / f"{ts.replace(':','-')}_truth_report_v9.md"
    write_memory("STARTUP_TRUTH_REPORT_VERSION_9.md", report)
    log_path.write_text(report, encoding="utf-8")
    append_memory("LAST_ACTION_LOG.md", f"\n## {ts} SUCCESS\n\nGenerated Version 9 truth report. Evidence: {mem_path}, {log_path}\n")
    return ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation="generate_truth_report",
        component="truth_report",
        message="Truth report generated.",
        succeeded=["memory/STARTUP_TRUTH_REPORT_VERSION_9.md"],
        evidence_paths=[str(mem_path), str(log_path)],
        next_safe_step="Review the report before claiming the app is ready.",
        data={"status_counts": statuses, "not_ready": not_ready, "approval_required": approval_required},
    )
