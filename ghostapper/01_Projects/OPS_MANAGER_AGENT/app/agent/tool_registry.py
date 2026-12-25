from __future__ import annotations
from app.schemas.results import ToolSpec
import os
from app.service_catalog import external_state_reader_tools

TOOLS: dict[str, ToolSpec] = {}

def register(name:str,status:str,safe:bool,approval:bool,location:str,notes:str=''):
    TOOLS[name]=ToolSpec(name=name,status=status,safe_by_default=safe,requires_approval=approval,code_location=location,notes=notes)

# ACTIVE / READ_ONLY implemented tools
register('list_files','READ_ONLY',True,False,'app/tools/filesystem.py','Lists allowed folders')
register('read_file','READ_ONLY',True,False,'app/tools/filesystem.py','Reads allowed files with secret redaction')
register('search_files','READ_ONLY',True,False,'app/tools/filesystem.py','Keyword search over allowed folders')
register('write_state_file','ACTIVE',True,False,'app/tools/state_files.py','Writes memory files')
register('append_action_log','ACTIVE',True,False,'app/tools/state_files.py','Appends LAST_ACTION_LOG.md')
register('update_next_action','ACTIVE',True,False,'app/tools/state_files.py','Updates NEXT_ACTION.md')
register('ingest_update_packet','ACTIVE',True,False,'app/tools/update_packets.py','Validates and processes update packets')
register('scan_project_for_assets','READ_ONLY',True,False,'app/tools/import_scan.py','Scans project without modifying it')
register('scan_gitignore_for_secret_safety','READ_ONLY',True,False,'app/tools/secrets.py','Checks required .gitignore entries')
register('index_file','ACTIVE',True,False,'app/indexing/indexer.py','Indexes metadata and safe text')
register('index_folder','ACTIVE',True,False,'app/indexing/indexer.py','Indexes folder metadata and safe text')
register('self_scan_agent_code','ACTIVE',True,False,'app/tools/self_check.py','Scans manager source and registry')
register('answer_capability_question','READ_ONLY',True,False,'app/agent/orchestrator.py','Answers from registry and capability files')
register('retrieve_sources','READ_ONLY',True,False,'app/agent/retrieval.py','Retrieves sourced context from memory files and indexed documents')
register('index_freshness_report','READ_ONLY',True,False,'app/agent/retrieval.py','Reports stale/missing indexed files')
register('detect_conflicts_from_blocks','READ_ONLY',True,False,'app/agent/conflicts.py','Detects obvious conflicting operational facts and writes CONFLICTS.md')
register('inspect_openai_sdk','READ_ONLY',True,False,'app/ai/sdk_layer.py','Offline OpenAI SDK readiness inspection; no network call and no raw secrets printed')
register('openai_live_api_test','APPROVAL_REQUIRED',False,True,'app/ai/sdk_layer.py','Tiny approved Responses API smoke test that spends API credits and logs cost')
register('embeddings_smoke_check','READ_ONLY',True,False,'app/ai/sdk_layer.py','Offline check that client.embeddings exists; no network call')
register('openai_operational_answer','ACTIVE' if os.environ.get('OPENAI_API_KEY') else 'NOT_CONFIGURED',True,False,'app/ai/openai_client.py','Uses OpenAI Responses API when OPENAI_API_KEY is configured; logs model routing and cost')
register('cost_tracking','ACTIVE',True,False,'app/ai/openai_client.py','Logs OpenAI token usage and estimated cost when OpenAI is used')
register('openai_vector_store_status','NOT_CONFIGURED' if not os.environ.get('OPENAI_API_KEY') else 'READ_ONLY',True,False,'app/ai/vector_store.py','Reports OpenAI vector store configuration/manifest status')
register('sync_memory_to_openai_vector_store','NOT_CONFIGURED' if not os.environ.get('OPENAI_API_KEY') else 'APPROVAL_REQUIRED',False,True,'app/ai/vector_store.py','Optional OpenAI vector store sync for safe memory/playbook files; local Markdown remains source of truth')
register('git_status_plain_english','READ_ONLY',True,False,'app/tools/git_tools.py','Read-only git status report')
register('git_log_summary','READ_ONLY',True,False,'app/tools/git_tools.py','Read-only git log summary')
register('git_remote_summary','READ_ONLY',True,False,'app/tools/git_tools.py','Read-only git remote summary')
register('prepare_commit','READ_ONLY',True,False,'app/tools/git_tools.py','Creates a commit plan report without running git add or commit')
register('prepare_push','READ_ONLY',True,False,'app/tools/git_tools.py','Creates a push plan report without running git push')
register('git_secret_scan','READ_ONLY',True,False,'app/tools/secrets.py','Scans for likely secret exposure')
register('scan_secret_dropbox_variables','READ_ONLY',True,False,'app/tools/env_writer.py','Scans human secret dropbox and reports variable names only')
register('reveal_secret_from_dropbox','READ_ONLY',True,False,'app/tools/env_writer.py','Returns one raw secret value for authenticated operator; does not write raw value to state files')
register('approved_write_env_from_dropbox','APPROVAL_REQUIRED',False,True,'app/tools/env_writer.py','Copies approved KEY=VALUE lines into env files without printing raw values')
register('ingest_life_ops_note','ACTIVE',True,False,'app/tools/life_ops_intake.py','Ingests plain-language life-ops notes and updates control-plane records and service catalog')
register('make_visible_backup','ACTIVE',True,False,'app/tools/backups.py','Exports visible backup without raw secrets by default')
register('restore_backup_report','READ_ONLY',True,False,'app/tools/backups.py','Reads backup manifest and creates restore report without changing files')
register('create_before_action_snapshot','ACTIVE',True,False,'app/tools/session_records.py','Writes mandatory pre-action snapshots before risky work')
register('write_session_closeout','ACTIVE',True,False,'app/tools/session_records.py','Writes closeout reports and updates NEXT_ACTION.md')
register('approval_gate','ACTIVE',True,False,'app/tools/approvals.py','Creates, approves, denies, expires, and validates exact-command approvals')
register('approved_terminal_command_runner','APPROVAL_REQUIRED',False,True,'app/tools/terminal.py','Runs local terminal commands only after risk classification and approval validation; always saves transcript')
register('check_app_health_url','READ_ONLY',True,False,'app/tools/health.py','Checks HTTP health URL')
register('generate_truth_report','ACTIVE',True,False,'app/tools/truth_report.py','Writes sourced truth report about current implementation/configuration status')

