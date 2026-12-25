from __future__ import annotations

import re
import uuid
from pathlib import Path
from app.core import ROOT, MEMORY, LOGS, now, append_memory, log_error
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus, RiskLevel
from app.service_catalog import dropbox_service_files
from app.tools.approvals import validate_approval
from app.tools.secrets import scan_gitignore_for_secret_safety

ENV_LINE_RE = re.compile(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]{1,})\s*=\s*(.*)\s*$")


def safe_service_files() -> set[str]:
    return set(dropbox_service_files())


def _safe_rel_path(rel: str) -> Path:
    rel = rel.strip().lstrip("/")
    if not rel or ".." in Path(rel).parts:
        raise ValueError("Target path must be a relative path inside OPS_MANAGER_ROOT.")
    target = (ROOT / rel).resolve()
    if not str(target).startswith(str(ROOT)):
        raise ValueError("Target path escapes OPS_MANAGER_ROOT.")
    name = target.name
    if name == ".env" or name.startswith(".env.") or name.endswith(".env") or name == "local_auth.env":
        return target
    raise ValueError("Target env path must look like .env, .env.*, *.env, or config/local_auth.env.")


def parse_env_note(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in text.splitlines():
        m = ENV_LINE_RE.match(line)
        if not m:
            continue
        key = m.group(1).strip()
        value = m.group(2).strip().strip('"').strip("'")
        if key and value:
            found[key] = value
    return found


def scan_secret_dropbox_variables() -> ToolResult:
    box = ROOT / "human_secrets_dropbox"
    box.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in sorted(box.glob("*.txt")):
        if p.name == "README_PUT_SECRETS_HERE.txt":
            continue
        try:
            vars_found = parse_env_note(p.read_text(encoding="utf-8", errors="ignore"))
            rows.append({"file": str(p.relative_to(ROOT)), "variable_names": sorted(vars_found), "count": len(vars_found)})
        except Exception as exc:
            rows.append({"file": str(p.relative_to(ROOT)), "error": str(exc), "count": 0})
    ts = now()
    LOGS.joinpath("secret_dropbox").mkdir(parents=True, exist_ok=True)
    evidence = LOGS / "secret_dropbox" / f"{ts.replace(':','-')}_{uuid.uuid4().hex[:8]}_scan.json"
    import json
    evidence.write_text(json.dumps({"timestamp": ts, "files": rows}, indent=2), encoding="utf-8")
    append_memory("SECRET_LOCATIONS.md", "\n## Secret dropbox variable scan " + ts + "\n\nRaw values were not printed.\n\n" + "\n".join(f"- {r.get('file')}: {', '.join(r.get('variable_names', [])) or 'no variables found'}" for r in rows) + f"\n\nEvidence: {evidence}\n")
    append_memory("LAST_ACTION_LOG.md", f"\n## {ts} SUCCESS\n\nScanned secret dropbox variable names. Raw values not printed. Evidence: {evidence}\n")
    return ToolResult(status=ToolResultStatus.SUCCESS, operation="scan_secret_dropbox_variables", component="env_writer", message="Scanned secret dropbox and displayed variable names only. Raw values not printed.", succeeded=[r["file"] for r in rows if "file" in r], evidence_paths=[str(evidence), str(MEMORY / "SECRET_LOCATIONS.md")], data={"files": rows})

def reveal_secret_from_dropbox(service_file: str, key_name: str) -> ToolResult:
    """Read one secret value for the authenticated operator.

    This returns raw value in the tool response and intentionally does not write
    raw secret values into memory logs/state files.
    """
    try:
        service_file = Path(service_file).name
        known_files = safe_service_files()
        if service_file not in known_files:
            return ToolResult(
                status=ToolResultStatus.BLOCKED,
                operation="reveal_secret_from_dropbox",
                component="env_writer",
                message="Blocked: service file is not one of the known secret dropbox files.",
                not_attempted=[service_file],
                next_safe_step="Use one of the known dropbox files from config/service_catalog.yaml.",
                data={"known_dropbox_files": sorted(known_files)},
            )
        source = ROOT / "human_secrets_dropbox" / service_file
        if not source.exists():
            return ToolResult(
                status=ToolResultStatus.NOT_CONFIGURED,
                operation="reveal_secret_from_dropbox",
                component="env_writer",
                message="Secret dropbox source file does not exist.",
                failed=[str(source.relative_to(ROOT))],
                next_safe_step="Create the dropbox file and add KEY=VALUE lines.",
            )
        lookup_key = (key_name or "").strip()
        if not lookup_key:
            return ToolResult(
                status=ToolResultStatus.FAILED,
                operation="reveal_secret_from_dropbox",
                component="env_writer",
                message="Key name is required.",
                failed=[key_name],
                next_safe_step="Provide a variable name such as OPENAI_API_KEY.",
            )
        values = parse_env_note(source.read_text(encoding="utf-8", errors="ignore"))
        if lookup_key not in values:
            return ToolResult(
                status=ToolResultStatus.WARNING,
                operation="reveal_secret_from_dropbox",
                component="env_writer",
                message=f"Variable {lookup_key} was not found in {service_file}.",
                failed=[lookup_key],
                next_safe_step="Check spelling or update the dropbox file.",
                data={"service_file": service_file, "known_keys": sorted(values.keys())},
            )
        secret_value = values[lookup_key]
        return ToolResult(
            status=ToolResultStatus.SUCCESS,
            operation="reveal_secret_from_dropbox",
            component="env_writer",
            message="Secret value loaded from dropbox for authenticated operator.",
            succeeded=[lookup_key],
            data={"service_file": service_file, "key_name": lookup_key, "value": secret_value, "length": len(secret_value)},
            next_safe_step="Use this value immediately and avoid copying it into tracked source files.",
        )
    except Exception as exc:
        evidence = log_error("env_writer", "reveal_secret_from_dropbox", str(exc), {"service_file": service_file, "key_name": key_name})
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="reveal_secret_from_dropbox",
            component="env_writer",
            message=str(exc),
            failed=[key_name],
            evidence_paths=[str(evidence)],
            next_safe_step="Inspect logs/errors and verify paths/permissions.",
        )


