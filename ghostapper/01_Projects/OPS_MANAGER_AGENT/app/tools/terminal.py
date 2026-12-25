from __future__ import annotations
import subprocess, json, uuid, shlex, re
from functools import lru_cache
from pathlib import Path
import yaml
from app.core import ROOT, LOGS, now, append_memory, log_error
from app.tools.approvals import validate_approval
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus, RiskLevel

DEFAULT_DANGEROUS = [
    "rm ", "rm -", "git reset --hard", "git clean", "push --force", "git push --force",
    "chmod -R", "chown -R", "mkfs", " dd ", "shutdown", "reboot", "format", "wipe",
    ":(){", "forkbomb"
]
DEFAULT_STATE_CHANGING = [
    "pip install", "npm install", "git add", "git commit", "service restart", "systemctl",
    "touch ", "mv ", "cp ", "echo ", "sed -i", "nano ", "vim ", "python -m pip install",
    "python -m build", "npm run build"
]
DEFAULT_READONLY_STARTS = [
    "pwd", "ls", "cat", "tail", "grep", "find", "git status", "git log", "df", "du", "ps",
    "python --version", "python3 --version", "pip freeze", "nvidia-smi", "whoami", "date", "which", "head"
]
SHELL_META = re.compile(r"(;|&&|\|\||\||>|<|`|\$\(|\n)")


@lru_cache(maxsize=1)
def _terminal_policy() -> dict:
    defaults = {
        "readonly_commands": DEFAULT_READONLY_STARTS,
        "state_changing_prefixes": DEFAULT_STATE_CHANGING,
        "dangerous_fragments": DEFAULT_DANGEROUS,
        "require_approval_for_state_changing": True,
    }
    cfg = ROOT / "config" / "tool_permissions.yaml"
    if not cfg.exists():
        return defaults
    try:
        loaded = yaml.safe_load(cfg.read_text(encoding="utf-8")) or {}
        terminal_cfg = loaded.get("terminal") or {}

        def list_field(name: str, fallback: list[str]) -> list[str]:
            raw = terminal_cfg.get(name)
            if not isinstance(raw, list):
                return fallback
            cleaned = [str(x).strip() for x in raw if str(x).strip()]
            return cleaned or fallback

        defaults["readonly_commands"] = list_field("readonly_commands", defaults["readonly_commands"])
        defaults["state_changing_prefixes"] = list_field("state_changing_prefixes", defaults["state_changing_prefixes"])
        defaults["dangerous_fragments"] = list_field("dangerous_fragments", defaults["dangerous_fragments"])
        defaults["require_approval_for_state_changing"] = bool(
            terminal_cfg.get("require_approval_for_state_changing", defaults["require_approval_for_state_changing"])
        )
        return defaults
    except Exception:
        return defaults


def classify_command(cmd: str) -> RiskLevel:
    c = cmd.strip()
    if not c:
        return RiskLevel.UNKNOWN
    policy = _terminal_policy()
    dangerous = policy["dangerous_fragments"]
    state_changing = policy["state_changing_prefixes"]
    readonly = policy["readonly_commands"]
    if any(x in c for x in dangerous):
        return RiskLevel.DANGEROUS
    if SHELL_META.search(c):
        return RiskLevel.UNKNOWN
    if any(c.startswith(x) for x in state_changing):
        return RiskLevel.STATE_CHANGING
    if any(c.startswith(x) for x in readonly):
        return RiskLevel.READ_ONLY
    return RiskLevel.UNKNOWN


def _safe_cwd(cwd: str) -> Path:
    target = (ROOT / cwd).resolve()
    if not str(target).startswith(str(ROOT)):
        raise ValueError(f"Working directory escapes OPS_MANAGER_ROOT: {target}")
    if not target.exists() or not target.is_dir():
        raise ValueError(f"Working directory does not exist: {target}")
    return target


