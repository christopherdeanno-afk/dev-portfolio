from pathlib import Path
from app.core import db, now, sha256_text, append_memory
from app.tools.import_scan import classify_file
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus
def index_file(path:str, project_id:str|None=None)->ToolResult:
    p=Path(path).expanduser().resolve()
    if not p.exists() or not p.is_file(): return ToolResult(status=ToolResultStatus.FAILED,operation='index_file',component='indexer',message='File not found.',failed=[path])
    try:
        cls=classify_file(p); content=''
        if cls in ['full-text indexed','redacted indexed','summary-only indexed'] and p.stat().st_size<2_000_000: content=p.read_text(encoding='utf-8',errors='ignore')
        h=sha256_text(content) if content else sha256_text(str(p)+str(p.stat().st_mtime)); doc_id=sha256_text(str(p))[:32]
        conn=db(); conn.execute('INSERT OR REPLACE INTO documents(id,project_id,path,doc_type,sha256,size_bytes,last_modified,indexed_at) VALUES(?,?,?,?,?,?,?,?)',(doc_id,project_id,str(p),cls,h,p.stat().st_size,now(),now())); conn.commit(); conn.close()
        return ToolResult(status=ToolResultStatus.SUCCESS,operation='index_file',component='indexer',message=f'Indexed metadata for {p.name} as {cls}.',succeeded=[str(p)],data={'classification':cls,'document_id':doc_id})
    except Exception as e: return ToolResult(status=ToolResultStatus.FAILED,operation='index_file',component='indexer',message=str(e),failed=[path])
def index_folder(path:str, project_id:str|None=None, max_files:int=1000)->ToolResult:
    base=Path(path).expanduser().resolve(); ok=[]; fail=[]
    if not base.exists(): return ToolResult(status=ToolResultStatus.FAILED,operation='index_folder',component='indexer',message='Folder not found.',failed=[path])
    for p in base.rglob('*'):
        if len(ok)+len(fail)>=max_files: break
        if p.is_file():
            r=index_file(str(p),project_id); (ok if r.status==ToolResultStatus.SUCCESS else fail).append(str(p))
    append_memory('LAST_ACTION_LOG.md',f'\n## {now()} SUCCESS\n\nIndexed folder {base}. Success: {len(ok)} Failed: {len(fail)}')
    return ToolResult(status=ToolResultStatus.SUCCESS if not fail else ToolResultStatus.WARNING,operation='index_folder',component='indexer',message=f'Indexed {len(ok)} files; {len(fail)} failed.',succeeded=ok[:20],failed=fail[:20],data={'success_count':len(ok),'fail_count':len(fail)})
