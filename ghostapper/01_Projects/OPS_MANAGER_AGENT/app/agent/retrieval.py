from __future__ import annotations
import re, sqlite3, time
from pathlib import Path
from app.core import ROOT, MEMORY, db, now, append_memory
from app.agent.conflicts import detect_conflicts_from_blocks

SECRET_HINTS = re.compile(r"(?i)(secret|token|password|api[_-]?key|authorization|bearer)")
URL_RE = re.compile(r"https?://[^\s\)\]\"']+")

STATE_PRIORITY = [
    "CURRENT_STATE.md", "NEXT_ACTION.md", "LIFE_OPS_CONTROL_PLANE.md", "OPERATIONAL_ASSETS.md", "PROJECT_INDEX.md",
    "RUNPOD_STATE.md", "MODEL_TRAINING_STATE.md", "REMOTE_ACCESS_INDEX.md",
    "GIT_REALITY_MAP.md", "SECRET_LOCATIONS.md", "ENVIRONMENT_INDEX.md",
    "ACCOUNT_INDEX.md", "BILLING_STATE.md", "HUGGINGFACE_STATE.md",
    "ICEDRIVE_BACKUP_STATE.md", "ANDROID_APP_STATE.md", "CONFLICTS.md", "UNKNOWN_ITEMS.md",
    "AGENT_CAPABILITIES.md", "AGENT_TOOL_REGISTRY.md", "SELF_CHECK_REPORT.md",
    "LAST_ACTION_LOG.md", "SESSION_CLOSEOUTS.md"
]

LAST_VERIFIED_RE = re.compile(r"(?im)^\s*(last verified|verified)\s*:\s*(?P<value>.+?)\s*$")
LAST_UPDATED_RE = re.compile(r"(?im)^\s*(last updated|updated)\s*:\s*(?P<value>.+?)\s*$")

def _terms(question: str) -> list[str]:
    words = re.findall(r"[a-zA-Z0-9_./:-]{3,}", question.lower())
    stop = {"what","where","when","how","the","and","that","this","with","from","have","need","can","you","are","was","were","for"}
    return [w for w in words if w not in stop][:20]

def classify_task(question: str) -> str:
    q = question.lower()
    if "git" in q or "branch" in q or "commit" in q: return "git"
    if "runpod" in q or "pod" in q or "deploy" in q or "production" in q: return "operator"
    if "conflict" in q or "disagree" in q or "which is real" in q: return "conflict"
    if "architecture" in q or "design" in q: return "architecture"
    if "recover" in q or "lost" in q or "broken" in q: return "recovery"
    return "chat"

def _verification_status(text: str, path: Path) -> dict:
    lv = LAST_VERIFIED_RE.search(text)
    lu = LAST_UPDATED_RE.search(text)
    age_days = None
    try:
        age_days = round((time.time() - path.stat().st_mtime) / 86400, 2)
    except Exception:
        pass
    last_verified = lv.group("value").strip() if lv else "unknown"
    last_updated = lu.group("value").strip() if lu else "unknown"
    stale = "unknown"
    warnings = []
    if last_verified.lower() in {"unknown", "never", "", "n/a"}:
        stale = "unknown"
        warnings.append("No Last verified field found or value is unknown.")
    if age_days is not None and age_days > 14:
        stale = "possibly stale"
        warnings.append(f"File modified {age_days} days ago.")
    return {"last_verified": last_verified, "last_updated": last_updated, "stale": stale, "age_days": age_days, "warnings": warnings}

def _redact_if_needed(text: str, rel: str) -> str:
    if SECRET_HINTS.search(rel):
        return "[Secret-related source: raw values redacted. Use location/purpose only.]\n" + text[:1500]
    # redact obvious inline secrets even in non-secret-named files
    text = re.sub(r"(?i)(sk-[a-z0-9_\-]{12,}|sk-proj-[a-z0-9_\-]{20,}|ghp_[a-z0-9]{20,}|authorization:\s*bearer\s+\S+)", "[REDACTED_SECRET_LIKE_VALUE]", text)
    return text

