from __future__ import annotations
from pathlib import Path
import re, os
from app.core import ROOT
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus
SECRET_RE=re.compile(r'(?i)(api[_-]?key|secret|token|password|bearer)\s*[:=]\s*([^\s]+)')

def _safe(path:str)->Path:
    p=(ROOT/path).resolve() if not Path(path).is_absolute() else Path(path).resolve()
    if not str(p).startswith(str(ROOT)):
        raise ValueError(f'Path outside OPS_MANAGER_ROOT is blocked: {p}')
    return p

def redact(text:str)->str:
    return SECRET_RE.sub(lambda m: m.group(1)+'=<REDACTED>', text)

def list_files(path:str='.', max_items:int=500)->ToolResult:
    try:
        p=_safe(path); items=[]
        for x in sorted(p.iterdir(), key=lambda y:(not y.is_dir(), y.name.lower()))[:max_items]:
            items.append({'name':x.name,'path':str(x.relative_to(ROOT)),'type':'dir' if x.is_dir() else 'file','size':x.stat().st_size if x.is_file() else None})
        return ToolResult(status=ToolResultStatus.SUCCESS,operation='list_files',component='filesystem',message=f'Listed {len(items)} items.',succeeded=[str(p)],data={'items':items})
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED,operation='list_files',component='filesystem',message=str(e),failed=[path],next_safe_step='Check allowed path and permissions.')

def read_file(path:str, max_chars:int=20000)->ToolResult:
    try:
        p=_safe(path)
        if not p.is_file(): raise FileNotFoundError(str(p))
        text=p.read_text(encoding='utf-8',errors='replace')[:max_chars]
        return ToolResult(status=ToolResultStatus.SUCCESS,operation='read_file',component='filesystem',message=f'Read file with redaction: {path}',succeeded=[path],data={'content':redact(text),'truncated':p.stat().st_size>max_chars})
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED,operation='read_file',component='filesystem',message=str(e),failed=[path],next_safe_step='Verify file exists and is text-readable.')

def search_files(query:str, path:str='.', max_results:int=50)->ToolResult:
    try:
        base=_safe(path); hits=[]; q=query.lower()
        for p in base.rglob('*'):
            if len(hits)>=max_results: break
            if p.is_dir():
                if p.name in {'.git','node_modules','venv','.venv','__pycache__','build','dist'}: continue
            if p.is_file() and p.stat().st_size < 2_000_000:
                try: txt=p.read_text(encoding='utf-8',errors='ignore')
                except Exception: continue
                if q in txt.lower() or q in p.name.lower():
                    line=next((i+1 for i,l in enumerate(txt.splitlines()) if q in l.lower()),None)
                    hits.append({'path':str(p.relative_to(ROOT)),'line':line})
        return ToolResult(status=ToolResultStatus.SUCCESS,operation='search_files',component='filesystem',message=f'Found {len(hits)} hits.',succeeded=[path],data={'hits':hits})
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED,operation='search_files',component='filesystem',message=str(e),failed=[path],next_safe_step='Run narrower search path.')
