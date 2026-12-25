from __future__ import annotations
import subprocess
from app.core import ROOT, now, write_memory, append_memory
from app.schemas.results import ToolResult
from app.schemas.enums import ToolResultStatus

def run_git(args:list[str], path:str='.'):
    cwd=(ROOT/path).resolve(); return subprocess.run(['git']+args,cwd=cwd,text=True,capture_output=True,timeout=20)
def git_status_plain_english(path:str='.') -> ToolResult:
    try:
        cp=run_git(['status','--short','--branch'],path)
        if cp.returncode!=0: raise RuntimeError(cp.stderr.strip() or cp.stdout.strip())
        branch=cp.stdout.splitlines()[0] if cp.stdout.splitlines() else 'unknown branch'; changed=[l for l in cp.stdout.splitlines()[1:] if l.strip()]
        summary='Working tree clean.' if not changed else f'{len(changed)} changed/untracked lines shown by git.'
        content=f'''# GIT_REALITY_MAP\n\nLast updated: {now()}\n\n## Repo\n\nPath: {path}\nRemote: see git remote summary\nCurrent branch: {branch}\nDefault branch: UNKNOWN\nGitHub URL: UNKNOWN\n\n## Current Reality\n\n```\n{cp.stdout}\n```\n\n## Plain-English Summary\n\n{summary}\n\n## Next Safe Git Action\n\nRun secret scan before any commit/push.\n\n## Do Not Run Without Approval\n\n- git reset --hard\n- git clean -fd\n- force push\n- branch deletion\n'''
        write_memory('GIT_REALITY_MAP.md',content); append_memory('LAST_ACTION_LOG.md',f'\n## {now()} SUCCESS\n\nRan read-only git status for {path}.')
        return ToolResult(status=ToolResultStatus.SUCCESS,operation='git_status_plain_english',component='git',message=summary,succeeded=[path],data={'raw':cp.stdout},evidence_paths=[str(ROOT/'memory/GIT_REALITY_MAP.md')])
    except Exception as e:
        return ToolResult(status=ToolResultStatus.FAILED,operation='git_status_plain_english',component='git',message=str(e),failed=[path],next_safe_step='Verify this path is a Git repository.')
def git_log_summary(path:str='.') -> ToolResult:
    cp=run_git(['log','--oneline','-n','10'],path)
    if cp.returncode!=0: return ToolResult(status=ToolResultStatus.FAILED,operation='git_log_summary',component='git',message=cp.stderr.strip(),failed=[path])
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='git_log_summary',component='git',message='Read last 10 commits.',succeeded=[path],data={'log':cp.stdout})
def git_remote_summary(path:str='.') -> ToolResult:
    cp=run_git(['remote','-v'],path)
    if cp.returncode!=0: return ToolResult(status=ToolResultStatus.FAILED,operation='git_remote_summary',component='git',message=cp.stderr.strip(),failed=[path])
    return ToolResult(status=ToolResultStatus.SUCCESS,operation='git_remote_summary',component='git',message='Read git remotes.',succeeded=[path],data={'remotes':cp.stdout})


def prepare_commit(path: str='.', message: str='') -> ToolResult:
    """Prepare a plain-English commit plan. Does not run git add/commit."""
    status = git_status_plain_english(path)
    secret = None
    try:
        from app.tools.secrets import git_secret_scan
        secret = git_secret_scan(path)
    except Exception as exc:
        secret = ToolResult(status=ToolResultStatus.FAILED, operation='git_secret_scan', component='secrets', message=str(exc))
    ts = now()
    report = ROOT / 'logs' / 'tool_runs' / f"{ts.replace(':','-')}_prepare_commit.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"# PREPARE_COMMIT_REPORT\n\nCreated: {ts}\nRepo path: {path}\nProposed message: {message or 'not provided'}\n\n## Git status result\n\nStatus: {status.status}\nMessage: {status.message}\n\n## Secret scan result\n\nStatus: {secret.status}\nMessage: {secret.message}\n\n## Commands NOT run\n\n- git add\n- git commit\n- git push\n\n## Next safe step\n\nReview changed files and secret scan. Only then approve exact git add/commit commands in Operator Mode.\n", encoding='utf-8')
    append_memory('LAST_ACTION_LOG.md', f'\n## {ts} SUCCESS\n\nPrepared Git commit report for {path}. No Git write commands were run. Evidence: {report}\n')
    return ToolResult(status=ToolResultStatus.SUCCESS if status.status == ToolResultStatus.SUCCESS else ToolResultStatus.WARNING, operation='prepare_commit', component='git', message='Prepared commit plan only. No Git write commands were run.', succeeded=[path], evidence_paths=[str(report), str(ROOT/'memory/GIT_REALITY_MAP.md')], data={'git_status': status.model_dump(), 'secret_scan': secret.model_dump(), 'proposed_message': message}, next_safe_step='If the report is clean, approve exact git add/commit commands through Operator Mode.')


def prepare_push(path: str='.') -> ToolResult:
    """Prepare a plain-English push plan. Does not push."""
    status = git_status_plain_english(path)
    remotes = git_remote_summary(path)
    ts = now()
    report = ROOT / 'logs' / 'tool_runs' / f"{ts.replace(':','-')}_prepare_push.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(f"# PREPARE_PUSH_REPORT\n\nCreated: {ts}\nRepo path: {path}\n\n## Git status\n\n{status.message}\n\n## Remotes\n\n```text\n{(remotes.data or {}).get('remotes','') if remotes.data else ''}\n```\n\n## Commands NOT run\n\n- git push\n- git push --force\n\n## Hard rule\n\nDo not push until secret scan is clean and the branch/remote are confirmed. Force push remains forbidden unless explicitly unlocked for that session.\n", encoding='utf-8')
    append_memory('LAST_ACTION_LOG.md', f'\n## {ts} SUCCESS\n\nPrepared Git push report for {path}. No push was run. Evidence: {report}\n')
    return ToolResult(status=ToolResultStatus.SUCCESS if remotes.status == ToolResultStatus.SUCCESS else ToolResultStatus.WARNING, operation='prepare_push', component='git', message='Prepared push plan only. No Git push was run.', succeeded=[path], evidence_paths=[str(report)], data={'git_status': status.model_dump(), 'remotes': remotes.model_dump()}, next_safe_step='Confirm branch, remote, and secret scan before approving any exact git push command.')
