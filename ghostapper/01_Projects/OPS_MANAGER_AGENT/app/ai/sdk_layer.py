from __future__ import annotations

import importlib.metadata
import json
import os
import uuid
from pathlib import Path
from typing import Any

from app.core import ROOT, LOGS, MEMORY, now, append_memory, log_error
from app.schemas.enums import ToolResultStatus, RiskLevel
from app.schemas.results import ToolResult
from app.tools.approvals import validate_approval
from app.ai.openai_client import choose_model, _usage_dict, _estimate_cost, log_cost

LOCAL_AUTH_ENV = ROOT / "config" / "local_auth.env"
SDK_REPORT = MEMORY / "OPENAI_SDK_STATE.md"
LIVE_TEST_ACTION = "OPENAI_LIVE_API_TEST"


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value
    return values


def load_openai_env_from_local_auth(overwrite: bool = False) -> dict[str, bool]:
    """Load OpenAI-related config from config/local_auth.env without printing secrets."""
    loaded: dict[str, bool] = {}
    for key, value in _parse_env_file(LOCAL_AUTH_ENV).items():
        if key.startswith("OPENAI_") or key in {"OPS_MANAGER_OPENAI_LIVE_TEST_ENABLED"}:
            if overwrite or key not in os.environ:
                os.environ[key] = value
                loaded[key] = True
            else:
                loaded[key] = False
    return loaded


def get_openai_api_key() -> str | None:
    load_openai_env_from_local_auth(overwrite=False)
    value = os.environ.get("OPENAI_API_KEY")
    if value and value.strip():
        return value.strip()
    return None


def get_openai_client():
    api_key = get_openai_api_key()
    if not api_key:
        return None
    from openai import OpenAI
    return OpenAI(api_key=api_key)


def _sdk_version() -> str:
    try:
        return importlib.metadata.version("openai")
    except importlib.metadata.PackageNotFoundError:
        return "NOT_INSTALLED"


def _has_attr(obj: Any, attr: str) -> bool:
    try:
        return hasattr(obj, attr)
    except Exception:
        return False


def inspect_openai_sdk() -> ToolResult:
    """Offline SDK inspection. Does not call the network and never prints raw API keys."""
    loaded = load_openai_env_from_local_auth(overwrite=False)
    version = _sdk_version()
    report: dict[str, Any] = {
        "timestamp": now(),
        "openai_package_version": version,
        "local_auth_env_exists": LOCAL_AUTH_ENV.exists(),
        "loaded_openai_keys_from_local_auth": sorted(loaded.keys()),
        "openai_api_key_present": bool(get_openai_api_key()),
        "raw_secret_values_printed": False,
        "client_constructed": False,
        "has_responses": False,
        "has_embeddings": False,
        "has_vector_stores": False,
        "has_files": False,
        "errors": [],
    }
    if version == "NOT_INSTALLED":
        result = ToolResult(
            status=ToolResultStatus.NOT_CONFIGURED,
            operation="inspect_openai_sdk",
            component="sdk_layer",
            message="The openai Python package is not installed.",
            failed=["openai package import"],
            next_safe_step="Install requirements.txt, then run self-check again.",
            data=report,
        )
        _write_sdk_report(result)
        return result
    try:
        from openai import OpenAI
        api_key = get_openai_api_key() or "sk-offline-inspection-placeholder"
        client = OpenAI(api_key=api_key)
        report["client_constructed"] = True
        report["has_responses"] = _has_attr(client, "responses")
        report["has_embeddings"] = _has_attr(client, "embeddings")
        report["has_vector_stores"] = _has_attr(client, "vector_stores") or (_has_attr(client, "beta") and _has_attr(client.beta, "vector_stores"))
        report["has_files"] = _has_attr(client, "files")
    except Exception as e:
        report["errors"].append(str(e))
    required_missing = [name for name in ["has_responses", "has_embeddings"] if not report.get(name)]
    optional_missing = [name for name in ["has_vector_stores", "has_files"] if not report.get(name)]
    if report["client_constructed"] and not required_missing:
        status = ToolResultStatus.SUCCESS if report["openai_api_key_present"] else ToolResultStatus.NOT_CONFIGURED
        message = "OpenAI SDK imports and required Responses/Embeddings client surfaces are present."
        if not report["openai_api_key_present"]:
            message += " OPENAI_API_KEY is not configured yet, so live calls remain NOT_CONFIGURED."
        result = ToolResult(
            status=status,
            operation="inspect_openai_sdk",
            component="sdk_layer",
            message=message,
            succeeded=["OpenAI client constructed", "client.responses present", "client.embeddings present"],
            failed=required_missing,
            not_attempted=["No network call was made"],
            evidence_paths=[str(SDK_REPORT)],
            next_safe_step="Drop OPENAI_API_KEY into config/local_auth.env or environment, then run the approved live API test.",
            data={**report, "optional_missing": optional_missing},
        )
    else:
        result = ToolResult(
            status=ToolResultStatus.FAILED_SELF_TEST,
            operation="inspect_openai_sdk",
            component="sdk_layer",
            message="OpenAI SDK is installed, but the required client surfaces are missing or client construction failed.",
            succeeded=[x for x in ["openai package installed"] if version != "NOT_INSTALLED"],
            failed=required_missing or report["errors"] or ["OpenAI client construction"],
            not_attempted=["No network call was made"],
            evidence_paths=[str(SDK_REPORT)],
            next_safe_step="Upgrade the openai Python SDK from requirements.txt and rerun self-check.",
            data=report,
        )
    _write_sdk_report(result)
    return result


