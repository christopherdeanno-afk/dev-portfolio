from __future__ import annotations

import json
import re
import subprocess
import uuid
from dataclasses import dataclass
from pathlib import Path

from app.core import LOGS, MEMORY, now, append_memory, log_error
from app.schemas.enums import RiskLevel, ToolResultStatus
from app.schemas.results import ToolResult
from app.tools.approvals import validate_approval
from app.tools.terminal import classify_command

HOST_RE = re.compile(r"^[A-Za-z0-9_.@:-]+$")
TABLE_SPLIT_RE = re.compile(r"\s*\|\s*")


@dataclass
class RemoteTarget:
    name: str
    ssh_target: str
    port: int | None = None
    environment: str = "UNKNOWN"
    access_level: str = "READ_ONLY"
    status: str = "UNKNOWN"
    credential_location: str = ""
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "ssh_target": self.ssh_target,
            "port": self.port,
            "environment": self.environment or "UNKNOWN",
            "access_level": self.access_level or "READ_ONLY",
            "status": self.status or "UNKNOWN",
            "credential_location": self.credential_location,
            "notes": self.notes,
        }


def _remote_index_path() -> Path:
    return MEMORY / "REMOTE_ACCESS_INDEX.md"


def _read_remote_index() -> str:
    path = _remote_index_path()
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def _normalize_header(value: str) -> str:
    return value.strip().lower().replace(" ", "_").replace("-", "_")


def _get_any(row: dict[str, str], keys: list[str], default: str = "") -> str:
    for key in keys:
        val = row.get(key)
        if val:
            return val.strip()
    return default

def _parse_port(value: str) -> int | None:
    if not value:
        return None
    try:
        port = int(str(value).strip())
    except Exception:
        return None
    if 1 <= port <= 65535:
        return port
    return None


def _parse_table_targets(text: str) -> list[RemoteTarget]:
    """Parse Markdown tables from REMOTE_ACCESS_INDEX.md.

    Supported columns are intentionally flexible:
    name/target/alias, ssh_target/ssh/host, port/ssh_port/tcp_port,
    environment/env, access/access_level, status, credential_location/credentials, notes.
    """
    targets: list[RemoteTarget] = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "|" not in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        headers = [_normalize_header(c) for c in cells]
        if not any(h in headers for h in ("name", "target", "alias", "ssh_target", "ssh", "host")):
            continue
        if i + 1 >= len(lines) or "---" not in lines[i + 1]:
            continue
        j = i + 2
        while j < len(lines) and "|" in lines[j]:
            values = [c.strip() for c in lines[j].strip().strip("|").split("|")]
            if len(values) < len(headers):
                j += 1
                continue
            row = dict(zip(headers, values))
            name = _get_any(row, ["name", "target", "alias"], "")
            ssh_target = _get_any(row, ["ssh_target", "ssh", "host", "target"], "")
            if name and ssh_target and HOST_RE.match(ssh_target):
                targets.append(
                    RemoteTarget(
                        name=name,
                        ssh_target=ssh_target,
                        port=_parse_port(_get_any(row, ["port", "ssh_port", "tcp_port"], "")),
                        environment=_get_any(row, ["environment", "env"], "UNKNOWN"),
                        access_level=_get_any(row, ["access_level", "access"], "READ_ONLY"),
                        status=_get_any(row, ["status"], "UNKNOWN"),
                        credential_location=_get_any(row, ["credential_location", "credentials", "credential"], ""),
                        notes=_get_any(row, ["notes", "purpose"], ""),
                    )
                )
            j += 1
    return targets


def _parse_key_value_targets(text: str) -> list[RemoteTarget]:
    """Parse human-readable blocks like:

    ## training-runpod
    SSH target: root@1.2.3.4
    Environment: TRAINING
    Access level: READ_ONLY
    Status: ACTIVE
    """
    targets: list[RemoteTarget] = []
    current_name = ""
    current: dict[str, str] = {}
    heading_re = re.compile(r"^#{2,6}\s+(.+?)\s*$")
    kv_re = re.compile(r"^([A-Za-z][A-Za-z _/-]{1,40}):\s*(.*?)\s*$")

    def flush() -> None:
        nonlocal current_name, current
        ssh_target = _get_any(current, ["ssh_target", "ssh", "host"], "")
        if current_name and ssh_target and HOST_RE.match(ssh_target):
            targets.append(
                RemoteTarget(
                    name=current_name,
                    ssh_target=ssh_target,
                    port=_parse_port(_get_any(current, ["port", "ssh_port", "tcp_port"], "")),
                    environment=_get_any(current, ["environment", "env"], "UNKNOWN"),
                    access_level=_get_any(current, ["access_level", "access"], "READ_ONLY"),
                    status=_get_any(current, ["status"], "UNKNOWN"),
                    credential_location=_get_any(current, ["credential_location", "credentials", "credential"], ""),
                    notes=_get_any(current, ["notes", "purpose"], ""),
                )
            )
        current = {}

    for line in text.splitlines():
        m = heading_re.match(line)
        if m:
            flush()
            current_name = m.group(1).strip()
            continue
        km = kv_re.match(line)
        if km and current_name:
            key = _normalize_header(km.group(1))
            current[key] = km.group(2).strip()
    flush()
    return targets


