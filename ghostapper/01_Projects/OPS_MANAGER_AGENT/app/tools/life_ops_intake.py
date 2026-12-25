from __future__ import annotations

import re
from datetime import date
from pathlib import Path

from app.core import MEMORY, ROOT, now, append_memory
from app.schemas.enums import ToolResultStatus
from app.schemas.results import ToolResult
from app.service_catalog import normalize_service_key, service_catalog, upsert_service

TABLE_COLUMNS = [
    "Service",
    "Primary login URL",
    "Username/email location",
    "Secret location",
    "State file",
    "Recovery playbook",
    "Last verified",
]

EXPLICIT_PATTERNS = {
    "service": re.compile(r"(?im)^\s*(?:service|platform|account)\s*:\s*(.+?)\s*$"),
    "login_url": re.compile(r"(?im)^\s*(?:login\s*url|portal\s*url|url)\s*:\s*(https?://\S+)\s*$"),
    "username_location": re.compile(r"(?im)^\s*(?:username|email|login)\s*location\s*:\s*(.+?)\s*$"),
    "secret_location": re.compile(r"(?im)^\s*(?:secret|token|password|api\s*key)\s*location\s*:\s*(.+?)\s*$"),
    "state_file": re.compile(r"(?im)^\s*(?:state\s*file|state)\s*:\s*(.+?\.md)\s*$"),
    "recovery_playbook": re.compile(r"(?im)^\s*(?:recovery\s*playbook|playbook)\s*:\s*(.+?\.md)\s*$"),
    "last_verified": re.compile(r"(?im)^\s*(?:last\s*verified|verified)\s*:\s*(\d{4}-\d{2}-\d{2})\s*$"),
}

URL_RE = re.compile(r"https?://[^\s\)\]\"']+")
DROPBOX_RE = re.compile(r"(?:human_secrets_dropbox/)?([a-z0-9_.-]+\.txt)", re.IGNORECASE)
STATE_RE = re.compile(r"(?:memory/)?([A-Za-z0-9_.-]+\.md)")
PLAYBOOK_RE = re.compile(r"(?:playbooks/)?([A-Za-z0-9_./-]+\.md)", re.IGNORECASE)
ISO_DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


def _safe_cell(text: str) -> str:
    value = (text or "").strip()
    return value.replace("|", "/") if value else "unknown"


