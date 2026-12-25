from app.ai.sdk_layer import inspect_openai_sdk, load_openai_env_from_local_auth, LIVE_TEST_ACTION
from app.agent.tool_registry import TOOLS
from app.tools.self_check import REQUIRED_MEMORY, REQUIRED_ROUTES
from app.schemas.enums import ToolResultStatus


def test_openai_sdk_tools_registered():
    assert 'inspect_openai_sdk' in TOOLS
    assert 'openai_live_api_test' in TOOLS
    assert 'embeddings_smoke_check' in TOOLS
    assert TOOLS['openai_live_api_test'].status == 'APPROVAL_REQUIRED'


def test_openai_sdk_memory_file_required():
    assert 'OPENAI_SDK_STATE.md' in REQUIRED_MEMORY


def test_openai_sdk_route_required():
    assert '/app/openai-sdk' in REQUIRED_ROUTES


def test_offline_sdk_inspection_never_prints_raw_secrets():
    result = inspect_openai_sdk()
    assert result.status in {ToolResultStatus.SUCCESS, ToolResultStatus.NOT_CONFIGURED, ToolResultStatus.FAILED_SELF_TEST}
    assert result.data.get('raw_secret_values_printed') is False
    serialized = result.model_dump_json()
    assert 'sk-' not in serialized


def test_live_test_approval_action_constant():
    assert LIVE_TEST_ACTION == 'OPENAI_LIVE_API_TEST'
