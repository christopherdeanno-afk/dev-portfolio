from __future__ import annotations
from pathlib import Path
import os
from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse, PlainTextResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from app.core import ROOT, MEMORY, ensure_dirs, init_db, read_memory
from app.auth.security import load_env_file, verify_password
load_env_file(ROOT/'config/local_auth.env')
from app.tools.self_check import run_self_check
from app.agent.orchestrator import answer_operational_question, answer_capability_question
from app.tools.update_packets import ingest_update_packet
from app.tools.import_scan import scan_project_for_assets
from app.tools.secrets import scan_gitignore_for_secret_safety, git_secret_scan, scan_secret_dropbox
from app.tools.env_writer import scan_secret_dropbox_variables, approved_write_env_from_dropbox, reveal_secret_from_dropbox
from app.tools.life_ops_intake import ingest_life_ops_note
from app.tools.git_tools import git_status_plain_english, git_log_summary, git_remote_summary, prepare_commit, prepare_push
from app.tools.terminal import approved_terminal_command_runner, classify_command
from app.tools.approvals import list_approvals, approve_request, deny_request
from app.tools.backups import make_visible_backup, restore_backup_report
from app.tools.health import check_app_health_url
from app.indexing.indexer import index_folder
from app.agent.retrieval import index_freshness_report
from app.ai.vector_store import sync_memory_to_openai_vector_store, vector_store_status
from app.agent.tool_registry import TOOLS
from app.tools.session_records import create_before_action_snapshot, write_session_closeout
from app.tools.external_state import read_external_state, remote_target_lookup
from app.tools.remote import ssh_readonly_command, inspect_training_pod, remote_target_registry_status
from app.tools.state_files import write_state_file
from app.tools.truth_report import generate_truth_report
from app.ai.sdk_layer import inspect_openai_sdk, live_openai_api_test
from app.service_catalog import external_state_reader_tools, dropbox_service_files

ensure_dirs(); init_db()
app=FastAPI(title='OPS_MANAGER_AGENT')
app.add_middleware(SessionMiddleware, secret_key=os.environ.get('SESSION_SECRET','dev-session-secret-change-me'))
app.mount('/static', StaticFiles(directory=str(ROOT/'app/ui/static')), name='static')
templates=Jinja2Templates(directory=str(ROOT/'app/ui/templates'))
startup_result=None

@app.on_event('startup')
def startup():
    global startup_result
    startup_result=run_self_check('startup')

def _truthy_env(name: str, default: str='1') -> bool:
    raw = os.environ.get(name, default).strip().lower()
    return raw not in {'0', 'false', 'no', 'off'}

def _is_localhost_client(request: Request) -> bool:
    host = request.client.host if request.client else ''
    return host in {'127.0.0.1', '::1', 'localhost'}

def authed(request:Request)->bool:
    if bool(request.session.get('auth')):
        return True
    # Usability mode: if user is connected through localhost/tunnel, auto-auth.
    if _truthy_env('OPS_MANAGER_TRUST_LOCALHOST', '1') and _is_localhost_client(request):
        request.session['auth'] = True
        return True
    return False
def require_auth(request:Request):
    if not authed(request): return RedirectResponse('/login',status_code=303)


def _external_tool_options() -> list[str]:
    return external_state_reader_tools()


def _dropbox_file_options() -> list[str]:
    files = dropbox_service_files()
    return files

@app.get('/health')
def health(): return {'status':'ok','app':'OPS_MANAGER_AGENT'}

@app.get('/',response_class=HTMLResponse)
def root(request:Request):
    if not authed(request): return RedirectResponse('/login',status_code=303)
    return RedirectResponse('/app/chat',status_code=303)

@app.get('/login',response_class=HTMLResponse)
def login_get(request:Request):
    if authed(request):
        return RedirectResponse('/app/chat',status_code=303)
    return templates.TemplateResponse('login.html',{'request':request,'error':''})
@app.post('/login')
def login_post(request:Request, username:str=Form(...), password:str=Form(...)):
    expected=os.environ.get('OPS_MANAGER_USERNAME','admin'); hashed=os.environ.get('OPS_MANAGER_PASSWORD_HASH','')
    if username==expected and verify_password(password, hashed):
        request.session['auth']=True; return RedirectResponse('/app/chat',status_code=303)
    return templates.TemplateResponse('login.html',{'request':request,'error':'Login failed. Check config/local_auth.env.'},status_code=401)