def _normalize_state_file(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""
    name = raw.split("memory/")[-1]
    if not name.lower().endswith(".md"):
        return ""
    return name


def _normalize_playbook(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""
    if raw.startswith("playbooks/"):
        return raw
    if raw.lower().endswith(".md"):
        return f"playbooks/{raw}"
    return ""


def _extract_known_service(text: str) -> str:
    low = text.lower()
    for row in service_catalog():
        label = row.get("label", "")
        key = row.get("key", "")
        candidates = {label.lower(), key.lower(), key.replace("_", " ").lower()}
        for candidate in candidates:
            if candidate and candidate in low:
                return label or key.replace("_", " ").title()
    return ""


def parse_life_ops_note(note: str) -> dict[str, str]:
    parsed: dict[str, str] = {"raw_note": note.strip()}
    text = note or ""

    for field, pattern in EXPLICIT_PATTERNS.items():
        m = pattern.search(text)
        if m:
            parsed[field] = m.group(1).strip()

    if not parsed.get("login_url"):
        u = URL_RE.search(text)
        if u:
            parsed["login_url"] = u.group(0).strip()

    dropbox = DROPBOX_RE.search(text)
    if dropbox:
        parsed["dropbox_file"] = Path(dropbox.group(1)).name

    playbook = PLAYBOOK_RE.search(text)
    if playbook and not parsed.get("recovery_playbook"):
        parsed["recovery_playbook"] = playbook.group(1)

    states = [m.group(1) for m in STATE_RE.finditer(text)]
    if states and not parsed.get("state_file"):
        preferred = [s for s in states if "state" in s.lower() or "map" in s.lower()]
        parsed["state_file"] = preferred[0] if preferred else states[0]

    if not parsed.get("service"):
        explicit = EXPLICIT_PATTERNS["service"].search(text)
        if explicit:
            parsed["service"] = explicit.group(1).strip()

    if not parsed.get("service"):
        known = _extract_known_service(text)
        if known:
            parsed["service"] = known

    if not parsed.get("service") and parsed.get("dropbox_file"):
        parsed["service"] = Path(parsed["dropbox_file"]).stem.replace("_", " ").title()

    if not parsed.get("service") and parsed.get("state_file"):
        base = Path(parsed["state_file"]).stem
        for suffix in ("_STATE", "_MAP", "_SDK"):
            if base.upper().endswith(suffix):
                base = base[: -len(suffix)]
                break
        parsed["service"] = base.replace("_", " ").title()

    if not parsed.get("last_verified"):
        d = ISO_DATE_RE.search(text)
        if d:
            parsed["last_verified"] = d.group(1)

    if not parsed.get("last_verified"):
        parsed["last_verified"] = date.today().isoformat()

    if parsed.get("state_file"):
        parsed["state_file"] = _normalize_state_file(parsed["state_file"])
    if parsed.get("recovery_playbook"):
        parsed["recovery_playbook"] = _normalize_playbook(parsed["recovery_playbook"])

    if not parsed.get("secret_location") and parsed.get("dropbox_file"):
        parsed["secret_location"] = f"human_secrets_dropbox/{parsed['dropbox_file']}"

    if not parsed.get("username_location"):
        parsed["username_location"] = "memory/ACCOUNT_INDEX.md"

    return parsed


def _default_life_ops_file() -> str:
    today = date.today().isoformat()
    lines = [
        "# LIFE_OPS_CONTROL_PLANE",
        "",
        f"Last updated: {today}",
        "",
        "Purpose: one-page operational map for critical online services, access paths, secret locations, and recovery playbooks.",
        "",
        "| Service | Primary login URL | Username/email location | Secret location | State file | Recovery playbook | Last verified |",
        "|---|---|---|---|---|---|---|",
        "",
        "## Notes",
        "",
        "- Raw secrets are allowed on local secure machine and pod runtime env, but must stay out of GitHub.",
        "- Keep this file current whenever account URLs, credential locations, or owners change.",
        "",
    ]
    return "\n".join(lines)


def _read_life_ops_rows(path: Path) -> tuple[list[str], list[dict[str, str]], list[str]]:
    if not path.exists():
        path.write_text(_default_life_ops_file(), encoding="utf-8")
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()

    header_idx = -1
    for i, line in enumerate(lines):
        if line.strip().startswith("| Service |"):
            header_idx = i
            break

    notes_idx = -1
    for i, line in enumerate(lines):
        if line.strip().lower() == "## notes":
            notes_idx = i
            break

    if header_idx == -1:
        preface = lines[:]
        rows: list[dict[str, str]] = []
        notes = ["## Notes", "", "- Keep this file current whenever account URLs, credential locations, or owners change."]
        return preface, rows, notes

    table_start = header_idx + 2
    table_end = table_start
    while table_end < len(lines) and lines[table_end].strip().startswith("|"):
        table_end += 1

    raw_rows = lines[table_start:table_end]
    rows: list[dict[str, str]] = []
    for line in raw_rows:
        parts = [p.strip() for p in line.split("|")[1:-1]]
        if len(parts) < len(TABLE_COLUMNS):
            continue
        row = {col: parts[i] for i, col in enumerate(TABLE_COLUMNS)}
        rows.append(row)

    preface = lines[:header_idx]
    notes = lines[notes_idx:] if notes_idx != -1 else ["## Notes", "", "- Keep this file current whenever account URLs, credential locations, or owners change."]
    return preface, rows, notes


def _render_life_ops(preface: list[str], rows: list[dict[str, str]], notes: list[str]) -> str:
    today = date.today().isoformat()
    out = preface[:] if preface else ["# LIFE_OPS_CONTROL_PLANE"]
    if not out or not out[0].strip().startswith("# LIFE_OPS_CONTROL_PLANE"):
        out.insert(0, "# LIFE_OPS_CONTROL_PLANE")

    updated = False
    for i, line in enumerate(out):
        if line.lower().startswith("last updated:"):
            out[i] = f"Last updated: {today}"
            updated = True
            break
    if not updated:
        out.extend(["", f"Last updated: {today}"])

    if not any("Purpose:" in line for line in out):
        out.extend(["", "Purpose: one-page operational map for critical online services, access paths, secret locations, and recovery playbooks."])

    out.extend([
        "",
        "| Service | Primary login URL | Username/email location | Secret location | State file | Recovery playbook | Last verified |",
        "|---|---|---|---|---|---|---|",
    ])

    rows = sorted(rows, key=lambda x: x.get("Service", "").lower())
    for row in rows:
        values = [_safe_cell(row.get(col, "")) for col in TABLE_COLUMNS]
        out.append("| " + " | ".join(values) + " |")

    out.append("")
    if not notes:
        notes = ["## Notes", "", "- Keep this file current whenever account URLs, credential locations, or owners change."]
    out.extend(notes)
    if out and out[-1] != "":
        out.append("")
    return "\n".join(out)


def ingest_life_ops_note(note: str) -> ToolResult:
    if not (note or "").strip():
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="ingest_life_ops_note",
            component="life_ops_intake",
            message="Life Ops note is empty.",
            failed=["empty_note"],
            next_safe_step="Paste what changed in plain language and submit again.",
        )

    parsed = parse_life_ops_note(note)
    service_label = parsed.get("service", "").strip()
    if not service_label:
        return ToolResult(
            status=ToolResultStatus.WARNING,
            operation="ingest_life_ops_note",
            component="life_ops_intake",
            message="Could not infer the service name from the note.",
            failed=["service"],
            next_safe_step="Include a line like 'Service: My Service' in your note.",
            data={"parsed": parsed},
        )

    service_key = normalize_service_key(service_label)
    state_file = _normalize_state_file(parsed.get("state_file", ""))
    dropbox_file = Path(parsed.get("dropbox_file", "")).name if parsed.get("dropbox_file") else ""
    if not dropbox_file:
        secret_location = parsed.get("secret_location", "")
        maybe_dropbox = DROPBOX_RE.search(secret_location)
        if maybe_dropbox:
            dropbox_file = Path(maybe_dropbox.group(1)).name

    life_ops_path = MEMORY / "LIFE_OPS_CONTROL_PLANE.md"
    preface, rows, notes = _read_life_ops_rows(life_ops_path)

    new_row = {
        "Service": service_label,
        "Primary login URL": parsed.get("login_url", "unknown"),
        "Username/email location": parsed.get("username_location", "memory/ACCOUNT_INDEX.md"),
        "Secret location": parsed.get("secret_location", "unknown"),
        "State file": f"memory/{state_file}" if state_file else "unknown",
        "Recovery playbook": parsed.get("recovery_playbook", "unknown"),
        "Last verified": parsed.get("last_verified", date.today().isoformat()),
    }

    updated_existing = False
    for idx, row in enumerate(rows):
        if row.get("Service", "").strip().lower() == service_label.lower():
            merged = dict(row)
            for col, value in new_row.items():
                if value and value != "unknown":
                    merged[col] = value
            rows[idx] = merged
            updated_existing = True
            break

    if not updated_existing:
        rows.append(new_row)

    life_ops_text = _render_life_ops(preface, rows, notes)
    life_ops_path.write_text(life_ops_text, encoding="utf-8")

    catalog_row, catalog_path = upsert_service(
        label=service_label,
        key=service_key,
        state_file=state_file,
        state_reader_tool=f"{service_key}_state_reader" if state_file else "",
        dropbox_file=dropbox_file,
    )

    created_files: list[str] = []
    if state_file:
        state_path = MEMORY / state_file
        if not state_path.exists():
            state_path.write_text(
                f"# {state_file}\n\nCreated by life ops intake at {now()} from plain-language note.\n",
                encoding="utf-8",
            )
            created_files.append(str(state_path.relative_to(ROOT)))

    playbook_path = parsed.get("recovery_playbook", "")
    if playbook_path and playbook_path != "unknown":
        pb = (ROOT / playbook_path).resolve()
        if str(pb).startswith(str(ROOT)) and not pb.exists():
            pb.parent.mkdir(parents=True, exist_ok=True)
            pb.write_text(
                f"# {Path(playbook_path).name}\n\nCreated by life ops intake at {now()} from plain-language note.\n",
                encoding="utf-8",
            )
            created_files.append(str(pb.relative_to(ROOT)))

    append_memory(
        "LAST_ACTION_LOG.md",
        f"\n## {now()} SUCCESS\n\nLife ops intake updated memory/LIFE_OPS_CONTROL_PLANE.md for service {service_label}. Catalog: config/service_catalog.yaml\n",
    )

    succeeded = ["memory/LIFE_OPS_CONTROL_PLANE.md", "config/service_catalog.yaml"] + created_files
    evidence = [str(life_ops_path), str(catalog_path)]

    return ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation="ingest_life_ops_note",
        component="life_ops_intake",
        message="Life Ops note ingested. Service map and catalog were updated without manual config edits.",
        succeeded=succeeded,
        evidence_paths=evidence,
        data={"service": service_label, "catalog_row": catalog_row, "parsed": parsed},
        next_safe_step="Ask chat where this service lives, or use External State/Secrets to verify linked files.",
    )
