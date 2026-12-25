import json
from pathlib import Path
from .time_utils import utc_iso

def log_cost(request_id, user_hash, model_used, usage, subscription_tier, route, status):
    base = Path(__file__).resolve().parents[2]
    logs = base / "logs/cost"
    logs.mkdir(parents=True, exist_ok=True)
    payload = {
        "timestamp": utc_iso(),
        "request_id": request_id,
        "user_hash": user_hash,
        "model_used": model_used,
        "input_tokens": usage.get("input_tokens", usage.get("prompt_tokens", "UNKNOWN")) if usage else "UNKNOWN",
        "output_tokens": usage.get("output_tokens", usage.get("completion_tokens", "UNKNOWN")) if usage else "UNKNOWN",
        "estimated_cost": "UNKNOWN",
        "subscription_tier": subscription_tier,
        "route": route,
        "status": status,
    }
    (logs / "cost_usage.jsonl").open("a", encoding="utf-8").write(json.dumps(payload) + "\n")
    md = base / "ops_state/COST_USAGE.md"
    with md.open("a", encoding="utf-8") as f:
        f.write(f"- {payload['timestamp']} request={request_id} model={model_used} input={payload['input_tokens']} output={payload['output_tokens']} cost=UNKNOWN status={status}\n")
    return payload
