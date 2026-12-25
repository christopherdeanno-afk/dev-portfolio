from pathlib import Path
from app.agent.retrieval import local_answer, index_freshness_report
from app.agent.conflicts import detect_conflicts_from_blocks
from app.ai.vector_store import vector_store_status
from app.schemas.enums import ToolResultStatus
from app.core import MEMORY

def test_local_answer_uses_source_contract():
    MEMORY.mkdir(exist_ok=True)
    (MEMORY / "CURRENT_STATE.md").write_text("# CURRENT_STATE\n\nLast verified: test\n\nProduction backend URL: https://example.invalid\n", encoding="utf-8")
    ans = local_answer("Where is the production backend URL?")
    assert "answer" in ans
    assert "source" in ans
    assert ans["source"] != "none"
    assert "last_verified" in ans

def test_conflict_detection_writes_conflicts():
    result = detect_conflicts_from_blocks([
        {"source": "memory/A.md", "text": "Production backend URL: https://a.example"},
        {"source": "memory/B.md", "text": "Production backend URL: https://b.example"},
    ])
    assert result.status == ToolResultStatus.WARNING
    assert (MEMORY / "CONFLICTS.md").exists()
    assert "CONFLICT DETECTED" in (MEMORY / "CONFLICTS.md").read_text(encoding="utf-8")

def test_vector_store_status_not_configured_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = vector_store_status()
    assert result.status == ToolResultStatus.NOT_CONFIGURED

def test_index_freshness_report_shape():
    report = index_freshness_report()
    assert "status" in report
    assert "stale" in report or report["status"] == "FAILED"