def list_remote_targets() -> list[RemoteTarget]:
    text = _read_remote_index()
    seen: set[tuple[str, str]] = set()
    targets: list[RemoteTarget] = []
    for target in _parse_table_targets(text) + _parse_key_value_targets(text):
        key = (target.name.lower(), target.ssh_target.lower(), str(target.port or ""))
        if key not in seen:
            seen.add(key)
            targets.append(target)
    return targets


def find_remote_target(name_or_host: str) -> RemoteTarget | None:
    requested = (name_or_host or "").strip().lower()
    if not requested:
        return None
    for target in list_remote_targets():
        if requested in {target.name.lower(), target.ssh_target.lower()}:
            return target
    return None


def _write_remote_transcript(session_id: str, payload: dict) -> Path:
    LOGS.joinpath("terminal_transcripts").mkdir(parents=True, exist_ok=True)
    LOGS.joinpath("remote").mkdir(parents=True, exist_ok=True)
    transcript = LOGS / "terminal_transcripts" / f"{now().replace(':','-')}_ssh_{session_id}.json"
    transcript.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    # Mirror small summary in logs/remote for easier browsing.
    remote_summary = LOGS / "remote" / f"{now().replace(':','-')}_ssh_{session_id}.json"
    remote_summary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return transcript


def _blocked_remote_result(status: ToolResultStatus, target: str, command: str, risk: RiskLevel, message: str, next_safe_step: str, extra: dict | None = None) -> ToolResult:
    started = now()
    session_id = uuid.uuid4().hex[:12]
    payload = {
        "session_id": session_id,
        "target_machine": target,
        "working_directory": "remote:unknown",
        "timestamp": started,
        "command": command,
        "stdout": "",
        "stderr": message,
        "exit_code": None,
        "risk_level": str(risk),
        "approval_id": (extra or {}).get("approval_id"),
        "summary": "Remote command was blocked before execution.",
        "state_files_updated_afterward": True,
        "next_safe_action": next_safe_step,
        "extra": extra or {},
    }
    transcript = _write_remote_transcript(session_id, payload)
    append_memory("TERMINAL_SESSIONS.md", f"\n## {started} REMOTE BLOCKED\n\nTarget: {target}\nCommand: `{command}`\nRisk: {risk}\nTranscript: {transcript}\nReason: {message}\n")
    append_memory("LAST_ACTION_LOG.md", f"\n## {started} {status}\n\nRemote SSH command blocked before execution.\n\nTarget: `{target}`\nCommand: `{command}`\nReason: {message}\nTranscript: {transcript}\n")
    return ToolResult(
        status=status,
        operation="ssh_readonly_command",
        component="remote",
        message=message,
        not_attempted=[command],
        evidence_paths=[str(transcript), str(_remote_index_path())],
        next_safe_step=next_safe_step,
        data={"risk": risk, "target": target, **(extra or {})},
    )


def remote_target_registry_status() -> ToolResult:
    targets = list_remote_targets()
    path = _remote_index_path()
    status = ToolResultStatus.SUCCESS if targets else ToolResultStatus.NOT_CONFIGURED
    return ToolResult(
        status=status,
        operation="remote_target_registry_status",
        component="remote",
        message=f"Found {len(targets)} configured remote target(s)." if targets else "No parseable remote targets found in REMOTE_ACCESS_INDEX.md.",
        succeeded=[t.name for t in targets],
        evidence_paths=[str(path)],
        next_safe_step="Add a Markdown table or target block to REMOTE_ACCESS_INDEX.md before using remote SSH." if not targets else "Use target name/alias from the registry, not a raw unrecorded host.",
        data={"targets": [t.to_dict() for t in targets]},
    )


