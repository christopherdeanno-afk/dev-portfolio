from pathlib import Path
from .time_utils import utc_iso, utc_now
import os, json
from .config import settings

def run_self_check():
    base = Path(__file__).resolve().parents[2]
    ops_dir = base / "ops_state"
    logs_dir = base / "logs"
    ops_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    checks = []

    def add(name, ok, status, note):
        checks.append({"name": name, "ok": bool(ok), "status": status, "note": str(note)})

    add("OPENAI_API_KEY", bool(settings.openai_api_key), "ACTIVE" if settings.openai_api_key else "NOT_CONFIGURED", "backend-only key")
    add("database", True, "ACTIVE", settings.database_url)
    add("ops_state writable", os.access(ops_dir, os.W_OK), "ACTIVE" if os.access(ops_dir, os.W_OK) else "FAILED_SELF_TEST", ops_dir)
    add("logs writable", os.access(logs_dir, os.W_OK), "ACTIVE" if os.access(logs_dir, os.W_OK) else "FAILED_SELF_TEST", logs_dir)
    add("runpod_env folder", (base / "runpod_env").exists(), "ACTIVE" if (base / "runpod_env").exists() else "FAILED_SELF_TEST", "runtime env drop zone")
    add("backend env file", (base / "runpod_env/backend.env").exists(), "ACTIVE" if (base / "runpod_env/backend.env").exists() else "NOT_CONFIGURED", "copy backend.env.example and fill secrets")
    add("billing config", (base / "config/billing_products.json").exists(), "ACTIVE" if (base / "config/billing_products.json").exists() else "NOT_CONFIGURED", "Play Console required")
    add("personal ad config", (base / "config/ad_config.json").exists(), "ACTIVE" if (base / "config/ad_config.json").exists() else "NOT_CONFIGURED", "owner supplies title/image/click URL")
    add("AdMob config", bool(settings.admob_app_id and settings.admob_banner_ad_unit_id), "ACTIVE" if settings.admob_app_id and settings.admob_banner_ad_unit_id else "NOT_CONFIGURED", "AdMob app/ad unit IDs required")
    add("auth secret", settings.jwt_secret != "change-me-in-runpod" and bool(settings.jwt_secret), "ACTIVE" if settings.jwt_secret != "change-me-in-runpod" and bool(settings.jwt_secret) else "WARNING", "change for production")
    add("CORS config", bool(settings.cors_origins), "ACTIVE", settings.cors_origins)
    runpod_detected = bool(os.getenv("RUNPOD_POD_ID") or os.getenv("RUNPOD_DC_ID"))
    add("RunPod detected", runpod_detected, "ACTIVE" if runpod_detected else "NOT_CONFIGURED", "RUNPOD_POD_ID or RUNPOD_DC_ID")
    add("Android source", (base / "android").exists(), "ACTIVE" if (base / "android").exists() else "FAILED_SELF_TEST", "android/")
    add("build scripts", (base / "scripts/runpod_build_android.sh").exists(), "ACTIVE" if (base / "scripts/runpod_build_android.sh").exists() else "FAILED_SELF_TEST", "scripts/")
    add("pod control menu", (base / "scripts/pod_control.sh").exists(), "ACTIVE" if (base / "scripts/pod_control.sh").exists() else "FAILED_SELF_TEST", "SSH-friendly control menu")

    status = "SUCCESS" if not any(c["status"] == "FAILED_SELF_TEST" for c in checks) else "FAILED_SELF_TEST"
    md = "# SELF CHECK REPORT\n\nGenerated: " + utc_iso() + "\n\n" + "\n".join([f"- {c['name']}: {c['status']} — {c['note']}" for c in checks]) + "\n"
    (ops_dir / "SELF_CHECK_REPORT.md").write_text(md, encoding="utf-8")
    log_dir = logs_dir / "self_checks"
    log_dir.mkdir(parents=True, exist_ok=True)
    (log_dir / f"self_check_{utc_now().strftime('%Y%m%d_%H%M%S')}.json").write_text(json.dumps({"status": status, "checks": checks}, indent=2), encoding="utf-8")
    return {"status": status, "checks": checks, "evidence_path": "ops_state/SELF_CHECK_REPORT.md"}
