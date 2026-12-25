import json
from pathlib import Path
from .time_utils import utc_iso, utc_now
from .privacy import redact_text

def redact(s: str) -> str:
    return redact_text(str(s))

def append_error(operation: str, component: str, message: str, extra: dict | None = None):
    base = Path(__file__).resolve().parents[2]
    ops = base / "ops_state"
    logs = base / "logs/errors"
    logs.mkdir(parents=True, exist_ok=True)
    payload = {
        "timestamp": utc_iso(),
        "operation": operation,
        "component": component,
        "message": redact(message),
        "extra": json.loads(redact_text(json.dumps(extra or {}, default=str))),
    }
    for p in [ops / "ERROR_LOG.md", logs / f"error_{utc_now().strftime('%Y%m%d')}.jsonl"]:
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    return payload