def ssh_readonly_command(target: str, command: str, approval_id: str | None = None) -> ToolResult:
    risk = classify_command(command)
    started = now()
    session_id = uuid.uuid4().hex[:12]

    if not target or not HOST_RE.match(target):
        return _blocked_remote_result(
            ToolResultStatus.BLOCKED,
            target,
            command,
            risk,
            "Target must be a simple registered alias or SSH host string like user@host.",
            "Use a target from REMOTE_ACCESS_INDEX.md.",
            {"approval_id": approval_id},
        )

    target_record = find_remote_target(target)
    if not target_record:
        return _blocked_remote_result(
            ToolResultStatus.NOT_CONFIGURED,
            target,
            command,
            risk,
            "Target is not registered as a parseable target in REMOTE_ACCESS_INDEX.md, so SSH was not attempted.",
            "Add the approved target to REMOTE_ACCESS_INDEX.md with name, SSH target, environment, access level, and credential location.",
            {"approval_id": approval_id, "configured_targets": [t.name for t in list_remote_targets()]},
        )

    if target_record.status.upper() in {"DISABLED", "DEAD", "OLD"}:
        return _blocked_remote_result(
            ToolResultStatus.BLOCKED,
            target,
            command,
            risk,
            f"Target '{target_record.name}' is marked {target_record.status}; SSH was not attempted.",
            "Update REMOTE_ACCESS_INDEX.md only after verifying this target is safe/current.",
            {"approval_id": approval_id, "target_record": target_record.to_dict()},
        )

    if target_record.environment.upper() == "PRODUCTION" and risk != RiskLevel.READ_ONLY and not approval_id:
        # The normal approval gate would also catch this, but the message should scream production.
        return _blocked_remote_result(
            ToolResultStatus.NEEDS_APPROVAL,
            target,
            command,
            risk,
            "PRODUCTION remote target requires explicit approval for non-read-only commands.",
            "Create/approve an exact-command approval, and prefer a dry-run/read-only diagnostic first.",
            {"approval_id": approval_id, "target_record": target_record.to_dict()},
        )

    if risk != RiskLevel.READ_ONLY:
        requested_action = f"ssh {target_record.name} ({target_record.ssh_target}) -- {command}"
        approval = validate_approval(approval_id, requested_action, risk)
        if approval.status != ToolResultStatus.SUCCESS:
            return _blocked_remote_result(
                approval.status,
                target,
                command,
                risk,
                f"Remote command blocked by approval gate: {approval.message}",
                approval.next_safe_step or "Approve the exact remote command before retrying.",
                {"approval_id": approval_id, "approval": approval.model_dump(), "target_record": target_record.to_dict(), "requested_action": requested_action},
            )

    try:
        ssh_args = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10"]
        if target_record.port:
            ssh_args += ["-p", str(target_record.port)]
        ssh_args += [target_record.ssh_target, command]
        cp = subprocess.run(
            ssh_args,
            text=True,
            capture_output=True,
            timeout=45,
        )
        ended = now()
        combined = f"{cp.stdout}\n{cp.stderr}".lower()
        pty_not_supported = "doesn't support pty" in combined or "does not support pty" in combined
        effective_exit = cp.returncode
        if pty_not_supported and effective_exit == 0:
            # Some proxy layers return exit 0 even when they reject non-PTY SSH calls.
            effective_exit = 99
        payload = {
            "session_id": session_id,
            "target_name": target_record.name,
            "target_machine": target_record.ssh_target,
            "environment": target_record.environment,
            "working_directory": "remote:unknown",
            "timestamp": started,
            "command": command,
            "stdout": cp.stdout,
            "stderr": cp.stderr,
            "exit_code": effective_exit,
            "raw_exit_code": cp.returncode,
            "pty_not_supported": pty_not_supported,
            "risk_level": str(risk),
            "approval_id": approval_id,
            "summary": "SSH command completed" if cp.returncode == 0 else "SSH command failed",
            "state_files_updated_afterward": True,
            "next_safe_action": "Review transcript and update relevant state files.",
            "target_record": target_record.to_dict(),
        }
        transcript = _write_remote_transcript(session_id, payload)
        append_memory("TERMINAL_SESSIONS.md", f"\n## {started} SSH\n\nTarget: {target_record.name} / {target_record.ssh_target}\nEnvironment: {target_record.environment}\nCommand: `{command}`\nRisk: {risk}\nExit code: {effective_exit}\nTranscript: {transcript}\n")
        append_memory("LAST_ACTION_LOG.md", f"\n## {ended} {'SUCCESS' if effective_exit == 0 else 'FAILED'}\n\nSSH command `{command}` on `{target_record.name}` exit code {effective_exit}. Transcript: {transcript}\n")
        if pty_not_supported:
            return ToolResult(
                status=ToolResultStatus.WARNING,
                operation="ssh_readonly_command",
                component="remote",
                message="Remote SSH transport rejected non-PTY command execution. Use direct TCP route or web terminal for this target.",
                failed=[command],
                evidence_paths=[str(transcript)],
                data={"stdout": cp.stdout[-4000:], "stderr": cp.stderr[-4000:], "exit_code": effective_exit, "target": target_record.to_dict(), "pty_not_supported": True},
                next_safe_step="Use a direct TCP SSH target with port, or use the provider web terminal for interactive PTY access.",
            )
        return ToolResult(
            status=ToolResultStatus.SUCCESS if effective_exit == 0 else ToolResultStatus.FAILED,
            operation="ssh_readonly_command",
            component="remote",
            message=f"SSH command exit code {effective_exit}. Transcript saved.",
            succeeded=[command] if effective_exit == 0 else [],
            failed=[command] if effective_exit else [],
            evidence_paths=[str(transcript)],
            data={"stdout": cp.stdout[-4000:], "stderr": cp.stderr[-4000:], "exit_code": effective_exit, "raw_exit_code": cp.returncode, "target": target_record.to_dict(), "pty_not_supported": False},
            next_safe_step="Review transcript and update RUNPOD_STATE.md / MODEL_TRAINING_STATE.md if this changed your understanding.",
        )
    except Exception as e:
        payload = {
            "session_id": session_id,
            "target_name": target_record.name,
            "target_machine": target_record.ssh_target,
            "environment": target_record.environment,
            "working_directory": "remote:unknown",
            "timestamp": started,
            "command": command,
            "stdout": "",
            "stderr": str(e),
            "exit_code": None,
            "risk_level": str(risk),
            "approval_id": approval_id,
            "summary": "SSH command failed before or during subprocess execution.",
            "state_files_updated_afterward": True,
            "next_safe_action": "Verify SSH key/alias/network manually, then update REMOTE_ACCESS_INDEX.md.",
            "target_record": target_record.to_dict(),
        }
        transcript = _write_remote_transcript(session_id, payload)
        evidence = log_error("remote", "ssh_readonly_command", str(e), {"target": target_record.to_dict(), "command": command, "transcript": str(transcript)})
        append_memory("TERMINAL_SESSIONS.md", f"\n## {started} SSH FAILED\n\nTarget: {target_record.name}\nCommand: `{command}`\nRisk: {risk}\nTranscript: {transcript}\nError evidence: {evidence}\n")
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="ssh_readonly_command",
            component="remote",
            message=str(e),
            failed=[command],
            evidence_paths=[str(transcript), str(evidence)],
            next_safe_step="Verify SSH key/alias/network manually, then update REMOTE_ACCESS_INDEX.md.",
        )