def _write_transcript(session_id: str, payload: dict) -> Path:
    LOGS.joinpath("terminal_transcripts").mkdir(parents=True, exist_ok=True)
    transcript = LOGS / "terminal_transcripts" / f"{now().replace(':','-')}_{session_id}.json"
    transcript.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return transcript


def _run_command(cmd: str, cwd: Path, risk: RiskLevel) -> subprocess.CompletedProcess:
    """Run commands in the safest practical way.

    READ_ONLY commands with no shell metacharacters use shell=False.
    STATE_CHANGING commands may run without approval when policy allows and no
    shell metacharacters are present.
    UNKNOWN/DANGEROUS commands remain approval-gated and use shell=True.
    """
    if risk == RiskLevel.READ_ONLY and not SHELL_META.search(cmd):
        return subprocess.run(shlex.split(cmd), shell=False, cwd=cwd, text=True, capture_output=True, timeout=60)
    return subprocess.run(cmd, shell=True, cwd=cwd, text=True, capture_output=True, timeout=60)

def _approval_required(risk: RiskLevel, cmd: str) -> bool:
    if risk == RiskLevel.READ_ONLY:
        return False
    if risk in {RiskLevel.DANGEROUS, RiskLevel.UNKNOWN}:
        return True
    if risk == RiskLevel.STATE_CHANGING:
        if SHELL_META.search(cmd):
            return True
        return bool(_terminal_policy().get("require_approval_for_state_changing", True))
    return True