@app.post('/logout')
def logout(request:Request): request.session.clear(); return RedirectResponse('/login',status_code=303)

@app.get('/app/chat',response_class=HTMLResponse)
def chat(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('chat.html',{'request':request,'answer':None,'question':''})
@app.post('/app/chat',response_class=HTMLResponse)
def chat_post(request:Request, question:str=Form(...)):
    r=require_auth(request)
    if r: return r
    ans=answer_operational_question(question)
    return templates.TemplateResponse('chat.html',{'request':request,'answer':ans,'question':question})

@app.get('/app/life-ops', response_class=HTMLResponse)
def life_ops_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('life_ops_intake.html', {'request':request, 'result':None, 'note':''})

@app.post('/app/life-ops', response_class=HTMLResponse)
def life_ops_post(request:Request, note:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result = ingest_life_ops_note(note)
    return templates.TemplateResponse('life_ops_intake.html', {'request':request, 'result':result, 'note':note})

@app.get('/app/lost-mode',response_class=HTMLResponse)
def lost_mode(request:Request):
    r=require_auth(request)
    if r: return r
    questions=['Where is my app?','What changed last?','What is broken?','What is the next safe step?','Where is the Lemon Squeezy checkout button?','Can you SSH into RunPod yet?','What can you actually do right now?']
    return templates.TemplateResponse('lost.html',{'request':request,'questions':questions})

@app.get('/app/state',response_class=HTMLResponse)
def state(request:Request, file:str='CURRENT_STATE.md'):
    r=require_auth(request)
    if r: return r
    files=sorted([p.name for p in MEMORY.glob('*.md')])
    if file not in files: file='CURRENT_STATE.md'
    content=(MEMORY/file).read_text(encoding='utf-8')
    return templates.TemplateResponse('state.html',{'request':request,'files':files,'selected':file,'content':content})



@app.post('/app/state/save',response_class=HTMLResponse)
def state_save(request:Request, file:str=Form(...), content:str=Form(...)):
    r=require_auth(request)
    if r: return r
    files=sorted([p.name for p in MEMORY.glob('*.md')])
    if file not in files:
        return templates.TemplateResponse('state.html',{'request':request,'files':files,'selected':'CURRENT_STATE.md','content':read_memory('CURRENT_STATE.md'),'error':'Blocked: only existing memory/*.md files can be edited here.'},status_code=400)
    result=write_state_file(file, content)
    files=sorted([p.name for p in MEMORY.glob('*.md')])
    return templates.TemplateResponse('state.html',{'request':request,'files':files,'selected':file,'content':(MEMORY/file).read_text(encoding='utf-8'),'result':result})

@app.get('/app/assets',response_class=HTMLResponse)
def assets(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Operational Assets','content':read_memory('OPERATIONAL_ASSETS.md')})

@app.get('/app/update-packet',response_class=HTMLResponse)
def update_packet_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('update_packet.html',{'request':request,'result':None})
@app.post('/app/update-packet',response_class=HTMLResponse)
def update_packet_post(request:Request, packet:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result=ingest_update_packet(packet)
    return templates.TemplateResponse('update_packet.html',{'request':request,'result':result})

@app.get('/app/import-scan',response_class=HTMLResponse)
def import_scan_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('form_result.html',{'request':request,'title':'Initial Import / Scan','field':'Project folder path','action':'/app/import-scan','result':None})
@app.post('/app/import-scan',response_class=HTMLResponse)
def import_scan_post(request:Request, value:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result=scan_project_for_assets(value)
    return templates.TemplateResponse('form_result.html',{'request':request,'title':'Initial Import / Scan','field':'Project folder path','action':'/app/import-scan','result':result})

@app.get('/app/indexing',response_class=HTMLResponse)
def indexing_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('form_result.html',{'request':request,'title':'Index Folder','field':'Folder path','action':'/app/indexing','result':None})
@app.post('/app/indexing',response_class=HTMLResponse)
def indexing_post(request:Request, value:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result=index_folder(value)
    return templates.TemplateResponse('form_result.html',{'request':request,'title':'Index Folder','field':'Folder path','action':'/app/indexing','result':result})


@app.get('/app/index-freshness')
def index_freshness(request:Request):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return index_freshness_report()



@app.get('/app/openai-sdk', response_class=HTMLResponse)
def openai_sdk_get(request:Request):
    r=require_auth(request)
    if r: return r
    result=inspect_openai_sdk()
    content=(MEMORY/'OPENAI_SDK_STATE.md').read_text(encoding='utf-8') if (MEMORY/'OPENAI_SDK_STATE.md').exists() else ''
    return templates.TemplateResponse('openai_sdk.html',{'request':request,'result':result,'content':content})

@app.post('/app/openai-sdk/inspect', response_class=HTMLResponse)
def openai_sdk_inspect(request:Request):
    r=require_auth(request)
    if r: return r
    result=inspect_openai_sdk()
    content=(MEMORY/'OPENAI_SDK_STATE.md').read_text(encoding='utf-8') if (MEMORY/'OPENAI_SDK_STATE.md').exists() else ''
    return templates.TemplateResponse('openai_sdk.html',{'request':request,'result':result,'content':content})

@app.post('/app/openai-sdk/live-test', response_class=HTMLResponse)
def openai_sdk_live_test(request:Request, approval_id:str=Form(''), model:str=Form('')):
    r=require_auth(request)
    if r: return r
    result=live_openai_api_test(approval_id or None, model or None)
    content=(MEMORY/'OPENAI_SDK_STATE.md').read_text(encoding='utf-8') if (MEMORY/'OPENAI_SDK_STATE.md').exists() else ''
    return templates.TemplateResponse('openai_sdk.html',{'request':request,'result':result,'content':content})

@app.get('/api/openai-sdk/inspect')
def api_openai_sdk_inspect(request:Request):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return inspect_openai_sdk().model_dump()

@app.post('/api/openai-sdk/live-test')
def api_openai_sdk_live_test(request:Request, approval_id:str=Form(''), model:str=Form('')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return live_openai_api_test(approval_id or None, model or None).model_dump()

@app.get('/app/vector-store')
def vector_store_page(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('form_result.html',{'request':request,'title':'OpenAI Vector Store Status','field':'Store name','action':'/app/vector-store/sync','result':vector_store_status()})

@app.post('/app/vector-store/sync',response_class=HTMLResponse)
def vector_store_sync(request:Request, value:str=Form('OPS_MANAGER_AGENT_MEMORY')):
    r=require_auth(request)
    if r: return r
    result=sync_memory_to_openai_vector_store(value or 'OPS_MANAGER_AGENT_MEMORY')
    return templates.TemplateResponse('form_result.html',{'request':request,'title':'OpenAI Vector Store Status','field':'Store name','action':'/app/vector-store/sync','result':result})

@app.get('/app/operator',response_class=HTMLResponse)
def operator_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('operator.html',{'request':request,'result':None,'risk':None})
@app.post('/app/operator',response_class=HTMLResponse)
def operator_post(request:Request, command:str=Form(...), cwd:str=Form('.'), approval_id:str=Form('')):
    r=require_auth(request)
    if r: return r
    result=approved_terminal_command_runner(command,cwd,approval_id or None)
    return templates.TemplateResponse('operator.html',{'request':request,'result':result,'risk':classify_command(command)})


@app.get('/app/approvals',response_class=HTMLResponse)
def approvals_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('approvals.html',{'request':request,'approvals':list_approvals(),'result':None})

@app.post('/app/approvals/approve',response_class=HTMLResponse)
def approvals_approve(request:Request, approval_id:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result=approve_request(approval_id)
    return templates.TemplateResponse('approvals.html',{'request':request,'approvals':list_approvals(),'result':result})

@app.post('/app/approvals/deny',response_class=HTMLResponse)
def approvals_deny(request:Request, approval_id:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result=deny_request(approval_id)
    return templates.TemplateResponse('approvals.html',{'request':request,'approvals':list_approvals(),'result':result})

@app.get('/app/capabilities',response_class=HTMLResponse)
def capabilities(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('capabilities.html',{'request':request,'tools':TOOLS.values(),'content':read_memory('AGENT_CAPABILITIES.md')})

@app.get('/app/self-checks',response_class=HTMLResponse)
def selfchecks(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Self Checks','content':read_memory('SELF_CHECK_REPORT.md')})
@app.post('/app/self-checks/run')
def run_selfchecks(request:Request):
    r=require_auth(request)
    if r: return r
    run_self_check('manual-ui')
    return RedirectResponse('/app/self-checks',status_code=303)


@app.get('/app/truth-report', response_class=HTMLResponse)
def truth_report_get(request:Request):
    r=require_auth(request)
    if r: return r
    # Generate on view so it is current and visible.
    generate_truth_report('ui-view')
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Truth Report','content':read_memory('STARTUP_TRUTH_REPORT_VERSION_9.md') if (MEMORY/'STARTUP_TRUTH_REPORT_VERSION_9.md').exists() else read_memory('STARTUP_TRUTH_REPORT_VERSION_8.md')})

@app.post('/api/truth-report')
def api_truth_report(request:Request):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return generate_truth_report('api').model_dump()

@app.get('/app/conflicts',response_class=HTMLResponse)
def conflicts(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Conflicts','content':read_memory('CONFLICTS.md')})
@app.get('/app/costs',response_class=HTMLResponse)
def costs(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Costs','content':read_memory('COST_USAGE.md')})
@app.get('/app/errors',response_class=HTMLResponse)
def errors(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Errors','content':read_memory('ERROR_LOG.md')})
@app.get('/app/session-closeouts',response_class=HTMLResponse)
def closeouts(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('plain.html',{'request':request,'title':'Session Closeouts','content':read_memory('SESSION_CLOSEOUTS.md')})



@app.get('/app/before-action-snapshots',response_class=HTMLResponse)
def snapshots_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('snapshot.html',{'request':request,'result':None})

@app.post('/app/before-action-snapshots',response_class=HTMLResponse)
def snapshots_post(request:Request, planned_action:str=Form(...), risk_level:str=Form('UNKNOWN'), files_likely_affected:str=Form('unknown'), expected_outcome:str=Form('unknown'), backup_status:str=Form('not checked'), approval_status:str=Form('not required or not requested')):
    r=require_auth(request)
    if r: return r
    result=create_before_action_snapshot(planned_action, risk_level, files_likely_affected, expected_outcome, backup_status, approval_status)
    return templates.TemplateResponse('snapshot.html',{'request':request,'result':result})

@app.get('/app/session-closeouts/new',response_class=HTMLResponse)
def closeout_new(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('closeout_form.html',{'request':request,'result':None})

@app.post('/app/session-closeouts/new',response_class=HTMLResponse)
def closeout_post(request:Request, summary:str=Form(...), files_touched:str=Form('none recorded'), tools_used:str=Form('none recorded'), commands_run:str=Form('none recorded'), errors:str=Form('none recorded'), state_files_updated:str=Form('unknown'), index_updated:str=Form('unknown'), verification_performed:str=Form('unknown'), remains_broken:str=Form('unknown'), next_safe_action:str=Form('Review this closeout and update NEXT_ACTION.md if needed.'), do_not_touch_warnings:str=Form('none recorded')):
    r=require_auth(request)
    if r: return r
    result=write_session_closeout(summary, files_touched, tools_used, commands_run, errors, state_files_updated, index_updated, verification_performed, remains_broken, next_safe_action, do_not_touch_warnings)
    return templates.TemplateResponse('closeout_form.html',{'request':request,'result':result})

@app.get('/app/external-state',response_class=HTMLResponse)
def external_state_get(request:Request, tool:str=''):
    r=require_auth(request)
    if r: return r
    options = _external_tool_options()
    if options and tool not in options:
        tool = options[0]
    result=read_external_state(tool) if tool else None
    return templates.TemplateResponse('external_state.html',{'request':request,'tool':tool,'tool_options':options,'result':result})

@app.get('/app/remote-ssh',response_class=HTMLResponse)
def remote_ssh_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('remote_ssh.html',{'request':request,'result':None})

@app.post('/app/remote-ssh',response_class=HTMLResponse)
def remote_ssh_post(request:Request, target:str=Form(...), command:str=Form(...), approval_id:str=Form('')):
    r=require_auth(request)
    if r: return r
    result=ssh_readonly_command(target, command, approval_id or None)
    return templates.TemplateResponse('remote_ssh.html',{'request':request,'result':result})

@app.post('/api/session-closeout')
def api_session_closeout(request:Request, summary:str=Form(...), next_safe_action:str=Form('Review closeout.')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return write_session_closeout(summary=summary,next_safe_action=next_safe_action).model_dump()

@app.post('/api/before-action-snapshot')
def api_before_action(request:Request, planned_action:str=Form(...), risk_level:str=Form('UNKNOWN')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return create_before_action_snapshot(planned_action=planned_action,risk_level=risk_level).model_dump()

@app.post('/api/external-state/read')
def api_external_state(request:Request, tool:str=Form(...)):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return read_external_state(tool).model_dump()

@app.post('/api/life-ops/intake')
def api_life_ops_intake(request:Request, note:str=Form(...)):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return ingest_life_ops_note(note).model_dump()


@app.get('/api/remote/targets')
def api_remote_targets(request:Request):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return remote_target_registry_status().model_dump()

@app.post('/api/remote/target')
def api_remote_target(request:Request, name:str=Form('')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return remote_target_lookup(name).model_dump()

@app.post('/api/remote/ssh')
def api_remote_ssh(request:Request, target:str=Form(...), command:str=Form(...), approval_id:str=Form('')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return ssh_readonly_command(target, command, approval_id or None).model_dump()


@app.get('/app/secrets', response_class=HTMLResponse)
def secrets_get(request:Request):
    r=require_auth(request)
    if r: return r
    result=scan_secret_dropbox_variables()
    return templates.TemplateResponse('secrets.html',{'request':request,'result':result,'write_result':None,'reveal_result':None,'service_files':_dropbox_file_options()})

@app.post('/app/secrets/write-env', response_class=HTMLResponse)
def secrets_write_env(request:Request, service_file:str=Form(...), target_env_path:str=Form(...), approval_id:str=Form('')):
    r=require_auth(request)
    if r: return r
    result=scan_secret_dropbox_variables()
    write_result=approved_write_env_from_dropbox(service_file, target_env_path, approval_id or None)
    return templates.TemplateResponse('secrets.html',{'request':request,'result':result,'write_result':write_result,'reveal_result':None,'service_files':_dropbox_file_options()})

@app.post('/app/secrets/reveal', response_class=HTMLResponse)
def secrets_reveal(request:Request, service_file:str=Form(...), key_name:str=Form(...)):
    r=require_auth(request)
    if r: return r
    result=scan_secret_dropbox_variables()
    reveal_result=reveal_secret_from_dropbox(service_file, key_name)
    return templates.TemplateResponse('secrets.html',{'request':request,'result':result,'write_result':None,'reveal_result':reveal_result,'service_files':_dropbox_file_options()})

@app.post('/api/secrets/write-env')
def api_secrets_write_env(request:Request, service_file:str=Form(...), target_env_path:str=Form(...), approval_id:str=Form('')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return approved_write_env_from_dropbox(service_file, target_env_path, approval_id or None).model_dump()

@app.post('/api/secrets/reveal')
def api_secrets_reveal(request:Request, service_file:str=Form(...), key_name:str=Form(...)):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return reveal_secret_from_dropbox(service_file, key_name).model_dump()

@app.get('/app/backups',response_class=HTMLResponse)
def backups_get(request:Request):
    r=require_auth(request)
    if r: return r
    return templates.TemplateResponse('backup.html',{'request':request,'result':None})
@app.post('/app/backups',response_class=HTMLResponse)
def backups_post(request:Request, reason:str=Form('manual')):
    r=require_auth(request)
    if r: return r
    result=make_visible_backup(reason)
    return templates.TemplateResponse('backup.html',{'request':request,'result':result})

@app.post('/api/backups/restore-report')
def api_restore_report(request:Request, backup_path:str=Form(...)):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return restore_backup_report(backup_path).model_dump()

@app.post('/api/git/prepare-commit')
def api_prepare_commit(request:Request, path:str=Form('.'), message:str=Form('')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return prepare_commit(path, message).model_dump()

@app.post('/api/git/prepare-push')
def api_prepare_push(request:Request, path:str=Form('.')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return prepare_push(path).model_dump()

@app.post('/api/git/status')
def api_git_status(request:Request, path:str=Form('.')):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return git_status_plain_english(path).model_dump()
@app.post('/api/secrets/gitignore')
def api_gitignore(request:Request):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return scan_gitignore_for_secret_safety().model_dump()
@app.post('/api/secrets/dropbox')
def api_dropbox(request:Request):
    if not authed(request): return JSONResponse({'error':'auth required'},status_code=401)
    return scan_secret_dropbox().model_dump()
