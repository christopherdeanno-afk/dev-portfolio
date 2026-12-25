from pathlib import Path
from app.core import ROOT, MEMORY
from app.schemas.enums import ToolResultStatus
from app.tools.env_writer import parse_env_note, scan_secret_dropbox_variables, approved_write_env_from_dropbox, reveal_secret_from_dropbox
from app.tools.backups import make_visible_backup, restore_backup_report
from app.tools.git_tools import prepare_commit, prepare_push
from app.agent.tool_registry import TOOLS


def test_version7_env_parser_extracts_names_without_values():
    parsed = parse_env_note('OPENAI_API_KEY=sk-test-value\nBAD lowercase=no\nRUNPOD_TOKEN="abc"')
    assert sorted(parsed) == ['OPENAI_API_KEY', 'RUNPOD_TOKEN']


def test_version7_env_writer_is_registered_and_gated():
    assert TOOLS['approved_write_env_from_dropbox'].status == 'APPROVAL_REQUIRED'
    res = approved_write_env_from_dropbox('openai.txt', 'config/local_auth.env')
    assert res.status in {ToolResultStatus.NEEDS_APPROVAL, ToolResultStatus.NOT_CONFIGURED, ToolResultStatus.BLOCKED}
    assert res.not_attempted or res.status == ToolResultStatus.NOT_CONFIGURED


def test_version7_secret_scan_variable_names_only(tmp_path):
    box = ROOT / 'human_secrets_dropbox'
    box.mkdir(parents=True, exist_ok=True)
    f = box / 'openai.txt'
    old = f.read_text(encoding='utf-8') if f.exists() else ''
    f.write_text('OPENAI_API_KEY=sk-do-not-print-this-value\n', encoding='utf-8')
    try:
        res = scan_secret_dropbox_variables()
        assert res.status == ToolResultStatus.SUCCESS
        dumped = str(res.data)
        assert 'OPENAI_API_KEY' in dumped
        assert 'sk-do-not-print-this-value' not in dumped
    finally:
        f.write_text(old, encoding='utf-8')


def test_version7_reveal_secret_value_for_authenticated_operator_path():
    box = ROOT / 'human_secrets_dropbox'
    box.mkdir(parents=True, exist_ok=True)
    f = box / 'openai.txt'
    old = f.read_text(encoding='utf-8') if f.exists() else ''
    f.write_text('OPENAI_API_KEY=sk-test-value\n', encoding='utf-8')
    try:
        res = reveal_secret_from_dropbox('openai.txt', 'OPENAI_API_KEY')
        assert res.status == ToolResultStatus.SUCCESS
        assert res.data.get('value') == 'sk-test-value'
        assert 'OPENAI_API_KEY' in res.succeeded
    finally:
        f.write_text(old, encoding='utf-8')


def test_version7_restore_report_is_readonly():
    backup = make_visible_backup('pytest version7 restore report')
    assert backup.status == ToolResultStatus.SUCCESS
    backup_path = backup.data['backup_path']
    report = restore_backup_report(backup_path)
    assert report.status == ToolResultStatus.SUCCESS
    assert report.evidence_paths
    assert 'No files were changed' in report.message


def test_version7_git_prepare_tools_do_not_run_write_commands():
    assert TOOLS['prepare_commit'].status == 'READ_ONLY'
    assert TOOLS['prepare_push'].status == 'READ_ONLY'
