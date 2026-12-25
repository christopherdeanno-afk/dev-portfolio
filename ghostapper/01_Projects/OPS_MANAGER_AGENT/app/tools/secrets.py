from app.core import ROOT, now, append_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus
import re
REQUIRED=['.env','.env.*','!.env.example','human_secrets_dropbox/','config/local_auth.env','*.pem','*.key','*.token']
SECRET_PATTERNS=[re.compile(r'(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*[^\s]+'), re.compile(r'sk-[A-Za-z0-9_-]{20,}')]
def scan_gitignore_for_secret_safety()->ToolResult:
    gi=ROOT/'.gitignore'; txt=gi.read_text(encoding='utf-8') if gi.exists() else ''; missing=[x for x in REQUIRED if x not in txt]
    if missing:
        append_memory('LAST_ACTION_LOG.md', f'\n## {now()} WARNING\n\n.gitignore missing required secret safety entries: {missing}')
        return ToolResult(status=ToolResultStatus.WARNING,operation='scan_gitignore_for_secret_safety',component='secrets',message='Missing required .gitignore safety entries.',failed=missing,next_safe_step='Add missing entries before Git push.',evidence_paths=[str(gi)])
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='scan_gitignore_for_secret_safety',component='secrets',message='.gitignore contains required secret safety entries.',succeeded=REQUIRED,evidence_paths=[str(gi)])
def git_secret_scan(path:str='.') -> ToolResult:
    base=(ROOT/path).resolve(); findings=[]
    for p in base.rglob('*'):
        if p.is_dir() and p.name in {'.git','node_modules','.venv','venv','__pycache__'}: continue
        if p.is_file() and p.stat().st_size<1_000_000:
            try: txt=p.read_text(encoding='utf-8',errors='ignore')
            except Exception: continue
            if any(pat.search(txt) for pat in SECRET_PATTERNS): findings.append(str(p.relative_to(ROOT)))
    if findings:
        append_memory('LAST_ACTION_LOG.md', f'\n## {now()} WARNING\n\nPossible secret patterns found in files: {findings}')
        return ToolResult(status=ToolResultStatus.WARNING,operation='git_secret_scan',component='secrets',message='Possible secret-looking strings found. Raw values not printed.',failed=findings,next_safe_step='Inspect these files before commit/push.')
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='git_secret_scan',component='secrets',message='No obvious secret patterns found.',succeeded=[path])
def scan_secret_dropbox()->ToolResult:
    box=ROOT/'human_secrets_dropbox'; names=[]
    for p in box.glob('*.txt'):
        txt=p.read_text(encoding='utf-8',errors='ignore'); vars=re.findall(r'([A-Z][A-Z0-9_]{2,})\s*=',txt)
        names.append({'file':str(p.relative_to(ROOT)),'variable_names':sorted(set(vars))})
    append_memory('SECRET_LOCATIONS.md', f'\n## Secret dropbox scan {now()}\n\nRaw values not printed. Files scanned: {len(names)}\n')
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='scan_secret_dropbox',component='secrets',message='Scanned secret dropbox. Raw values were not printed.',succeeded=[str(box)],data={'files':names})
