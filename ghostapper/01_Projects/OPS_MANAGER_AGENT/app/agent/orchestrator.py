from __future__ import annotations
from app.core import MEMORY, now, append_memory
from app.agent.tool_registry import TOOLS
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus
from app.agent.retrieval import retrieve_sources, local_answer, classify_task
from app.ai.openai_client import run_openai_answer, openai_configured

def answer_capability_question(question: str) -> ToolResult:
    q = question.lower()
    rows = []
    for name, t in TOOLS.items():
        if name.lower() in q or any(part in q for part in name.lower().split("_")):
            rows.append(t)
    if not rows:
        rows = list(TOOLS.values())
    answer = "\n".join([f"- {t.name}: {t.status}. Source: {t.code_location}. Notes: {t.notes}" for t in rows[:80]])
    return ToolResult(
        status=ToolResultStatus.SUCCESS,
        operation="answer_capability_question",
        component="orchestrator",
        message="Answered from AGENT_TOOL_REGISTRY, not from guessing.",
        succeeded=["memory/AGENT_TOOL_REGISTRY.md"],
        data={"answer": answer},
        evidence_paths=[str(MEMORY / "AGENT_TOOL_REGISTRY.md")],
    )

def _contract(answer: str, confidence: str, source: str, last_verified: str, means: str, warnings: str, next_step: str, extra: dict | None = None) -> dict:
    out = {
        "answer": answer,
        "confidence": confidence,
        "source": source,
        "last_verified": last_verified,
        "what_this_means": means,
        "warnings": warnings,
        "next_safe_step": next_step,
    }
    if extra:
        out.update(extra)
    return out

def _secret_management_answer() -> dict:
    return _contract(
        answer=(
            "- Yes, it can manage credential locations and secret retrieval for the authenticated operator.\n"
            "- It can scan secret dropbox files and list variable names (without raw values).\n"
            "- It can reveal one requested secret value from allowed dropbox files.\n"
            "- It can write approved KEY=VALUE pairs into env files through an approval gate.\n"
            "- It can store account/login metadata in LIFE_OPS_CONTROL_PLANE.md via the Life Ops Intake flow.\n"
            "- It is not a full encrypted password-manager vault yet."
        ),
        confidence="high",
        source="app/tools/env_writer.py; app/main.py (/app/secrets, /api/secrets/*, /app/life-ops); memory/LIFE_OPS_CONTROL_PLANE.md",
        last_verified="latest running code and self-check artifacts",
        means="The app already supports practical secret-location tracking and authenticated retrieval workflows.",
        warnings="Raw secrets should remain in local secure env/dropbox files and must not be committed to GitHub.",
        next_step="Use /app/life-ops to record account metadata and /app/secrets for reveal/write-env workflows.",
    )

def answer_operational_question(question: str) -> dict:
    q = question.lower()
    if "what can you" in q or "capability" in q or "can you " in q or "implemented" in q:
        res = answer_capability_question(question)
        return _contract(
            answer=res.data.get("answer", ""),
            confidence="high",
            source="memory/AGENT_TOOL_REGISTRY.md; memory/AGENT_CAPABILITIES.md",
            last_verified="latest self-scan / self-check",
            means="This answer is based on the actual registry status, not a guess.",
            warnings="NOT_IMPLEMENTED means visible but not fake-working. NOT_CONFIGURED means code may exist but access/config is missing.",
            next_step="Run self-check if registry may be stale.",
        )

    secret_keywords = ["secret", "token", "password", "api key", "apikey", "login info", "credentials", "credential"]
    if any(k in q for k in secret_keywords):
        return _secret_management_answer()

    context, sources, details = retrieve_sources(question)
    task_type = classify_task(question)

    # Use OpenAI when configured; otherwise return local retrieval answer.
    if openai_configured() and context.strip():
        res = run_openai_answer(question, context, sources, task_type=task_type)
        if res.status == ToolResultStatus.SUCCESS:
            append_memory("LAST_ACTION_LOG.md", f"\n## {now()} SUCCESS\n\nAnswered operational question using OpenAI. Sources: {', '.join(sources[:8])}. Cost evidence: {res.evidence_paths}\n")
            return _contract(
                answer=res.data.get("answer", ""),
                confidence="medium-high, bounded by source quality",
                source=", ".join(sources) if sources else "none",
                last_verified="See source files and cost log; live verification only if explicitly performed.",
                means="OpenAI synthesized the answer from retrieved OPS_MANAGER_AGENT sources.",
                warnings="If sources are stale or contradictory, treat answer as a recovery lead, not live truth.",
                next_step="Run live verification for runtime facts or update the state file if the answer is correct.",
                extra={"model": res.data.get("model"), "estimated_cost_usd": res.data.get("estimated_cost_usd"), "source_details": details},
            )
        # Fall through to local answer if OpenAI fails.
        local = local_answer(question)
        local["warnings"] = f"OpenAI failed or was unavailable: {res.message}. Local retrieval fallback used. " + local.get("warnings", "")
        local["next_safe_step"] = res.next_safe_step or local.get("next_safe_step", "")
        return local

    return local_answer(question)
