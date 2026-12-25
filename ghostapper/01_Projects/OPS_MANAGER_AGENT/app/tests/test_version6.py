from pathlib import Path
from app.tools.terminal import classify_command, approved_terminal_command_runner
from app.schemas.enums import RiskLevel, ToolResultStatus
from app.tools.import_scan import scan_project_for_assets
from app.tools.truth_report import generate_truth_report
from app.core import ROOT, MEMORY


def test_version6_readonly_terminal_uses_transcript_and_succeeds():
    res = approved_terminal_command_runner("pwd", ".")
    assert res.status == ToolResultStatus.SUCCESS
    assert res.evidence_paths
    transcript = Path(res.evidence_paths[0])
    assert transcript.exists()
    assert "shell_false" in transcript.read_text()


def test_version6_chained_command_is_unknown_and_needs_approval():
    assert classify_command("pwd && ls") == RiskLevel.UNKNOWN
    res = approved_terminal_command_runner("pwd && ls", ".")
    assert res.status == ToolResultStatus.NEEDS_APPROVAL
    assert res.evidence_paths
    assert Path(res.evidence_paths[0]).exists()


def test_version6_import_scan_blocks_unallowed_path():
    res = scan_project_for_assets("/tmp")
    if Path("/tmp").resolve().is_relative_to(ROOT):
        assert res.status in {ToolResultStatus.SUCCESS, ToolResultStatus.WARNING}
    else:
        assert res.status == ToolResultStatus.BLOCKED
        assert "allowed_paths" in res.message or "allowed_paths" in res.next_safe_step


def test_version6_truth_report_generates_visible_files():
    res = generate_truth_report("pytest")
    assert res.status == ToolResultStatus.SUCCESS
    assert (MEMORY / "STARTUP_TRUTH_REPORT_VERSION_6.md").exists()
    assert any("truth_reports" in p for p in res.evidence_paths)
