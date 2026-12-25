from fastapi.testclient import TestClient
from app.main import app
from app.database import init_db
from pathlib import Path
init_db()
client=TestClient(app)
def token():
    r=client.post("/api/auth/register", json={"email":"test@example.com","password":"Password123!"})
    if r.status_code==409:
        r=client.post("/api/auth/login", json={"email":"test@example.com","password":"Password123!"})
    return r.json()["token"]
def test_health(): assert client.get("/health").json()["status"]=="SUCCESS"
def test_self_check(): assert "checks" in client.get("/api/self-check").json()
def test_capabilities(): assert "CAPABILITY REGISTRY" in client.get("/api/capabilities").json()["markdown"]
def test_chat_missing_openai_not_configured():
    r=client.post("/api/chat", headers={"Authorization":"Bearer "+token()}, json={"conversation_id":"c1","user_message":"hello","recent_local_context":[]})
    assert r.status_code==503
    assert r.json()["status"]=="NOT_CONFIGURED"
def test_billing_not_configured():
    r=client.post("/api/billing/verify", headers={"Authorization":"Bearer "+token()}, json={"product_id":"x","purchase_token":"secret","package_name":"com.aichatbuddy.app","product_type":"subs"})
    assert r.json()["status"] in ("NOT_CONFIGURED","NOT_IMPLEMENTED")
def test_ad_not_configured():
    assert client.get("/api/ads/personal-banner").json()["status"] in ("NOT_CONFIGURED","FAILED_SELF_TEST","ACTIVE","DISABLED_FOR_SAFETY")
def test_cost_log_unknown_written():
    from app.cost_tracking import log_cost
    p=log_cost("rid","uh","model",{}, "unknown","/test","SUCCESS")
    assert p["input_tokens"]=="UNKNOWN"
def test_error_log_writes_file():
    from app.error_logging import append_error
    append_error("test","test","Authorization: Bearer secret password=abc")
    assert Path("../logs/errors").exists() or Path("logs/errors").exists()


def test_backend_does_not_persist_chat_messages_by_default():
    t = token()
    r = client.post("/api/chat", headers={"Authorization":"Bearer "+t}, json={"conversation_id":"privacy-v3","user_message":"private local only","recent_local_context":[]})
    assert r.status_code == 503
    msgs = client.get("/api/conversations/privacy-v3/messages", headers={"Authorization":"Bearer "+t})
    assert msgs.status_code == 200
    assert msgs.json() == []


def test_http_exception_shape_is_loud():
    r = client.get("/api/auth/me")
    assert r.status_code == 401
    body = r.json()
    assert body["status"] in ("BLOCKED", "FAILED")
    assert body["operation"] == "GET /api/auth/me"
    assert "next_step" in body

def test_context_sanitizer_limits_and_roles():
    from app.privacy import sanitize_context
    raw = [{"role":"system","content":"nope"}, {"role":"user","content":"x"*5000}, {"role":"assistant","content":"ok"}]
    safe = sanitize_context(raw)
    assert len(safe) == 2
    assert safe[0]["role"] == "user"
    assert len(safe[0]["content"]) == 4000

def test_android_v5_static_files_exist():
    base = Path(__file__).resolve().parents[3]
    required = [
        "android/app/src/main/java/com/aichatbuddy/app/privacy/LocalDataExport.kt",
        "android/app/src/main/java/com/aichatbuddy/app/privacy/PrivacyRepository.kt",
        "android/app/src/main/java/com/aichatbuddy/app/billing/BillingRepository.kt",
        "android/app/src/main/java/com/aichatbuddy/app/network/BackendApi.kt",
    ]
    for rel in required:
        assert (base / rel).exists(), rel


def test_v6_runtime_env_drop_zone_exists():
    from pathlib import Path
    base = Path(__file__).resolve().parents[3]
    assert (base / "runpod_env/backend.env.example").exists()
    assert (base / "scripts/pod_control.sh").exists()
    assert (base / "docs/UPWORK_HANDOFF_CHECKLIST.md").exists()
