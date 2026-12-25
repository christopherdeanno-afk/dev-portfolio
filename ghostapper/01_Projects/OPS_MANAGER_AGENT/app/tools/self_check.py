from __future__ import annotations
import os, sqlite3
from app.core import ROOT, MEMORY, LOGS, SQLITE, now, write_memory, append_memory, init_db, db
from app.agent.tool_registry import TOOLS, as_markdown
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

REQUIRED_MEMORY = [
    'CURRENT_STATE.md','PROJECT_INDEX.md','ACCOUNT_INDEX.md','ENVIRONMENT_INDEX.md','SECRET_LOCATIONS.md',
    'OPERATIONAL_ASSETS.md','GIT_REALITY_MAP.md','RUNPOD_STATE.md','REMOTE_ACCESS_INDEX.md','MODEL_TRAINING_STATE.md',
    'PORKBUN_DNS_STATE.md','GOOGLE_WORKSPACE_EMAIL_STATE.md','GOOGLE_PLAY_STATE.md','BILLING_STATE.md','HUGGINGFACE_STATE.md',
    'ICEDRIVE_BACKUP_STATE.md','ANDROID_APP_STATE.md','AGENT_HOSTING_STATE.md','AGENT_CAPABILITIES.md','AGENT_TOOL_REGISTRY.md',
    'AGENT_CODE_INDEX.md','AGENT_LIMITATIONS.md','AGENT_CHANGELOG.md','TERMINAL_SESSIONS.md','SELF_CHECK_REPORT.md','CONFLICTS.md',
    'UNKNOWN_ITEMS.md','COST_USAGE.md','SESSION_CLOSEOUTS.md','BEFORE_ACTION_SNAPSHOTS.md','ERROR_LOG.md','LAST_ACTION_LOG.md','NEXT_ACTION.md','DO_NOT_TOUCH.md','DECISIONS.md','OPENAI_SDK_STATE.md',
    'LIFE_OPS_CONTROL_PLANE.md'
]
REQUIRED_DIRS = ['memory','playbooks','update_packets/inbox','update_packets/processed','update_packets/rejected','human_secrets_dropbox','indexes','sqlite','backups/visible_backups','backups/exports','logs/self_checks','logs/errors','logs/terminal_transcripts','logs/tool_runs','logs/closeouts','logs/cost','logs/pre_action_snapshots','logs/conflicts','logs/vector_store','config','logs/remote','logs/import_scans','logs/truth_reports']
REQUIRED_GITIGNORE = ['.env','.env.*','!.env.example','human_secrets_dropbox/','config/local_auth.env','*.pem','*.key','*.token']
REQUIRED_ROUTES = ['/app/chat','/app/life-ops','/app/lost-mode','/app/state','/app/update-packet','/app/indexing','/app/openai-sdk','/app/secrets','/app/operator','/app/approvals','/app/capabilities','/app/self-checks','/app/conflicts','/app/costs','/app/errors','/app/import-scan','/app/backups','/app/session-closeouts','/app/before-action-snapshots','/app/external-state','/app/remote-ssh']


def self_scan_agent_code() -> ToolResult:
    rows = ['# AGENT_CODE_INDEX','',f'Last updated: {now()}','','## Python files','','| Path | Size |','|---|---:|']
    for p in sorted((ROOT/'app').rglob('*.py')):
        rows.append(f'| {p.relative_to(ROOT)} | {p.stat().st_size} |')
    rows += ['','## UI Templates','','| Path | Size |','|---|---:|']
    for p in sorted((ROOT/'app/ui/templates').glob('*.html')):
        rows.append(f'| {p.relative_to(ROOT)} | {p.stat().st_size} |')
    write_memory('AGENT_CODE_INDEX.md','\n'.join(rows)+'\n')
    write_memory('AGENT_TOOL_REGISTRY.md',as_markdown())
    caps=['# AGENT_CAPABILITIES','',f'Last updated: {now()}','','| Capability | Status | Source |','|---|---|---|']
    for t in sorted(TOOLS.values(), key=lambda x:x.name):
        caps.append(f'| {t.name} | {t.status} | {t.code_location} |')
    write_memory('AGENT_CAPABILITIES.md','\n'.join(caps)+'\n')
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='self_scan_agent_code',component='self_check',message='Self-scanned source code and refreshed registry/capability files.',succeeded=['AGENT_CODE_INDEX.md','AGENT_TOOL_REGISTRY.md','AGENT_CAPABILITIES.md'])


def _check_sqlite_tables(passed: list[str], failed: list[str]) -> None:
    required = {'projects','documents','chunks','operational_assets','update_packets','tool_runs','terminal_sessions','approvals'}
    try:
        conn = db(); rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall(); conn.close()
        existing = {r['name'] for r in rows}
        missing = sorted(required-existing)
        if missing:
            failed.append(f'SQLite missing tables: {missing}')
        else:
            passed.append('SQLite required tables exist')
    except Exception as e:
        failed.append(f'SQLite table inspection failed: {e}')


def _check_routes(passed: list[str], failed: list[str]) -> None:
    try:
        main_text = (ROOT/'app/main.py').read_text(encoding='utf-8')
        missing = [r for r in REQUIRED_ROUTES if r not in main_text]
        if missing:
            failed.append(f'UI route homes missing from app/main.py: {missing}')
        else:
            passed.append('Every required UI module route has a visible route home')
    except Exception as e:
        failed.append(f'Route check failed: {e}')


