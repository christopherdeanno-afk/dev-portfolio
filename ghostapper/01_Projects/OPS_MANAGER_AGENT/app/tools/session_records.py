from __future__ import annotations
import json, uuid
from pathlib import Path
from app.core import ROOT, LOGS, MEMORY, now, append_memory, write_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus, RiskLevel


def create_before_action_snapshot(planned_action: str, risk_level: str = "UNKNOWN", files_likely_affected: str = "unknown", expected_outcome: str = "unknown", backup_status: str = "not checked", approval_status: str = "not required or not requested") -> ToolResult:
    ts = now()
    sid = uuid.uuid4().hex[:12]
    LOGS.joinpath("pre_action_snapshots").mkdir(parents=True, exist_ok=True)
    path = LOGS / "pre_action_snapshots" / f"{ts.replace(':','-')}_{sid}.md"
    current_state = ""
    try:
        current_state = (MEMORY / "CURRENT_STATE.md").read_text(encoding="utf-8", errors="ignore")[:4000]
    except Exception:
        current_state = "CURRENT_STATE.md could not be read."
    text = f"""# BEFORE_ACTION_SNAPSHOT

Created: {ts}
Snapshot ID: {sid}
Risk level: {risk_level}

## Planned Action

{planned_action}

## Current State Excerpt

{current_state}

## Files Likely Affected

{files_likely_affected}

## Backup Status

{backup_status}

## Approval Status

{approval_status}

## Expected Outcome

{expected_outcome}

## Rule

If reality differs from this plan, stop and write the conflict/failure into LAST_ACTION_LOG.md and NEXT_ACTION.md.
"""
    path.write_text(text, encoding="utf-8")
    append_memory("BEFORE_ACTION_SNAPSHOTS.md", f"\n## {ts}\n\nSnapshot ID: {sid}\nRisk: {risk_level}\nPlanned action: {planned_action}\nEvidence: {path}\n")
    append_memory("LAST_ACTION_LOG.md", f"\n## {ts} SUCCESS\n\nBefore-action snapshot created for: {planned_action}\nEvidence: {path}\n")
    return ToolResult(status=ToolResultStatus.SUCCESS, operation="create_before_action_snapshot", component="session_records", message="Before-action snapshot saved visibly.", succeeded=[planned_action], evidence_paths=[str(path), str(MEMORY / "BEFORE_ACTION_SNAPSHOTS.md")], data={"snapshot_id": sid, "path": str(path)})


def write_session_closeout(summary: str, files_touched: str = "none recorded", tools_used: str = "none recorded", commands_run: str = "none recorded", errors: str = "none recorded", state_files_updated: str = "unknown", index_updated: str = "unknown", verification_performed: str = "unknown", remains_broken: str = "unknown", next_safe_action: str = "Review this closeout and update NEXT_ACTION.md if needed.", do_not_touch_warnings: str = "none recorded") -> ToolResult:
    ts = now()
    cid = uuid.uuid4().hex[:12]
    LOGS.joinpath("closeouts").mkdir(parents=True, exist_ok=True)
    path = LOGS / "closeouts" / f"{ts.replace(':','-')}_{cid}.md"
    text = f"""# SESSION_CLOSEOUT

Created: {ts}
Closeout ID: {cid}

## What Happened

{summary}

## Files Touched

{files_touched}

## Tools Used

{tools_used}

## Commands Run

{commands_run}

## Errors

{errors}

## State Files Updated

{state_files_updated}

## Index Updated

{index_updated}

## Verification Performed

{verification_performed}

## What Remains Broken

{remains_broken}

## Next Safe Action

{next_safe_action}

## Do-Not-Touch Warnings

{do_not_touch_warnings}
"""
    path.write_text(text, encoding="utf-8")
    append_memory("SESSION_CLOSEOUTS.md", f"\n## {ts}\n\nCloseout ID: {cid}\nSummary: {summary}\nNext safe action: {next_safe_action}\nEvidence: {path}\n")
    write_memory("NEXT_ACTION.md", f"# NEXT_ACTION\n\nLast updated: {ts}\n\n## Next Safe Action\n\n{next_safe_action}\n\n## Source\n\nSession closeout: {path}\n")
    append_memory("LAST_ACTION_LOG.md", f"\n## {ts} SUCCESS\n\nSession closeout written. Evidence: {path}\n")
    return ToolResult(status=ToolResultStatus.SUCCESS, operation="write_session_closeout", component="session_records", message="Session closeout saved and NEXT_ACTION.md updated.", succeeded=["memory/SESSION_CLOSEOUTS.md", "memory/NEXT_ACTION.md"], evidence_paths=[str(path), str(MEMORY / "SESSION_CLOSEOUTS.md"), str(MEMORY / "NEXT_ACTION.md")], data={"closeout_id": cid, "path": str(path)})
