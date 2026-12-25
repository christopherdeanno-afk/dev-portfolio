from __future__ import annotations
import os, json, uuid, datetime as dt
from typing import Any
from app.core import ROOT, LOGS, MEMORY, now, append_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

# Conservative editable estimate table. Used only for visibility; provider billing is source of truth.
MODEL_COST_PER_1M = {
    "gpt-4o": {"input": 5.00, "output": 15.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4.1": {"input": 2.00, "output": 8.00},
    "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
    "gpt-5.5": {"input": 0.00, "output": 0.00},
}

HIGH_STAKES_KEYWORDS = [
    "production", "prod", "runpod", "deploy", "deployment", "git", "branch",
    "conflict", "reconcile", "rollback", "restart", "billing", "payment",
    "secret", "token", "key", "model training", "checkpoint", "failure",
]


def _load_openai_env_from_local_auth() -> None:
    path = ROOT / "config" / "local_auth.env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key.startswith("OPENAI_") and key not in os.environ:
            os.environ[key] = value

def openai_configured() -> bool:
    _load_openai_env_from_local_auth()
    return bool(os.environ.get("OPENAI_API_KEY"))

def choose_model(task_type: str, question: str = "") -> tuple[str, str]:
    q = (question or "").lower()
    high = task_type in {"operator", "recovery", "conflict", "architecture", "git", "deployment"} or any(k in q for k in HIGH_STAKES_KEYWORDS)
    if high:
        return os.environ.get("OPENAI_STRONG_MODEL", os.environ.get("OPENAI_MODEL", "gpt-4o")), "strong model: high-impact operational task"
    return os.environ.get("OPENAI_LIGHT_MODEL", "gpt-4o-mini"), "light model: lookup/formatting/routine question"

def _usage_dict(resp: Any) -> dict[str, int]:
    usage = getattr(resp, "usage", None)
    if not usage:
        return {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    # OpenAI SDK objects vary by endpoint/version. Handle common names.
    input_tokens = getattr(usage, "prompt_tokens", None) or getattr(usage, "input_tokens", None) or 0
    output_tokens = getattr(usage, "completion_tokens", None) or getattr(usage, "output_tokens", None) or 0
    total = getattr(usage, "total_tokens", None) or input_tokens + output_tokens
    return {"input_tokens": int(input_tokens), "output_tokens": int(output_tokens), "total_tokens": int(total)}

def _estimate_cost(model: str, usage: dict[str, int]) -> float:
    row = MODEL_COST_PER_1M.get(model, MODEL_COST_PER_1M.get(model.split("-202")[0], {"input": 0.0, "output": 0.0}))
    return round((usage["input_tokens"] / 1_000_000) * row["input"] + (usage["output_tokens"] / 1_000_000) * row["output"], 6)

def log_cost(task_type: str, model: str, usage: dict[str, int], estimated_cost: float, reason: str) -> Path:
    LOGS.joinpath("cost").mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": now(),
        "task_type": task_type,
        "model": model,
        "input_tokens": usage["input_tokens"],
        "output_tokens": usage["output_tokens"],
        "total_tokens": usage["total_tokens"],
        "estimated_cost_usd": estimated_cost,
        "routing_reason": reason,
    }
    path = LOGS / "cost" / f"{now().replace(':','-')}_{uuid.uuid4().hex[:8]}.json"
    path.write_text(json.dumps(entry, indent=2), encoding="utf-8")
    append_memory("COST_USAGE.md", (
        f"\n## {entry['timestamp']} OpenAI usage\n\n"
        f"Task type: {task_type}\nModel: {model}\nInput tokens: {usage['input_tokens']}\n"
        f"Output tokens: {usage['output_tokens']}\nEstimated cost USD: {estimated_cost}\n"
        f"Routing reason: {reason}\nEvidence: {path}\n"
    ))
    return path

def run_openai_answer(question: str, context: str, sources: list[str], task_type: str = "chat") -> ToolResult:
    if not openai_configured():
        return ToolResult(
            status=ToolResultStatus.NOT_CONFIGURED,
            operation="run_openai_answer",
            component="openai_client",
            message="OPENAI_API_KEY is not configured. Answer was not sent to OpenAI.",
            not_attempted=["OpenAI chat call"],
            next_safe_step="Put OPENAI_API_KEY in the environment or config/local_auth.env, then run self-check.",
        )
    try:
        from openai import OpenAI
        _load_openai_env_from_local_auth()
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        model, reason = choose_model(task_type, question)
        system = (
            "You are OPS_MANAGER_AGENT. Answer from provided sources only. "
            "Follow this exact contract: Answer, Confidence, Source, Last verified, What this means, Warnings, Next safe step. "
            "If the sources are stale, missing, or contradictory, say so. Do not invent facts. "
            "Do not print raw secrets. If a secret is relevant, cite its location only."
        )
        user = f"Question:\n{question}\n\nSources available:\n{json.dumps(sources, indent=2)}\n\nContext:\n{context[:60000]}"
        # Primary path: Responses API. This is the current platform-native path for text generation.
        # The input is deliberately source-bound so the model does not invent operational facts.
        request_kwargs = {
            "model": model,
            "instructions": system,
            "input": user,
        }
        # Some reasoning models reject temperature; keep the request maximally compatible.
        if os.environ.get("OPENAI_INCLUDE_TEMPERATURE", "0") == "1":
            request_kwargs["temperature"] = 0.1
        resp = client.responses.create(**request_kwargs)
        text = getattr(resp, "output_text", "") or ""
        if not text:
            # SDK compatibility fallback for different response object shapes.
            output = getattr(resp, "output", []) or []
            parts: list[str] = []
            for item in output:
                contents = getattr(item, "content", None)
                if isinstance(item, dict):
                    contents = item.get("content", [])
                for content in contents or []:
                    t = getattr(content, "text", None)
                    if isinstance(content, dict):
                        t = content.get("text") or content.get("output_text")
                    if t:
                        parts.append(str(t))
            text = "\n".join(parts)
        usage = _usage_dict(resp)
        cost = _estimate_cost(model, usage)
        cost_path = log_cost(task_type, model, usage, cost, reason)
        return ToolResult(
            status=ToolResultStatus.SUCCESS,
            operation="run_openai_answer",
            component="openai_client",
            message="OpenAI Responses API answer generated and cost logged.",
            succeeded=["OpenAI Responses API call"],
            evidence_paths=[str(cost_path)],
            data={"answer": text, "model": model, "usage": usage, "estimated_cost_usd": cost, "routing_reason": reason, "api": "responses"},
        )
    except Exception as e:
        from app.core import log_error
        evidence = log_error("openai_client", "run_openai_answer", str(e), {"question": question[:500], "sources": sources})
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="run_openai_answer",
            component="openai_client",
            message=f"OpenAI call failed: {e}",
            failed=["OpenAI Responses API call"],
            evidence_paths=[str(evidence)],
            next_safe_step="Check OPENAI_API_KEY, model names, network, and logs/errors.",
        )