# Visible but not fake integrations
# State-file readers are real READ_ONLY tools. They do not claim live API control.
for name in external_state_reader_tools():
    register(name,'READ_ONLY',True,False,'app/tools/external_state.py','Reads the visible service state file; not a live API integration')
register('remote_target_lookup','READ_ONLY',True,False,'app/tools/external_state.py','Parses REMOTE_ACCESS_INDEX.md for exact approved targets; does not prove access')
register('remote_target_registry_status','READ_ONLY',True,False,'app/tools/remote.py','Lists parseable remote targets and marks registry NOT_CONFIGURED if empty')
register('ssh_readonly_command','APPROVAL_REQUIRED',False,True,'app/tools/remote.py','Runs SSH command only for parseable REMOTE_ACCESS_INDEX.md targets; blocked attempts save transcripts')
register('inspect_training_pod','APPROVAL_REQUIRED',False,True,'app/tools/remote.py','Runs a safe read-only inspection bundle against a recorded SSH target')

for name in ['read_remote_logs','prepare_safe_restart','approved_remote_command_runner','scheduled_indexing','scheduled_health_check','support_email_workflow']:
    register(name,'NOT_IMPLEMENTED',False,True,'not implemented','Visible registry entry only; no fake integration is exposed.')

def as_markdown()->str:
    rows=['# AGENT_TOOL_REGISTRY','','Last updated: generated by self-scan','','## Tools','','| Tool | Status | Safe by default? | Requires approval? | Code location | Notes |','|---|---|---:|---:|---|---|']
    for t in sorted(TOOLS.values(), key=lambda x:x.name):
        rows.append(f'| {t.name} | {t.status} | {"Yes" if t.safe_by_default else "No"} | {"Yes" if t.requires_approval else "No"} | {t.code_location} | {t.notes} |')
    return '\n'.join(rows)+'\n'
