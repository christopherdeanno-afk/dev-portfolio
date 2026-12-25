from __future__ import annotations
import re, uuid, json
from pathlib import Path
from app.core import MEMORY, LOGS, ROOT, now, append_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

# Conservative key/value patterns for operational facts that frequently conflict.
KEY_VALUE_PATTERNS = [
    re.compile(r"(?im)^\s*(?P<key>(?:production\s+)?(?:backend|app|health|checkout|webhook|dashboard|support|runpod|pod|model|huggingface|google play|lemon squeezy|paypal)[\w\s/.-]{0,40}(?:url|id|path|endpoint|repo|folder)?)\s*[:=]\s*(?P<value>\S.+?)\s*$"),
    re.compile(r"(?im)^\s*\|\s*(?P<key>[^|]{3,80}(?:URL|Url|url|ID|Id|id|Endpoint|Path|Repo|Folder)[^|]{0,80})\s*\|\s*(?P<value>https?://[^|]+|[^|]{4,120})\s*\|"),
]

def _normalize_key(key: str) -> str:
    key = re.sub(r"\s+", " ", key.strip().lower())
    key = key.strip("|:- ")
    return key[:100]

def _normalize_value(value: str) -> str:
    value = value.strip().strip("`'\" ")
    # Do not preserve likely raw secrets in conflict reports.
    if re.search(r"(?i)(sk-|secret|token|password|bearer|api[_-]?key)", value):
        return "[REDACTED_SECRET_LIKE_VALUE]"
    return value[:300]

def extract_candidate_facts(text: str, source: str) -> list[dict]:
    facts: list[dict] = []
    for pat in KEY_VALUE_PATTERNS:
        for m in pat.finditer(text):
            key = _normalize_key(m.group("key"))
            value = _normalize_value(m.group("value"))
            if not key or not value:
                continue
            facts.append({"key": key, "value": value, "source": source})
    return facts

def detect_conflicts_from_blocks(blocks: list[dict]) -> ToolResult:
    """Detects obvious conflicts across retrieved/source blocks and writes CONFLICTS.md.

    This is deliberately conservative. It does not try to decide the winner silently.
    """
    grouped: dict[str, dict[str, set[str]]] = {}
    for b in blocks:
        for fact in extract_candidate_facts(b.get("text", ""), b.get("source", "unknown")):
            grouped.setdefault(fact["key"], {}).setdefault(fact["value"], set()).add(fact["source"])

    conflicts = {k: v for k, v in grouped.items() if len(v) > 1}
    if not conflicts:
        return ToolResult(
            status=ToolResultStatus.SUCCESS,
            operation="detect_conflicts_from_blocks",
            component="conflicts",
            message="No obvious key/value conflicts detected in retrieved sources.",
        )

    LOGS.joinpath("conflicts").mkdir(parents=True, exist_ok=True)
    conflict_id = uuid.uuid4().hex[:10]
    payload = {"timestamp": now(), "conflict_id": conflict_id, "conflicts": {k: {val: sorted(srcs) for val, srcs in vals.items()} for k, vals in conflicts.items()}}
    evidence = LOGS / "conflicts" / f"{now().replace(':','-')}_{conflict_id}.json"
    evidence.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    md = [f"\n## {now()} CONFLICT DETECTED `{conflict_id}`", "", f"Evidence: {evidence}", "", "The agent found conflicting operational facts. It must not silently choose one.", ""]
    for key, vals in conflicts.items():
        md += [f"### {key}", "", "| Value | Sources |", "|---|---|"]
        for val, srcs in vals.items():
            md.append(f"| `{val}` | {', '.join(sorted(srcs))} |")
        md += ["", "Likely current source: UNKNOWN until verified.", "Confidence: low/medium until live verification.", "Next safe reconciliation step: verify live/local current state and update the master record.", ""]
    append_memory("CONFLICTS.md", "\n".join(md))
    append_memory("LAST_ACTION_LOG.md", f"\n## {now()} WARNING\n\nConflict detection found {len(conflicts)} conflicting facts. Evidence: {evidence}\n")
    append_memory("NEXT_ACTION.md", f"\n## {now()} Verification needed\n\nA conflict was detected. Review `memory/CONFLICTS.md` and verify the live/local source before acting.\n")
    return ToolResult(
        status=ToolResultStatus.WARNING,
        operation="detect_conflicts_from_blocks",
        component="conflicts",
        message=f"Detected {len(conflicts)} conflicting operational fact groups.",
        evidence_paths=[str(evidence), "memory/CONFLICTS.md"],
        next_safe_step="Open memory/CONFLICTS.md, verify the live state, then reconcile the master record.",
        data=payload,
    )