def approved_write_env_from_dropbox(service_file: str, target_env_path: str, approval_id: str | None = None) -> ToolResult:
    """Copy KEY=VALUE lines from one human_secrets_dropbox file into a target env file.

    Raw values are read and written, but never returned, printed, or logged. This is state-changing and requires an exact approval.
    """
    service_file = Path(service_file).name
    action = f"write_env_from_dropbox:{service_file}->{target_env_path}"
    approval = validate_approval(approval_id, action, RiskLevel.STATE_CHANGING)
    if approval.status != ToolResultStatus.SUCCESS:
        return ToolResult(status=approval.status, operation="approved_write_env_from_dropbox", component="env_writer", message="Approval required before writing env file. " + approval.message, not_attempted=[action], evidence_paths=approval.evidence_paths, next_safe_step=approval.next_safe_step or "Approve the exact env write request, then retry.", data=approval.data)
    try:
        known_files = safe_service_files()
        if service_file not in known_files:
            return ToolResult(
                status=ToolResultStatus.BLOCKED,
                operation="approved_write_env_from_dropbox",
                component="env_writer",
                message="Blocked: service file is not one of the known secret dropbox files.",
                not_attempted=[service_file],
                next_safe_step="Use one of the named dropbox files from config/service_catalog.yaml.",
                data={"known_dropbox_files": sorted(known_files)},
            )
        source = ROOT / "human_secrets_dropbox" / service_file
        if not source.exists():
            return ToolResult(status=ToolResultStatus.NOT_CONFIGURED, operation="approved_write_env_from_dropbox", component="env_writer", message="Secret dropbox source file does not exist.", failed=[str(source.relative_to(ROOT))], next_safe_step="Create the dropbox file and add KEY=VALUE lines.")
        target = _safe_rel_path(target_env_path)
        values = parse_env_note(source.read_text(encoding="utf-8", errors="ignore"))
        if not values:
            return ToolResult(status=ToolResultStatus.WARNING, operation="approved_write_env_from_dropbox", component="env_writer", message="No KEY=VALUE variables were found in the dropbox file.", failed=[str(source.relative_to(ROOT))], next_safe_step="Add variables like OPENAI_API_KEY=... without quotes if possible.")
        gitignore = scan_gitignore_for_secret_safety()
        if gitignore.status not in {ToolResultStatus.SUCCESS, ToolResultStatus.WARNING}:
            return ToolResult(status=ToolResultStatus.BLOCKED, operation="approved_write_env_from_dropbox", component="env_writer", message="Gitignore safety check failed before env write.", not_attempted=[str(target.relative_to(ROOT))], evidence_paths=gitignore.evidence_paths, next_safe_step="Fix .gitignore safety before writing env files.")

        existing: dict[str, str] = {}
        if target.exists():
            existing = parse_env_note(target.read_text(encoding="utf-8", errors="ignore"))
        existing.update(values)
        target.parent.mkdir(parents=True, exist_ok=True)
        lines = ["# Written by OPS_MANAGER_AGENT approved env writer", f"# Updated: {now()}", "# Raw values intentionally omitted from logs/state files.", ""]
        for key in sorted(existing):
            val = existing[key].replace("\n", "")
            lines.append(f"{key}={val}")
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")

        ts = now()
        LOGS.joinpath("env_writes").mkdir(parents=True, exist_ok=True)
        evidence = LOGS / "env_writes" / f"{ts.replace(':','-')}_{uuid.uuid4().hex[:8]}.md"
        var_names = sorted(values)
        evidence.write_text(f"# ENV_WRITE_REPORT\n\nTimestamp: {ts}\nSource: human_secrets_dropbox/{service_file}\nTarget: {target.relative_to(ROOT)}\nVariables written: {', '.join(var_names)}\nRaw values printed: no\nApproval ID: {approval_id}\n", encoding="utf-8")
        append_memory("SECRET_LOCATIONS.md", f"\n## Env write {ts}\n\nSource: human_secrets_dropbox/{service_file}\nTarget: {target.relative_to(ROOT)}\nVariable names: {', '.join(var_names)}\nRaw values stored in state files: no\nApproval ID: {approval_id}\nEvidence: {evidence}\n")
        append_memory("ENVIRONMENT_INDEX.md", f"\n## Environment update {ts}\n\nTarget env file: {target.relative_to(ROOT)}\nVariables present/updated: {', '.join(var_names)}\nSource: human_secrets_dropbox/{service_file}\nRaw values printed: no\n")
        append_memory("LAST_ACTION_LOG.md", f"\n## {ts} SUCCESS\n\nApproved env write completed. Source: human_secrets_dropbox/{service_file}. Target: {target.relative_to(ROOT)}. Variables: {', '.join(var_names)}. Raw values not printed. Evidence: {evidence}\n")
        return ToolResult(status=ToolResultStatus.SUCCESS, operation="approved_write_env_from_dropbox", component="env_writer", message=f"Wrote {len(var_names)} variable(s) to {target.relative_to(ROOT)}. Raw values were not printed.", succeeded=[str(target.relative_to(ROOT))], evidence_paths=[str(evidence), str(MEMORY / "SECRET_LOCATIONS.md"), str(MEMORY / "ENVIRONMENT_INDEX.md")], data={"target": str(target.relative_to(ROOT)), "variable_names": var_names}, next_safe_step="Run self-check and verify the app/service reads the env file correctly.")
    except Exception as exc:
        evidence = log_error("env_writer", "approved_write_env_from_dropbox", str(exc), {"service_file": service_file, "target_env_path": target_env_path})
        return ToolResult(status=ToolResultStatus.FAILED, operation="approved_write_env_from_dropbox", component="env_writer", message=str(exc), failed=[action], evidence_paths=[str(evidence)], next_safe_step="Inspect logs/errors and verify paths/permissions.")