def _check_tool_registry_truth(passed: list[str], failed: list[str], warnings: list[str]) -> None:
    bad_active = []
    for t in TOOLS.values():
        if t.status in {'ACTIVE','READ_ONLY','APPROVAL_REQUIRED'}:
            if t.code_location == 'not implemented':
                bad_active.append(t.name)
                continue
            code_path = ROOT / t.code_location
            if not code_path.exists():
                bad_active.append(f'{t.name} -> missing {t.code_location}')
    if bad_active:
        failed.append(f'Active/read-only/approval tools without code evidence: {bad_active}')
    else:
        passed.append('No active tool is registered without code evidence')
    not_impl = [t.name for t in TOOLS.values() if t.status == 'NOT_IMPLEMENTED']
    if not_impl:
        warnings.append(f'Visible NOT_IMPLEMENTED tools: {len(not_impl)}')


def run_self_check(trigger: str = 'manual') -> ToolResult:
    passed: list[str] = []
    failed: list[str] = []
    warnings: list[str] = []
    try:
        init_db(); passed.append('SQLite opens correctly')
        _check_sqlite_tables(passed, failed)
    except Exception as e:
        failed.append(f'SQLite failed: {e}')
    for d in REQUIRED_DIRS:
        p = ROOT/d
        if p.exists() and p.is_dir():
            passed.append(f'{d}/ exists')
        else:
            failed.append(f'{d}/ missing'); p.mkdir(parents=True, exist_ok=True)
    for f in REQUIRED_MEMORY:
        p = MEMORY/f
        if p.exists():
            passed.append(f'memory/{f} exists')
        else:
            failed.append(f'memory/{f} missing')
            p.write_text(f'# {f}\n\nCreated by self-check at {now()} because it was missing.\n',encoding='utf-8')
    gi = ROOT/'.gitignore'
    if gi.exists():
        gitignore = gi.read_text(encoding='utf-8')
        missing_rules = [x for x in REQUIRED_GITIGNORE if x not in gitignore]
        if missing_rules:
            failed.append(f'.gitignore missing required secret safety rules: {missing_rules}')
        else:
            passed.append('.gitignore secret safety rules present')
    else:
        failed.append('.gitignore missing')
    if os.environ.get('SESSION_SECRET') and os.environ.get('SESSION_SECRET') != 'dev-session-secret-change-me':
        passed.append('SESSION_SECRET appears configured')
    else:
        warnings.append('SESSION_SECRET missing or using development fallback')
    try:
        from app.ai.sdk_layer import inspect_openai_sdk
        sdk_result = inspect_openai_sdk()
        sdk_data = sdk_result.data or {}
        if sdk_data.get('openai_api_key_present'):
            passed.append('OPENAI_API_KEY present from environment or config/local_auth.env')
        else:
            warnings.append('OPENAI_API_KEY missing or not loaded; OpenAI Responses API calls and vector sync will be NOT_CONFIGURED')
        if sdk_data.get('has_responses') and sdk_data.get('has_embeddings'):
            passed.append('OpenAI SDK Responses and Embeddings surfaces present')
        else:
            failed.append('OpenAI SDK missing required Responses or Embeddings surface')
    except Exception as e:
        failed.append(f'OpenAI SDK inspection failed: {e}')
    _check_routes(passed, failed)
    _check_tool_registry_truth(passed, failed, warnings)
    sr = self_scan_agent_code()
    if sr.status == ToolResultStatus.SUCCESS:
        passed.append('Tool registry and code index refreshed')
    else:
        failed.append('Self-scan failed')
    status = 'SUCCESS' if not failed else 'FAILED_SELF_TEST'
    report = ['# SELF_CHECK_REPORT','',f'Timestamp: {now()}',f'Trigger: {trigger}','',f'Overall status: {status}','','## Passed checks']+[f'- {x}' for x in passed]+['','## Failed checks']+[f'- {x}' for x in failed]+['','## Warnings']+[f'- {x}' for x in warnings]+['','## Capabilities changed','- Registry refreshed from app.agent.tool_registry.TOOLS.','','## Log paths',f'- memory/SELF_CHECK_REPORT.md',f'- memory/LAST_ACTION_LOG.md',f'- logs/self_checks/','', '## Next safe diagnostic step','Fix failed checks first. If only warnings exist, import the first project folder or configure OpenAI/API secrets.']
    write_memory('SELF_CHECK_REPORT.md','\n'.join(report)+'\n')
    LOGS.joinpath('self_checks').mkdir(parents=True, exist_ok=True)
    log_path = LOGS/'self_checks'/f"{now().replace(':','-')}_{trigger}.md"
    log_path.write_text('\n'.join(report)+'\n', encoding='utf-8')
    append_memory('LAST_ACTION_LOG.md',f'\n## {now()} {status}\n\nSelf-check trigger: {trigger}. Passed: {len(passed)} Failed: {len(failed)} Warnings: {len(warnings)} Evidence: {log_path}')
    return ToolResult(status=ToolResultStatus.SUCCESS if not failed else ToolResultStatus.FAILED_SELF_TEST,operation='run_self_check',component='self_check',message=f'Self-check complete. Passed {len(passed)}, failed {len(failed)}, warnings {len(warnings)}.',succeeded=passed,failed=failed,evidence_paths=[str(MEMORY/'SELF_CHECK_REPORT.md'), str(log_path)],next_safe_step='Fix failed checks or import first project folder.')
