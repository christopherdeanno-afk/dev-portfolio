from __future__ import annotations
from pathlib import Path
import os, hashlib, sqlite3, datetime as dt, json
ROOT = Path(os.environ.get('OPS_MANAGER_ROOT', Path(__file__).resolve().parents[1])).resolve()
MEMORY = ROOT / 'memory'; LOGS = ROOT / 'logs'; SQLITE = ROOT / 'sqlite' / 'ops_manager.db'
def now() -> str: return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec='seconds')
def sha256_text(s:str)->str: return hashlib.sha256(s.encode('utf-8',errors='ignore')).hexdigest()
def ensure_dirs():
    for p in [MEMORY, LOGS/'self_checks', LOGS/'errors', LOGS/'terminal_transcripts', LOGS/'tool_runs', LOGS/'closeouts', LOGS/'cost', LOGS/'pre_action_snapshots', LOGS/'conflicts', LOGS/'vector_store', LOGS/'remote', LOGS/'import_scans', LOGS/'truth_reports', ROOT/'sqlite']:
        p.mkdir(parents=True, exist_ok=True)
def append_memory(file:str, text:str):
    path=MEMORY/file; path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a',encoding='utf-8') as fh: fh.write('\n'+text.rstrip()+'\n')
def write_memory(file:str, text:str):
    path=MEMORY/file; path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text,encoding='utf-8')
def read_memory(file:str)->str: return (MEMORY/file).read_text(encoding='utf-8')
def log_error(component:str, operation:str, error:str, extra:dict|None=None):
    ensure_dirs(); ts=now(); payload={'timestamp':ts,'component':component,'operation':operation,'error':error,'extra':extra or {}}
    fname=LOGS/'errors'/(ts.replace(':','-')+'.json'); fname.write_text(json.dumps(payload,indent=2),encoding='utf-8')
    append_memory('ERROR_LOG.md', f"\n## {ts}\n\nComponent: {component}\nOperation: {operation}\nError: {error}\nEvidence: {fname}\n")
    append_memory('LAST_ACTION_LOG.md', f"\n## {ts} FAILED\n\nOperation: {operation}\nComponent: {component}\nError: {error}\nEvidence: {fname}\n")
    return fname
def db():
    ensure_dirs(); conn=sqlite3.connect(SQLITE); conn.row_factory=sqlite3.Row; return conn
def init_db():
    conn=db(); cur=conn.cursor(); cur.executescript('''
    CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, name TEXT NOT NULL, root_path TEXT NOT NULL, description TEXT, status TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS documents (id TEXT PRIMARY KEY, project_id TEXT, path TEXT NOT NULL, doc_type TEXT, sha256 TEXT NOT NULL, size_bytes INTEGER, last_modified TEXT, indexed_at TEXT, openai_file_id TEXT, vector_store_id TEXT);
    CREATE TABLE IF NOT EXISTS chunks (id TEXT PRIMARY KEY, document_id TEXT NOT NULL, chunk_index INTEGER NOT NULL, heading_path TEXT, start_line INTEGER, end_line INTEGER, token_estimate INTEGER, content_sha256 TEXT NOT NULL, embedding_id TEXT);
    CREATE TABLE IF NOT EXISTS operational_assets (id TEXT PRIMARY KEY, project_id TEXT, asset_type TEXT NOT NULL, name TEXT NOT NULL, environment TEXT, value_redacted TEXT, location TEXT, source_file TEXT, secret_flag INTEGER DEFAULT 0, last_verified TEXT, notes TEXT);
    CREATE TABLE IF NOT EXISTS update_packets (id TEXT PRIMARY KEY, project_id TEXT, packet_path TEXT NOT NULL, worker_tool TEXT, packet_datetime TEXT, status TEXT NOT NULL, summary TEXT, processed_at TEXT);
    CREATE TABLE IF NOT EXISTS tool_runs (id TEXT PRIMARY KEY, tool_name TEXT NOT NULL, project_id TEXT, target TEXT, risk_level TEXT NOT NULL, approval_status TEXT NOT NULL, command_or_action TEXT, output_summary TEXT, raw_output_path TEXT, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS terminal_sessions (id TEXT PRIMARY KEY, target_name TEXT NOT NULL, purpose TEXT, started_at TEXT NOT NULL, ended_at TEXT, transcript_path TEXT, state_files_updated TEXT, next_safe_action TEXT);
    CREATE TABLE IF NOT EXISTS approvals (id TEXT PRIMARY KEY, requested_action TEXT NOT NULL, risk_level TEXT NOT NULL, reason TEXT, command_preview TEXT, approved_by TEXT, approved_at TEXT, expires_at TEXT, status TEXT NOT NULL);
    '''); conn.commit(); conn.close()
