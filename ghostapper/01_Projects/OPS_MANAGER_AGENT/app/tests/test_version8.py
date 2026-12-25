from pathlib import Path

from app.core import MEMORY
from app.schemas.enums import ToolResultStatus
from app.tools.remote import (
    find_remote_target,
    list_remote_targets,
    remote_target_registry_status,
    ssh_readonly_command,
)
from app.agent.tool_registry import TOOLS


def test_version8_remote_registry_parses_table_and_lookup():
    path = MEMORY / "REMOTE_ACCESS_INDEX.md"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    path.write_text(
        """# REMOTE_ACCESS_INDEX

| Name | SSH Target | Port | Environment | Access Level | Status | Credential Location | Notes |
|---|---|---:|---|---|---|---|---|
| training-test | root@example.invalid | 2222 | TRAINING | READ_ONLY | ACTIVE | memory/SECRET_LOCATIONS.md | pytest |
""",
        encoding="utf-8",
    )
    try:
        targets = list_remote_targets()
        assert any(t.name == "training-test" and t.ssh_target == "root@example.invalid" and t.port == 2222 for t in targets)
        assert find_remote_target("training-test") is not None
        status = remote_target_registry_status()
        assert status.status == ToolResultStatus.SUCCESS
        assert status.data["targets"]
    finally:
        path.write_text(old, encoding="utf-8")


def test_version8_remote_unregistered_target_blocks_and_transcripts():
    res = ssh_readonly_command("root@not-recorded.invalid", "pwd")
    assert res.status == ToolResultStatus.NOT_CONFIGURED
    assert res.evidence_paths
    assert Path(res.evidence_paths[0]).exists()
    assert "blocked before execution" in Path(res.evidence_paths[0]).read_text(encoding="utf-8")


def test_version8_remote_registry_tool_visible():
    assert "remote_target_registry_status" in TOOLS
    assert TOOLS["remote_target_registry_status"].status == "READ_ONLY"