def inspect_training_pod(target: str) -> ToolResult:
    # Deliberately read-only. Each SSH command creates its own transcript.
    commands = ["pwd", "ls -lah", "find . -maxdepth 3 -type f", "ps aux", "df -h", "git status --short"]
    results = []
    evidence = []
    for cmd in commands:
        res = ssh_readonly_command(target, cmd)
        results.append({"command": cmd, "status": res.status, "message": res.message, "data": res.data})
        evidence.extend(res.evidence_paths)
        if res.status in {ToolResultStatus.NOT_CONFIGURED, ToolResultStatus.BLOCKED, ToolResultStatus.NEEDS_APPROVAL}:
            break
    ts = now()
    append_memory("MODEL_TRAINING_STATE.md", f"\n## Training pod inspection attempt {ts}\n\nTarget: {target}\nResult count: {len(results)}\nEvidence: {evidence}\n")
    success = bool(results) and all(str(r["status"]).endswith("SUCCESS") for r in results)
    return ToolResult(
        status=ToolResultStatus.SUCCESS if success else ToolResultStatus.WARNING,
        operation="inspect_training_pod",
        component="remote",
        message="Training pod inspection attempted with read-only commands. Review evidence and MODEL_TRAINING_STATE.md. Large command output is truncated in tool data but preserved in transcripts.",
        evidence_paths=evidence + [str(MEMORY / "MODEL_TRAINING_STATE.md")],
        data={"results": results},
        next_safe_step="If inspection was blocked, add/verify the target in REMOTE_ACCESS_INDEX.md.",
    )
