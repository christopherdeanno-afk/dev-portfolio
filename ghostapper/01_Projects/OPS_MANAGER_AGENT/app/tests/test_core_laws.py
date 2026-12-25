from app.agent.tool_registry import TOOLS
from pathlib import Path

from app.core import ROOT
from app.tools.terminal import classify_command, _terminal_policy
from app.schemas.enums import RiskLevel

def test_no_unregistered_status():
    allowed={'ACTIVE','READ_ONLY','APPROVAL_REQUIRED','DISABLED_FOR_SAFETY','NOT_CONFIGURED','NOT_IMPLEMENTED','FAILED_SELF_TEST'}
    assert all(t.status in allowed for t in TOOLS.values())

def test_dangerous_terminal_classification():
    assert classify_command('rm -rf /tmp/x') == RiskLevel.DANGEROUS
    assert classify_command('git reset --hard HEAD') == RiskLevel.DANGEROUS

def test_readonly_terminal_classification():
    assert classify_command('pwd') == RiskLevel.READ_ONLY
    assert classify_command('git status --short') == RiskLevel.READ_ONLY

def test_not_implemented_visible():
    assert 'ssh_readonly_command' in TOOLS
    assert TOOLS['ssh_readonly_command'].status == 'APPROVAL_REQUIRED'

def test_state_changing_terminal_requires_real_approval():
    from app.tools.terminal import approved_terminal_command_runner
    touch_name = 'approval_test_file.txt'
    touched = ROOT / touch_name
    if touched.exists():
        touched.unlink()
    result = approved_terminal_command_runner(f'touch {touch_name}')
    if _terminal_policy().get('require_approval_for_state_changing', True):
        assert result.status.value == 'NEEDS_APPROVAL'
        assert result.not_attempted == [f'touch {touch_name}']
        assert result.evidence_paths
        assert not touched.exists()
    else:
        assert result.status.value == 'SUCCESS'
        assert touched.exists()
        touched.unlink()


def test_responses_api_client_path_is_present():
    from pathlib import Path
    text = Path('app/ai/openai_client.py').read_text(encoding='utf-8')
    assert 'client.responses.create' in text
    assert 'chat.completions.create' not in text