def retrieve_sources(question: str, max_sources: int = 8) -> tuple[str, list[str], list[dict]]:
    terms = _terms(question)
    scored: list[tuple[int, Path, str, str]] = []  # score, path, text, origin

    def score_text(text: str, path: Path) -> int:
        low = text.lower()
        score = sum(low.count(t) for t in terms)
        name = path.name.lower()
        for t in terms:
            if t in name: score += 4
        if path.name in STATE_PRIORITY: score += 2
        return score

    for name in STATE_PRIORITY:
        p = MEMORY / name
        if p.exists():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            s = score_text(txt, p)
            if s > 0 or name in {"CURRENT_STATE.md", "NEXT_ACTION.md", "SELF_CHECK_REPORT.md"}:
                scored.append((s, p, txt, "visible_memory"))

    # Include indexed document snippets from SQLite if available.
    try:
        conn = db()
        rows = conn.execute("SELECT path, doc_type, size_bytes, indexed_at FROM documents ORDER BY indexed_at DESC LIMIT 500").fetchall()
        conn.close()
        for r in rows:
            p = Path(r["path"])
            if not p.exists() or not p.is_file(): continue
            cls = r["doc_type"] or ""
            if cls in {"metadata-only tracked", "never touch"}: continue
            if p.stat().st_size > 1_000_000: continue
            try:
                txt = p.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            s = score_text(txt, p)
            if s > 0:
                scored.append((s, p, txt, f"indexed_document:{cls}"))
    except Exception:
        pass

    scored.sort(key=lambda x: x[0], reverse=True)
    selected = scored[:max_sources]
    blocks = []
    sources = []
    details = []
    conflict_blocks = []
    for score, path, text, origin in selected:
        rel = str(path)
        if str(path).startswith(str(ROOT)):
            rel = str(path.relative_to(ROOT))
        sources.append(rel)
        lines = text.splitlines()
        hits = []
        for i, line in enumerate(lines):
            low = line.lower()
            if any(t in low for t in terms):
                hits.extend(lines[max(0, i-2): min(len(lines), i+5)])
                if len("\n".join(hits)) > 2500: break
        snippet = "\n".join(hits) if hits else text[:2500]
        snippet = _redact_if_needed(snippet, rel)
        ver = _verification_status(text, path)
        blocks.append(f"## Source: {rel}\nOrigin: {origin}\nScore: {score}\nLast verified: {ver['last_verified']}\nStaleness: {ver['stale']}\n\n{snippet[:3500]}")
        details.append({"source": rel, "score": score, "origin": origin, **ver})
        conflict_blocks.append({"source": rel, "text": text[:10000]})
    # Conservative conflict detection. It logs only obvious key/value disagreement and never chooses silently.
    try:
        conflict_result = detect_conflicts_from_blocks(conflict_blocks)
        if conflict_result.status.value == "WARNING":
            details.append({"source": "memory/CONFLICTS.md", "score": 0, "origin": "conflict_detector", "last_verified": "generated now", "stale": "current", "warnings": [conflict_result.message]})
    except Exception:
        # Retrieval must not fail because conflict detection failed; errors are handled elsewhere.
        pass
    return "\n\n---\n\n".join(blocks), sources, details

def local_answer(question: str) -> dict:
    context, sources, details = retrieve_sources(question)
    if not sources:
        return {
            "answer": "I could not find a reliable source in OPS_MANAGER_AGENT yet.",
            "confidence": "low",
            "source": "none",
            "last_verified": "unknown",
            "what_this_means": "This fact is not in the master record or has not been imported/indexed.",
            "warnings": "Do not trust guesses. Run the initial import scan or add/update state files.",
            "next_safe_step": "Use Import Scan or submit an update packet with the missing information.",
        }
    stale_warnings = []
    for d in details:
        stale_warnings.extend(d.get("warnings", []))
    last_verified_values = [d.get("last_verified", "unknown") for d in details[:5]]
    return {
        "answer": context[:5000],
        "confidence": "medium" if sources else "low",
        "source": ", ".join(sources[:5]),
        "last_verified": "; ".join(last_verified_values) if last_verified_values else "unknown",
        "what_this_means": "These are the best matching records from the visible master record and indexed files.",
        "warnings": " | ".join(stale_warnings[:5]) if stale_warnings else "No obvious staleness warning found, but live runtime facts should still be verified.",
        "next_safe_step": "Verify live state for runtime facts, then update OPS_MANAGER_AGENT if anything changed.",
        "source_details": details,
    }

def index_freshness_report() -> dict:
    try:
        conn = db()
        rows = conn.execute("SELECT path, indexed_at, doc_type FROM documents ORDER BY indexed_at DESC").fetchall()
        conn.close()
    except Exception as e:
        return {"status": "FAILED", "message": str(e), "stale": []}
    stale = []
    missing = []
    for r in rows:
        p = Path(r["path"])
        if not p.exists():
            missing.append(str(p))
            continue
        # Existing indexer stores indexed_at as current time, not mtime; this flags file changes after index.
        try:
            mtime = p.stat().st_mtime
            # Convert indexed_at loosely. If parse fails, mark unknown/stale.
            indexed = r["indexed_at"] or ""
            from datetime import datetime
            idx_ts = datetime.fromisoformat(indexed).timestamp()
            if mtime > idx_ts + 1:
                stale.append(str(p))
        except Exception:
            stale.append(str(p))
    return {"status": "SUCCESS", "document_count": len(rows), "stale": stale[:200], "missing": missing[:200]}