def _write_sdk_report(result: ToolResult) -> None:
    data = result.data or {}
    lines = [
        "# OPENAI_SDK_STATE",
        "",
        f"Last updated: {now()}",
        "",
        f"Overall status: {result.status}",
        f"Message: {result.message}",
        "",
        "## SDK Inspection",
        "",
        f"OpenAI package version: {data.get('openai_package_version', 'unknown')}",
        f"config/local_auth.env exists: {data.get('local_auth_env_exists', False)}",
        f"OPENAI_API_KEY present: {data.get('openai_api_key_present', False)}",
        f"Raw secret values printed: {data.get('raw_secret_values_printed', False)}",
        f"Client constructed: {data.get('client_constructed', False)}",
        f"client.responses present: {data.get('has_responses', False)}",
        f"client.embeddings present: {data.get('has_embeddings', False)}",
        f"client.vector_stores present: {data.get('has_vector_stores', False)}",
        f"client.files present: {data.get('has_files', False)}",
        "",
        "## Notes",
        "",
        "- This inspection does not make a network call.",
        "- Raw API keys and secret values are never printed into this file.",
        "- Live testing requires explicit approval and writes a cost log.",
        "",
        "## Next safe step",
        "",
        result.next_safe_step or "Configure OPENAI_API_KEY and rerun self-check.",
    ]
    SDK_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def live_openai_api_test(approval_id: str | None = None, model: str | None = None) -> ToolResult:
    """Tiny approved live test. It uses the Responses API and logs usage/cost."""
    api_key = get_openai_api_key()
    if not api_key:
        return ToolResult(
            status=ToolResultStatus.NOT_CONFIGURED,
            operation="live_openai_api_test",
            component="sdk_layer",
            message="OPENAI_API_KEY is not configured. Live OpenAI test was not attempted.",
            not_attempted=["OpenAI network call"],
            next_safe_step="Put OPENAI_API_KEY in config/local_auth.env or the environment, then rerun SDK inspection.",
        )
    exact_action = LIVE_TEST_ACTION if not model else f"{LIVE_TEST_ACTION}:{model}"
    approval = validate_approval(approval_id, exact_action, RiskLevel.STATE_CHANGING)
    if approval.status != ToolResultStatus.SUCCESS:
        approval.message = "Live OpenAI API test requires explicit approval because it spends API credits. " + approval.message
        return approval
    try:
        client = get_openai_client()
        if client is None:
            return ToolResult(status=ToolResultStatus.NOT_CONFIGURED, operation="live_openai_api_test", component="sdk_layer", message="OpenAI client could not be created because OPENAI_API_KEY is missing.")
        selected_model = model or os.environ.get("OPENAI_LIGHT_MODEL") or os.environ.get("OPENAI_MODEL") or "gpt-4o-mini"
        prompt = (
            "Reply with exactly this JSON object and nothing else: "
            '{"ops_manager_openai_live_test":"ok"}'
        )
        resp = client.responses.create(
            model=selected_model,
            instructions="You are a live SDK smoke test. Return only the requested JSON object.",
            input=prompt,
            temperature=0,
            max_output_tokens=32,
        )
        text = getattr(resp, "output_text", "") or ""
        usage = _usage_dict(resp)
        estimated_cost = _estimate_cost(selected_model, usage)
        cost_path = log_cost("live_api_test", selected_model, usage, estimated_cost, "approved tiny SDK smoke test")
        LOGS.joinpath("openai_sdk").mkdir(parents=True, exist_ok=True)
        evidence = LOGS / "openai_sdk" / f"{now().replace(':','-')}_{uuid.uuid4().hex[:8]}_live_test.json"
        evidence.write_text(json.dumps({
            "timestamp": now(),
            "model": selected_model,
            "output_text": text,
            "usage": usage,
            "estimated_cost_usd": estimated_cost,
            "raw_secret_values_printed": False,
        }, indent=2), encoding="utf-8")
        append_memory("LAST_ACTION_LOG.md", f"\n## {now()} SUCCESS\n\nApproved OpenAI live SDK test completed. Model: {selected_model}. Evidence: {evidence}. Cost log: {cost_path}\n")
        inspect_openai_sdk()
        return ToolResult(
            status=ToolResultStatus.SUCCESS,
            operation="live_openai_api_test",
            component="sdk_layer",
            message="Approved OpenAI Responses API live test succeeded and cost was logged.",
            succeeded=["client.responses.create", "cost log written", "SDK state refreshed"],
            evidence_paths=[str(evidence), str(cost_path), str(SDK_REPORT)],
            next_safe_step="Use /app/chat for source-grounded answers, or sync the optional vector store if you approve the cost.",
            data={"model": selected_model, "output_text": text, "usage": usage, "estimated_cost_usd": estimated_cost},
        )
    except Exception as e:
        evidence = log_error("sdk_layer", "live_openai_api_test", str(e), {"model": model})
        return ToolResult(
            status=ToolResultStatus.FAILED,
            operation="live_openai_api_test",
            component="sdk_layer",
            message=f"OpenAI live SDK test failed: {e}",
            failed=["client.responses.create"],
            evidence_paths=[str(evidence)],
            next_safe_step="Check OPENAI_API_KEY, model name, network access, and installed openai SDK version.",
        )


def embeddings_smoke_check() -> ToolResult:
    """Offline capability check for embeddings endpoint surface. No network call."""
    inspection = inspect_openai_sdk()
    has_embeddings = bool((inspection.data or {}).get("has_embeddings"))
    if not has_embeddings:
        return ToolResult(
            status=ToolResultStatus.FAILED_SELF_TEST,
            operation="embeddings_smoke_check",
            component="sdk_layer",
            message="OpenAI SDK client.embeddings surface is missing.",
            failed=["client.embeddings"],
            evidence_paths=[str(SDK_REPORT)],
            next_safe_step="Upgrade the openai SDK and rerun self-check.",
        )
    return ToolResult(
        status=ToolResultStatus.SUCCESS if get_openai_api_key() else ToolResultStatus.NOT_CONFIGURED,
        operation="embeddings_smoke_check",
        component="sdk_layer",
        message="OpenAI embeddings client surface is present. Live embedding calls require OPENAI_API_KEY.",
        succeeded=["client.embeddings present"],
        not_attempted=["No network embedding call was made"],
        evidence_paths=[str(SDK_REPORT)],
        next_safe_step="Configure OPENAI_API_KEY, then use indexing/vector sync only after confirming cost.",
    )
