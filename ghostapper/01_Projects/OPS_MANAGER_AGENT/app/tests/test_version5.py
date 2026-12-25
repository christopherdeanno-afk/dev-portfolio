from app.agent.tool_registry import TOOLS
from app.tools.session_records import create_before_action_snapshot, write_session_closeout
from app.tools.external_state import read_external_state, remote_target_lookup
from app.tools.remote import ssh_readonly_command
from app.schemas.enums import ToolResultStatus


def test_version5_ssh_is_real_but_gated():
    assert TOOLS['ssh_readonly_command'].status == 'APPROVAL_REQUIRED'
    assert TOOLS['inspect_training_pod'].status == 'APPROVAL_REQUIRED'


def test_version5_external_state_reader_has_sources():
    res = read_external_state('runpod_state_reader')
    assert res.status == ToolResultStatus.SUCCESS
    assert res.evidence_paths


def test_version5_remote_unknown_target_not_attempted():
    res = ssh_readonly_command('unrecorded-target-example', 'pwd')
    assert res.status in {ToolResultStatus.NOT_CONFIGURED, ToolResultStatus.BLOCKED}
    assert res.not_attempted


def test_version5_snapshots_and_closeouts_write_visible_records():
    snap = create_before_action_snapshot('pytest planned action', risk_level='READ_ONLY')
    assert snap.status == ToolResultStatus.SUCCESS
    close = write_session_closeout('pytest closeout', next_safe_action='pytest next safe action')
    assert close.status == ToolResultStatus.SUCCESS
