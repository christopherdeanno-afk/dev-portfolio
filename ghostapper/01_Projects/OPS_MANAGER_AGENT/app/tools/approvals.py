from __future__ import annotations
import uuid, datetime as dt
import yaml
from app.core import ROOT, db, now, append_memory, log_error, init_db
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus, RiskLevel

APPROVAL_TTL_MINUTES = 60


def _iso(dt_obj: dt.datetime) -> str:
    return dt_obj.astimezone().isoformat(timespec='seconds')


def _parse_iso(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        return dt.datetime.fromisoformat(value)
    except Exception:
        return None

def _approval_ttl_minutes() -> int:
    cfg = ROOT / "config" / "tool_permissions.yaml"
    if not cfg.exists():
        return APPROVAL_TTL_MINUTES
    try:
        data = yaml.safe_load(cfg.read_text(encoding="utf-8")) or {}
        value = (data.get("approvals") or {}).get("ttl_minutes", APPROVAL_TTL_MINUTES)
        ttl = int(value)
        if ttl < 1:
            return APPROVAL_TTL_MINUTES
        return min(ttl, 60 * 24 * 14)
    except Exception:
        return APPROVAL_TTL_MINUTES


def create_approval_request(requested_action: str, risk_level: str, reason: str = '', command_preview: str = '') -> ToolResult:
    init_db()
    approval_id = str(uuid.uuid4())
    created = dt.datetime.now(dt.timezone.utc).astimezone()
    ttl_minutes = _approval_ttl_minutes()
    expires = created + dt.timedelta(minutes=ttl_minutes)
    try:
        conn = db()
        conn.execute(
            "INSERT INTO approvals (id, requested_action, risk_level, reason, command_preview, approved_by, approved_at, expires_at, status) VALUES (?,?,?,?,?,?,?,?,?)",
            (approval_id, requested_action, risk_level, reason, command_preview, '', '', _iso(expires), 'PENDING'),
        )
        conn.commit(); conn.close()
        append_memory('LAST_ACTION_LOG.md', f"\n## {_iso(created)} NEEDS_APPROVAL\n\nApproval request created.\n\nApproval ID: `{approval_id}`\nRisk: {risk_level}\nAction: {requested_action}\nExpires: {_iso(expires)}\n")
        return ToolResult(
            status=ToolResultStatus.NEEDS_APPROVAL,
            operation='create_approval_request',
            component='approvals',
            message=f'Approval request created and saved to SQLite. TTL: {ttl_minutes} minute(s).',
            evidence_paths=['sqlite/ops_manager.db', 'memory/LAST_ACTION_LOG.md'],
            next_safe_step='Review the request on /app/approvals and approve only if the command is expected and safe.',
            data={'approval_id': approval_id, 'expires_at': _iso(expires), 'status': 'PENDING'},
        )
    except Exception as e:
        evidence = log_error('approvals', 'create_approval_request', str(e), {'requested_action': requested_action, 'risk_level': risk_level})
        return ToolResult(status=ToolResultStatus.FAILED, operation='create_approval_request', component='approvals', message=str(e), failed=['approval request'], evidence_paths=[str(evidence)], next_safe_step='Inspect logs/errors and SQLite schema.')


def list_approvals(status: str | None = None) -> list[dict]:
    init_db()
    conn = db()
    if status:
        rows = conn.execute("SELECT * FROM approvals WHERE status=? ORDER BY expires_at DESC", (status,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM approvals ORDER BY expires_at DESC LIMIT 100").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def approve_request(approval_id: str, approved_by: str = 'admin') -> ToolResult:
    init_db()
    try:
        conn = db(); row = conn.execute("SELECT * FROM approvals WHERE id=?", (approval_id,)).fetchone()
        if not row:
            conn.close()
            return ToolResult(status=ToolResultStatus.FAILED, operation='approve_request', component='approvals', message='Approval ID was not found.', failed=[approval_id], next_safe_step='Create a new approval request from Operator Mode.')
        row = dict(row)
        if row.get('status') != 'PENDING':
            conn.close()
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='approve_request', component='approvals', message=f"Approval is not pending; current status is {row.get('status')}.", not_attempted=[approval_id], next_safe_step='Create a fresh approval request if the action is still needed.')
        expires = _parse_iso(row.get('expires_at'))
        current = dt.datetime.now(dt.timezone.utc).astimezone()
        if expires and expires < current:
            conn.execute("UPDATE approvals SET status=? WHERE id=?", ('EXPIRED', approval_id)); conn.commit(); conn.close()
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='approve_request', component='approvals', message='Approval expired before it was approved.', not_attempted=[approval_id], next_safe_step='Create a fresh approval request.')
        approved_at = _iso(current)
        conn.execute("UPDATE approvals SET status=?, approved_by=?, approved_at=? WHERE id=?", ('APPROVED', approved_by, approved_at, approval_id))
        conn.commit(); conn.close()
        append_memory('LAST_ACTION_LOG.md', f"\n## {approved_at} SUCCESS\n\nApproval request approved.\n\nApproval ID: `{approval_id}`\nApproved by: {approved_by}\n")
        return ToolResult(status=ToolResultStatus.SUCCESS, operation='approve_request', component='approvals', message='Approval saved.', succeeded=[approval_id], evidence_paths=['sqlite/ops_manager.db', 'memory/LAST_ACTION_LOG.md'], next_safe_step='Copy the approval ID into Operator Mode and run only the matching command.')
    except Exception as e:
        evidence = log_error('approvals', 'approve_request', str(e), {'approval_id': approval_id})
        return ToolResult(status=ToolResultStatus.FAILED, operation='approve_request', component='approvals', message=str(e), failed=[approval_id], evidence_paths=[str(evidence)], next_safe_step='Inspect logs/errors and SQLite schema.')


def deny_request(approval_id: str, approved_by: str = 'admin') -> ToolResult:
    init_db()
    try:
        conn = db(); row = conn.execute("SELECT * FROM approvals WHERE id=?", (approval_id,)).fetchone()
        if not row:
            conn.close(); return ToolResult(status=ToolResultStatus.FAILED, operation='deny_request', component='approvals', message='Approval ID was not found.', failed=[approval_id])
        ts = now()
        conn.execute("UPDATE approvals SET status=?, approved_by=?, approved_at=? WHERE id=?", ('DENIED', approved_by, ts, approval_id))
        conn.commit(); conn.close()
        append_memory('LAST_ACTION_LOG.md', f"\n## {ts} BLOCKED\n\nApproval request denied.\n\nApproval ID: `{approval_id}`\n")
        return ToolResult(status=ToolResultStatus.SUCCESS, operation='deny_request', component='approvals', message='Approval denied.', succeeded=[approval_id], evidence_paths=['sqlite/ops_manager.db'])
    except Exception as e:
        evidence = log_error('approvals', 'deny_request', str(e), {'approval_id': approval_id})
        return ToolResult(status=ToolResultStatus.FAILED, operation='deny_request', component='approvals', message=str(e), failed=[approval_id], evidence_paths=[str(evidence)])


def validate_approval(approval_id: str | None, requested_action: str, risk_level: RiskLevel) -> ToolResult:
    if risk_level == RiskLevel.READ_ONLY:
        return ToolResult(status=ToolResultStatus.SUCCESS, operation='validate_approval', component='approvals', message='Read-only command does not require approval.', succeeded=[requested_action])
    if not approval_id:
        return create_approval_request(requested_action=requested_action, risk_level=str(risk_level), reason='Terminal command requires approval.', command_preview=requested_action)
    init_db()
    try:
        conn = db(); row = conn.execute("SELECT * FROM approvals WHERE id=?", (approval_id,)).fetchone(); conn.close()
        if not row:
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='validate_approval', component='approvals', message='Approval ID not found.', not_attempted=[requested_action], next_safe_step='Create a new approval request from Operator Mode.')
        row = dict(row)
        if row.get('status') != 'APPROVED':
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='validate_approval', component='approvals', message=f"Approval is {row.get('status')}, not APPROVED.", not_attempted=[requested_action], next_safe_step='Approve the request on /app/approvals or create a fresh request.')
        expires = _parse_iso(row.get('expires_at'))
        current = dt.datetime.now(dt.timezone.utc).astimezone()
        if expires and expires < current:
            conn = db(); conn.execute("UPDATE approvals SET status=? WHERE id=?", ('EXPIRED', approval_id)); conn.commit(); conn.close()
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='validate_approval', component='approvals', message='Approval expired.', not_attempted=[requested_action], next_safe_step='Create a fresh approval request.')
        preview = row.get('command_preview') or ''
        if preview and preview.strip() != requested_action.strip():
            return ToolResult(status=ToolResultStatus.BLOCKED, operation='validate_approval', component='approvals', message='Approval command preview does not match this command exactly.', not_attempted=[requested_action], next_safe_step='Create a new approval request for this exact command.')
        return ToolResult(status=ToolResultStatus.SUCCESS, operation='validate_approval', component='approvals', message='Approval is valid for this exact command.', succeeded=[approval_id], data={'approval_id': approval_id})
    except Exception as e:
        evidence = log_error('approvals', 'validate_approval', str(e), {'approval_id': approval_id, 'requested_action': requested_action})
        return ToolResult(status=ToolResultStatus.FAILED, operation='validate_approval', component='approvals', message=str(e), failed=['approval validation'], evidence_paths=[str(evidence)], next_safe_step='Inspect logs/errors and SQLite schema.')