def approved_terminal_command_runner(cmd: str, cwd: str = ".", approval_id: str | None = None) -> ToolResult:
    risk = classify_command(cmd)
    session_id = str(uuid.uuid4())
    started = now()
    approval_required = _approval_required(risk, cmd)
    approval_check = validate_approval(approval_id, cmd, risk) if approval_required else ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation="validate_approval",
        component="approvals",
        message="Approval bypassed by policy for a non-shell state-changing command.",
        data={"policy_bypass": True, "risk": str(risk)},
    )
    if approval_check.status != ToolResultStatus.SUCCESS:
        payload = {
            "session_id": session_id,
            "target_machine": "local/container",
            "working_directory": cwd,
            "timestamp": started,
            "command": cmd,
            "stdout": "",
            "stderr": approval_check.message,
            "exit_code": None,
            "risk_level": str(risk),
            "approval_id": approval_id,
            "summary": "Command was blocked before execution by the approval gate.",
            "state_files_updated_afterward": True,
            "next_safe_action": approval_check.next_safe_step or "Approve explicitly or use a simple read-only command.",
            "approval_gate": approval_check.model_dump(),
            "approval_required": approval_required,
        }
        transcript = _write_transcript(session_id, payload)
        append_memory("TERMINAL_SESSIONS.md", f"\n## {started} BLOCKED\n\nCommand: `{cmd}`\nRisk: {risk}\nApproval ID: {approval_id or 'none'}\nTranscript: {transcript}\n")
        append_memory("LAST_ACTION_LOG.md", f"\n## {started} {approval_check.status}\n\nTerminal command blocked before execution. Command: `{cmd}` Risk: {risk}. Transcript: {transcript}\nApproval result: {approval_check.message}\n")
        evidence = [str(transcript)] + approval_check.evidence_paths
        return ToolResult(
            status=approval_check.status,
            operation="approved_terminal_command_runner",
            component="terminal",
            message=f"Command risk is {risk}; {approval_check.message} Transcript saved.",
            not_attempted=[cmd],
            evidence_paths=evidence,
            next_safe_step=approval_check.next_safe_step or "Approve explicitly or use a simple read-only command.",
            data={"risk": risk, "approval": approval_check.data},
        )
    try:
        target = _safe_cwd(cwd)
        snapshot_path = ""
        if risk != RiskLevel.READ_ONLY:
            # Inline snapshot so state-changing/dangerous work always leaves a pre-action trail.
            LOGS.joinpath("pre_action_snapshots").mkdir(parents=True, exist_ok=True)
            snapshot = LOGS / "pre_action_snapshots" / f"{started.replace(':','-')}_{session_id}.md"
            snapshot.write_text(f"# BEFORE_ACTION_SNAPSHOT\n\nCreated: {started}\nRisk: {risk}\nCommand: `{cmd}`\nWorking directory: {target}\nApproval ID: {approval_id}\nExpected outcome: user-approved terminal action\n", encoding="utf-8")
            snapshot_path = str(snapshot)
            append_memory("BEFORE_ACTION_SNAPSHOTS.md", f"\n## {started}\n\nRisk: {risk}\nCommand: `{cmd}`\nApproval ID: {approval_id}\nEvidence: {snapshot}\n")
        cp = _run_command(cmd, target, risk)
        ended = now()
        payload = {
            "session_id": session_id,
            "target_machine": "local/container",
            "working_directory": str(target),
            "timestamp": started,
            "command": cmd,
            "stdout": cp.stdout,
            "stderr": cp.stderr,
            "exit_code": cp.returncode,
            "risk_level": str(risk),
            "approval_id": approval_id,
            "approval_required": approval_required,
            "approval_gate_message": approval_check.message,
            "execution_mode": "shell_false" if risk == RiskLevel.READ_ONLY and not SHELL_META.search(cmd) else "shell_true_after_approval_or_unknown",
            "before_action_snapshot": snapshot_path,
            "summary": "Command completed" if cp.returncode == 0 else "Command failed",
            "state_files_updated_afterward": True,
            "next_safe_action": "Review transcript and update state files if needed.",
        }
        transcript = _write_transcript(session_id, payload)
        append_memory("TERMINAL_SESSIONS.md", f"\n## {started}\n\nTarget: local/container\nWorking directory: {target}\nCommand: `{cmd}`\nRisk: {risk}\nExit code: {cp.returncode}\nTranscript: {transcript}\n")
        append_memory("LAST_ACTION_LOG.md", f"\n## {ended} {'SUCCESS' if cp.returncode == 0 else 'FAILED'}\n\nTerminal command `{cmd}` exit code {cp.returncode}. Transcript: {transcript}\n")
        status = ToolResultStatus.SUCCESS if cp.returncode == 0 else ToolResultStatus.FAILED
        evidence_paths = [str(transcript)] + ([snapshot_path] if snapshot_path else [])
        return ToolResult(
            status=status,
            operation="approved_terminal_command_runner",
            component="terminal",
            message=f"Command exit code {cp.returncode}. Transcript saved.",
            succeeded=[cmd] if cp.returncode == 0 else [],
            failed=[cmd] if cp.returncode else [],
            evidence_paths=evidence_paths,
            data={"stdout": cp.stdout[-4000:], "stderr": cp.stderr[-4000:], "exit_code": cp.returncode, "risk": risk, "approval_id": approval_id},
            next_safe_step="Write a session closeout if this command was part of a work session.",
        )
    except Exception as e:
        payload = {
            "session_id": session_id,
            "target_machine": "local/container",
            "working_directory": cwd,
            "timestamp": started,
            "command": cmd,
            "stdout": "",
            "stderr": str(e),
            "exit_code": None,
            "risk_level": str(risk),
            "approval_id": approval_id,
            "summary": "Command failed before or during subprocess execution.",
            "state_files_updated_afterward": True,
            "next_safe_action": "Run a simpler read-only command and inspect logs.",
            "approval_required": approval_required,
        }
        transcript = _write_transcript(session_id, payload)
        evidence = log_error("terminal", "approved_terminal_command_runner", str(e), {"command": cmd, "cwd": cwd, "transcript": str(transcript)})
        append_memory("TERMINAL_SESSIONS.md", f"\n## {started} FAILED\n\nCommand: `{cmd}`\nRisk: {risk}\nTranscript: {transcript}\nError evidence: {evidence}\n")
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="approved_terminal_command_runner",
            component="terminal",
            message=str(e),
            failed=[cmd],
            evidence_paths=[str(transcript), str(evidence)],
            next_safe_step="Run a simpler read-only command and inspect logs.",
        )
